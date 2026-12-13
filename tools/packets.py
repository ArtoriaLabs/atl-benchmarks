"""Compare typed JSON codecs and the cost of a large packet catalog."""
import argparse
import json
import secrets
import tempfile
from collections import defaultdict
from pathlib import Path

from allocations import compiler_meter
from measure import ENV, EXE, ROOT, absolute, ordered, phase_times, positive, run, save
from target import Target

TOPIC = ROOT / "targeted" / "packets"


def declarations(folder, lang, count):
    """Both entry points load identical declarations, including the root."""
    folder.mkdir()
    atl = lang == "atl"
    manifest = "module packets\n" if atl else "module packets\n\ngo 1.24\n"
    (folder / ("atl.mod" if atl else "go.mod")).write_text(manifest)
    lines = [] if atl else ["package main", ""]

    def record(name, fields):
        if atl:
            lines.extend(("@json", f"struct {name} {{"))
            for field, typ in fields:
                lines.append(f"    var {field} {typ}")
        else:
            lines.append(f"type {name} struct {{")
            for field, typ in fields:
                exported = field[0].upper() + field[1:]
                lines.append(f'    {exported} {typ} `json:"{field}"`')
        lines.extend(("}", ""))

    groups = []
    for offset in range(0, count, 100):
        group = f"Group{offset}"
        fields = []
        for i in range(offset, min(offset + 100, count)):
            packet = f"Packet{i}"
            scalars = [("id", "int64"), ("code", "int32")]
            if i % 5 == 0:
                scalars.append(("name", "string"))
            record(packet, scalars)
            fields.append((f"p{i}", packet))
        record(group, fields)
        groups.append((f"g{offset}", f"List<{group}>" if atl else f"[]{group}"))
    record("Catalog", groups)
    (folder / f"schema.{lang}").write_text("\n".join(lines))


def entry(lang, all_types, seed):
    data = {"id": seed, "code": 3, "name": "atlas"}
    typ = "Catalog" if all_types else "Packet0"
    payload = json.dumps({"g0": [{"p0": data}]} if all_types else data)
    if lang == "atl":
        path = "(value.g0[0]?).p0" if all_types else "value"
        return f"""from packets.schema import {typ}

func main() Result {{
    value := json.decode<{typ}>(`{payload}`)?
    defer value.destroy()
    println({path}.id)
}}
"""
    path = "value.G0[0].P0" if all_types else "value"
    return f"""package main

import "encoding/json"

func main() {{
    var value {typ}
    if err := json.Unmarshal([]byte(`{payload}`), &value); err != nil {{
        panic(err)
    }}
    println({path}.Id)
}}
"""


def catalog(args, work, rows):
    for lang in ("atl", "go"):
        declarations(work / lang, lang, args.records)
    meter = compiler_meter(args.atl, args.src, work / "meter", Target())
    seed = secrets.randbelow(1 << 29)
    for variant in ("one", "all"):
        for iteration in range(args.samples + 1):
            seed += 1
            for lang in ordered(["atl", "go"], iteration):
                folder = work / lang
                source = folder / f"main.{lang}"
                source.write_text(entry(lang, variant == "all", seed))
                binary = folder / ("program" + EXE)
                if lang == "atl":
                    cmd = [args.atl, "build", "-release", "-timings", "-cache", work / "cache"]
                else:
                    cmd = ["go", "build", "-ldflags=-s -w"]
                cmd.extend(["-o", binary, "."])
                log, changed = run(*cmd, cwd=folder)
                _, cached = run(*cmd, cwd=folder)
                if int(run(binary)[0]) != seed:
                    raise ValueError(f"wrong output for {lang} {variant}")
                if iteration:
                    key = f"{variant}.{lang}"
                    rows[key + ".changed_ms"].append(changed)
                    rows[key + ".cached_ms"].append(cached)
                    rows[key + ".bytes"].append(binary.stat().st_size)
                    if lang == "atl":
                        for phase, us in phase_times(log).items():
                            rows[key + "." + phase + "_ms"].append(us / 1000)
        count, _ = run(meter, "obj", work / "atl", work / "catalog.o", args.src / "stdlib")
        calls, size = map(int, count.split())
        rows[variant + ".atl.requests"].append(calls)
        rows[variant + ".atl.requested_bytes"].append(size)


def go_bench(work, v2):
    path = work / ("v2" if v2 else "v1")
    path.mkdir()
    code = (TOPIC / "go" / "packet_test.go").read_text(encoding="utf8")
    env = ENV
    if v2:
        code = code.replace('"encoding/json"', '"encoding/json/v2"')
        env = dict(ENV, GOEXPERIMENT="jsonv2")
    (path / "packet_test.go").write_text(code, encoding="utf8")
    (path / "go.mod").write_text("module packets\n\ngo 1.27\n")
    out = path / ("bench" + EXE)
    run("go", "test", "-c", "-o", out, ".", cwd=path, env=env)
    return out


def go_results(log):
    for line in log.splitlines():
        if not line.startswith("Benchmark"):
            continue
        label, n, *cells = line.split()
        name = "json_" + label.split("-")[0].removeprefix("Benchmark").lower()
        data = dict(zip(cells[1::2], map(float, cells[::2]), strict=True))
        yield name, int(n), int(data["checksum"]), data["ns/op"], data["allocs/op"], data["B/op"]


def atl_results(log):
    for line in log.splitlines():
        name, n, checksum, ns, *heap = line.split("\t")
        calls, size = [int(c) / int(n) for c in heap] if heap else (None, None)
        yield name, int(n), int(checksum), int(ns) / int(n), calls, size


def codecs(args, work, rows):
    commands = {}
    for version in ("go", "go2"):
        binary = go_bench(work, version == "go2")
        commands[version] = [binary, "-test.bench=.", f"-test.benchtime={args.n}x", "-test.benchmem"]
    for lang in ("atl", "mem"):
        out = work / (lang + "-bench" + EXE)
        flags = ["-mem"] if lang == "mem" else []
        run(args.atl, "bench", "-c", *flags, "-cache", work / "cache",
            "-o", out, TOPIC / "atl" / "packet_bench.atl")
        commands[lang] = [out, "-raw", "-n", str(args.n)]
    expected = {
        "json_decode": 123457381, "json_encode": 124,
        "protobuf_decode": 123457381, "protobuf_encode": 44,
        "binary_decode": 123457381, "binary_encode": 103,
    }
    for iteration in range(args.samples + 1):
        for lang, command in ordered(list(commands.items()), iteration):
            if lang == "mem" and iteration:
                continue
            output, _ = run(*command)
            go = lang.startswith("go")
            results = go_results(output) if go else atl_results(output)
            seen = set()
            for name, n, checksum, ns, calls, size in results:
                if name in seen or n != args.n or checksum != expected[name] * n or ns <= 0:
                    raise ValueError(f"invalid {lang} sample: {output}")
                seen.add(name)
                key = name + "." + ("atl" if lang == "mem" else lang)
                if iteration:
                    rows[key + ".ns"].append(ns)
                if calls is not None and (iteration or lang == "mem"):
                    rows[key + ".requests"].append(calls)
                    rows[key + ".bytes"].append(size)
            if len(seen) != (2 if go else len(expected)):
                raise ValueError(f"incomplete results for {lang}: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", type=absolute, required=True)
    parser.add_argument("--src", type=absolute, default=ROOT.parent / "src")
    parser.add_argument("--out", type=absolute, required=True)
    parser.add_argument("--records", type=positive, default=5500)
    parser.add_argument("--n", type=positive, default=50000)
    parser.add_argument("--samples", type=positive, default=9)
    parser.add_argument("--only", choices=["catalog", "codecs"])
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    rows = defaultdict(list)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as scratch:
        if args.only != "codecs":
            catalog(args, Path(scratch), rows)
        if args.only != "catalog":
            codecs(args, Path(scratch), rows)
    save(args.out, rows, args.samples)


if __name__ == "__main__":
    main()
