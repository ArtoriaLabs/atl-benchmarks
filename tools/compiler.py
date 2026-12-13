# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Compare native builds on a common synthetic project and real ATL compiler sources."""
import argparse
import secrets
import tempfile
from collections import defaultdict
from pathlib import Path

from allocations import compiler_totals
from macros import compare_macros
from measure import EXE, ROOT, absolute, ordered, phase_times, positive, run, save
from target import Target, target_option


def generate(work, language, files, functions):
    folder = work / language
    folder.mkdir()
    atl = language == "atl"
    if atl:
        (folder / "atl.mod").write_text("module sample\n")
    else:
        (folder / "go.mod").write_text("module sample\n\ngo 1.24\n")
    source = ROOT / "targeted" / "compiler" / language / ("step.atl" if atl else "helpers_step.go")
    # Repeat the function without the file header or package declaration.
    text = source.read_text()
    step = text[text.index("func mix("):].strip()
    prefix = "" if atl else "package main\n\n"
    body = ""
    for n in range(files):
        chunk = prefix
        calls = ""
        if atl:
            prefix_main = f"from sample.unit{n} import group{n}\n"
            body += prefix_main
        for i in range(n * functions, (n + 1) * functions):
            chunk += step.replace("mix(", f"mix{i}(").replace("12345", str(i * 997 + 1)) + "\n\n"
            calls += f"    x = mix{i}(x)\n"
        chunk += f"func group{n}(x uint64) uint64 {{\n{calls}    return x\n}}\n"
        (folder / f"unit{n}.{language}").write_text(chunk)
    steps = "".join(f"    x = group{n}(x)\n" for n in range(files))
    return prefix + body + "\nfunc main() {\n    x := uint64(SEED)\n" + steps + "    println(x)\n}\n"


def synthetic(args, work, rows):
    # Fresh main on every pass invalidates the application package in both caches.
    templates = {lang: generate(work, lang, args.files, args.functions) for lang in ("go", "atl")}
    seed = secrets.randbelow(1 << 29)
    for mode in ("release", "debug"):
        for i in range(args.samples + 1):
            expected = None
            for lang in ordered(["atl", "go"], i):
                folder = work / lang
                main = folder / ("main." + lang)
                main.write_text(templates[lang].replace("SEED", str(seed + i)))
                out = folder / ("program" + EXE)
                if lang == "go":
                    flags = ["-gcflags=-N -l"] if mode == "debug" else []
                    command = ["go", "build", *flags, "-o", out, "."]
                else:
                    command = [args.atl, "build", "-" + mode, "-cache", work / "cache", "-o", out, "."]
                key = f"project.{mode}.{lang}"
                _, fresh = run(*command, cwd=folder)
                _, cached = run(*command, cwd=folder)
                _, warm = run(*command, cwd=folder)
                value = int(run(out, cwd=folder)[0])
                if expected is not None and value != expected:
                    raise ValueError(f"output mismatch for seed {seed + i}")
                expected = value
                if i:
                    rows[key + ".changed_ms"].append(fresh)
                    rows[key + ".cached_ms"].append(cached)
                    rows[key + ".warm_ms"].append(warm)
                    rows[key + ".bytes"].append(out.stat().st_size)


def self_compile(args, work, rows):
    target = Target(args.darling)
    fixture = args.fixture or args.src
    tools = [("current", args.atl, args.src)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline, fixture))
    for mode in ("release", "debug"):
        for i in range(args.samples + 1):
            for name, tool, _ in ordered(tools, i):
                key = f"self.{mode}.{name}"
                obj = work / (name + ".o")
                log, elapsed = target.run(
                    tool, "obj", "-" + mode, "-timings", fixture / "compiler", obj, fixture / "stdlib"
                )
                if not i:
                    continue
                if i == args.samples:
                    rows[key + ".object_bytes"].append(obj.stat().st_size)
                rows[key + ".wall_ms"].append(elapsed)
                for phase, us in phase_times(log).items():
                    rows[f"{key}.{phase}_ms"].append(us / 1000)
    if not args.skip_meter:
        for name, tool, src in tools:
            requests, size = compiler_totals(tool, src, fixture, work / name, target)
            rows[f"self.{name}.requests"].append(requests)
            rows[f"self.{name}.requested_bytes"].append(size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", required=True, type=absolute)
    parser.add_argument("--src", default=ROOT.parent / "src", type=absolute)
    parser.add_argument("--baseline", type=absolute, help="older tool built from --fixture")
    parser.add_argument("--fixture", type=absolute, help="pinned src tree for self-compilation")
    parser.add_argument("--samples", type=positive, default=9)
    parser.add_argument("--files", type=positive, default=32)
    parser.add_argument("--functions", type=positive, default=64)
    parser.add_argument("--skip-meter", action="store_true")
    parser.add_argument("--only", choices=["self", "project", "macros"])
    parser.add_argument("--out", type=Path, required=True)
    target_option(parser)
    args = parser.parse_args()
    if args.darling and args.only not in ("self", "macros"):
        parser.error("select --only self or --only macros with --darling")
    if args.baseline and not args.fixture:
        parser.error("--baseline needs --fixture")
    rows = defaultdict(list)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as scratch:
        work = Path(scratch)
        if args.only == "macros":
            main = generate(work, "atl", args.files, args.functions)
            compare_macros(args, work, rows, main.replace("SEED", "2026"))
        else:
            if args.only != "project":
                self_compile(args, work, rows)
            if args.only != "self":
                synthetic(args, work, rows)
    save(args.out, rows, args.samples, Target(args.darling))


if __name__ == "__main__":
    main()
