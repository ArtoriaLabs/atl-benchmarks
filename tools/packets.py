# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Compare typed JSON codecs and the cost of a large packet catalog."""
import argparse
import json
import secrets
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

from allocations import compiler_meter
from batches import compare
from comparisons import Comparisons, comparison_options, sources
from measure import ENV, EXE, ROOT, absolute, check_program, ordered, phase_times, positive, run
from packet_dispatch import dispatch, scaling
from target import Target

TOPIC = ROOT / "targeted" / "packets"


def declarations(folder, lang, count):
    """Both entry points load identical declarations, including the root."""
    folder.mkdir()
    atl = lang == "atl"
    rust = lang == "rust"
    if rust:
        for file in ("Cargo.toml", "Cargo.lock"):
            shutil.copyfile(TOPIC / "rust" / file, folder / file)
        lines = ["#![allow(dead_code)]", "use serde::Deserialize;", ""]
    else:
        manifest = "module packets\n" if atl else "module packets\n\ngo 1.24\n"
        (folder / ("atl.mod" if atl else "go.mod")).write_text(manifest)
        if atl:
            lines = ["import std.encoding.json", ""]
        else:
            lines = ["package main", ""]

    def record(name, fields):
        if atl:
            lines.extend(("@json.json_serializable", f"struct {name} {{"))
            for field, typ in fields:
                ownership = "@owned " if typ == "string" else ""
                lines.append(f"\t@json.json_field {ownership}var {field} {typ}")
        elif rust:
            types = {"int64": "i64", "int32": "i32", "string": "String"}
            lines.extend(("#[derive(Default, Deserialize)]", "#[serde(default)]", f"pub struct {name} {{"))
            for field, typ in fields:
                lines.append(f"    pub {field}: {types.get(typ, typ)},")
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
        sequence = {"atl": f"List<@owned {group}>", "go": f"[]{group}", "rust": f"Vec<{group}>"}
        groups.append((f"g{offset}", sequence[lang]))
    record("Catalog", groups)
    extension = "rs" if rust else lang
    (folder / f"schema.{extension}").write_text("\n".join(lines))


def entry(lang, all_types, seed):
    data = {"id": seed, "code": 3, "name": "atlas"}
    typ = "Catalog" if all_types else "Packet0"
    payload = json.dumps({"g0": [{"p0": data}]} if all_types else data)
    if lang == "atl":
        path = "(value.g0.at(0)?).p0" if all_types else "value"
        return f"""import std.encoding.json
from packets.schema import {typ}

func main() int32 {{
	result := decode()
	if result is Result.Err {{
		return 1
	}}
	return 0
}}

func decode() Result {{
	scoped value := json.decode<{typ}>(`{payload}`)?
	println({path}.id)
}}
"""
    if lang == "rust":
        path = "value.g0[0].p0" if all_types else "value"
        return f"""mod schema;

fn main() {{
    let value: schema::{typ} = serde_json::from_str(r#"{payload}"#).unwrap();
    println!("{{}}", {path}.id);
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


def catalog(args, work, rows, comparisons):
    # The catalog sources are generated here. Only the Rust build reuses
    # external files from the codec benchmark.
    builds = [("atl", "atl", args.atl)]
    if comparisons.needed("catalog", "go", [], records=args.records):
        builds.append(("go", "go", "go"))
    manifests = [TOPIC / "rust/Cargo.toml", TOPIC / "rust/Cargo.lock"]
    if comparisons.needed("catalog", "rust", manifests, cargo=True, records=args.records):
        builds.append(("rust", "rust", "cargo"))
    if args.baseline:
        builds.append(("before", "atl", args.baseline))
    for label, lang, _ in builds:
        declarations(work / label, lang, args.records)
    meter = compiler_meter(args.atl, args.src, work / "meter", Target())
    seed = secrets.randbelow(1 << 29)
    for variant in ("one", "all"):
        for iteration in range(args.samples + 1):
            seed += 1
            for label, lang, compiler in ordered(builds, iteration):
                folder = work / label
                source = folder / ("main.rs" if lang == "rust" else f"main.{lang}")
                source.write_text(entry(lang, variant == "all", seed))
                binary = folder / ("program" + EXE)
                if lang == "rust":
                    cmd = [compiler, "build", "--release", "--locked"]
                    binary = folder / "target" / "release" / ("packet-benchmark" + EXE)
                else:
                    if lang == "atl":
                        cmd = [compiler, "build", "-release", "-timings", "-cache", folder / "cache"]
                    else:
                        cmd = [compiler, "build", "-ldflags=-s -w"]
                    cmd.extend(["-o", binary, "."])
                log, changed = run(*cmd, cwd=folder)
                _, cached = run(*cmd, cwd=folder)
                if check_program(binary, work, f"check-{label}-{variant}-{iteration}") != seed:
                    raise ValueError(f"wrong output for {label} {variant}")
                if iteration:
                    key = f"{variant}.{label}"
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
    comparisons.finish(rows)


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


def rust_bench(folder, work, rounds):
    # Keep compiled dependencies across runs. Instrument only the second
    # executable and keep the timing build on Rust's default allocator.
    cache = work.parent / "packet-target"
    commands = []
    for suffix, flags in (("", []), ("-mem", ["--", "--cfg", "heap_stats"])):
        run("cargo", "rustc", "--release", "--locked", "--target-dir", cache, *flags, cwd=folder)
        binary = work / ("rust" + suffix + EXE)
        shutil.copy2(cache / "release" / ("packet-benchmark" + EXE), binary)
        commands.append([binary, rounds])
    return commands


def codecs(args, work, rows, comparisons):
    programs = {}
    if comparisons.needed("codecs", "go", [TOPIC / "go/packet_test.go"], n=args.n):
        programs = {"go": go_bench(work, False), "go2": go_bench(work, True)}
    rust = comparisons.needed("codecs", "rust", sources("packets", "rust"), cargo=True, n=args.n)
    names = {"Decode": "json_decode", "Encode": "json_encode"}
    expected = {
        "json_decode": 123457381, "json_encode": 124,
        "protobuf_decode": 123457381, "protobuf_encode": 44,
        "binary_decode": 123457381, "binary_encode": 103,
    }
    compare(args, work, rows, TOPIC / "atl" / "packet_bench.atl", programs, names, expected,
            rust=rust, rust_builder=rust_bench, atl_flags=args.atl_flags)
    comparisons.finish(rows)


def asset(args, work, rows):
    # Same bytes as binary, implemented outside the SDK using public views.
    expected = {"asset_decode": 123457381, "asset_encode": 103}
    compare(args, work, rows, TOPIC / "atl" / "asset_bench.atl", {}, {}, expected,
            rust=False, atl_flags=args.atl_flags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", type=absolute, required=True)
    parser.add_argument("--baseline", type=absolute, help="previous compiler and SDK for the same inputs")
    parser.add_argument("--src", type=absolute, default=ROOT.parent / "src")
    parser.add_argument("--out", type=absolute, required=True)
    parser.add_argument("--records", type=positive, default=5500)
    parser.add_argument("--n", type=positive, default=50000)
    parser.add_argument("--samples", type=positive, default=9)
    parser.add_argument("--level", choices=("O1", "O2", "O3", "Os"), help="ATL codec optimization level")
    parser.add_argument("--only", choices=["catalog", "codecs", "dispatch", "scaling", "asset"])
    comparison_options(parser)
    args = parser.parse_args()
    if args.level and args.only not in ("codecs", "asset"):
        parser.error("--level requires --only codecs or --only asset")
    args.atl_flags = ["-" + args.level] if args.level else []
    args.out.parent.mkdir(parents=True, exist_ok=True)
    comparisons = Comparisons(args, __file__, helpers=("batches.py",))
    if args.level:
        comparisons.platform["atl_level"] = args.level
    rows = defaultdict(list)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as scratch:
        if args.only in (None, "catalog"):
            catalog(args, Path(scratch), rows, comparisons)
        if args.only in (None, "dispatch"):
            dispatch(args, Path(scratch), rows)
        if args.only in (None, "scaling"):
            scaling(args, Path(scratch), rows)
        if args.only in (None, "codecs"):
            measurements = defaultdict(list)
            codecs(args, Path(scratch), measurements, comparisons)
            rows.update(measurements)
        if args.only in (None, "asset"):
            asset(args, Path(scratch), rows)
    comparisons.save(rows)


if __name__ == "__main__":
    main()
