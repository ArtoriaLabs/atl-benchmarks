# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Compare native builds on a common synthetic project and real ATL compiler sources."""
import argparse
import secrets
import tempfile
from collections import defaultdict
from pathlib import Path

from allocations import compiler_totals
from compiler_cases import compare_programs, TOPICS
from constraints import compare_constraints
from macros import compare_macros
from incremental import compare_edits
from comparisons import Comparisons
from measure import EXE, ROOT, absolute, check_program, ordered, phase_times, positive, run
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
    step = text[text.index("@pure" if atl else "func mix("):].strip()
    prefix = "" if atl else "package main\n\n"
    indent = "\t" if atl else "    "
    body = ""
    for n in range(files):
        chunk = prefix
        calls = ""
        if atl:
            prefix_main = f"from sample.unit{n} import group{n}\n"
            body += prefix_main
        for i in range(n * functions, (n + 1) * functions):
            chunk += step.replace("mix(", f"mix{i}(").replace("12345", str(i * 997 + 1)) + "\n\n"
            calls += f"{indent}x = mix{i}(x)\n"
        if atl:
            chunk += "@pure\n"
        chunk += f"func group{n}(x uint64) uint64 {{\n{calls}{indent}return x\n}}\n"
        (folder / f"unit{n}.{language}").write_text(chunk)
    steps = "".join(f"{indent}x = group{n}(x)\n" for n in range(files))
    signature = "func main() int32" if atl else "func main()"
    status = "\treturn 0\n" if atl else ""
    return prefix + body + f"\n{signature} {{\n{indent}x := uint64(SEED)\n{steps}{indent}println(x)\n{status}}}\n"


def generate_rust(work, files, functions):
    folder = work / "rust"
    folder.mkdir()
    (folder / "Cargo.toml").write_text(
        '[package]\nname="sample"\nversion="0.0.0"\nedition="2024"\n'
        '[[bin]]\nname="sample"\npath="main.rs"\n[workspace]\n'
    )
    source = (ROOT / "targeted/compiler/rust/step.rs").read_text()
    step = source[source.index("fn mix("):].strip()
    units = []
    for n in range(files):
        units.append(f"mod unit{n};")
        definitions = []
        calls = []
        for i in range(n * functions, (n + 1) * functions):
            definitions.append(step.replace("mix(", f"mix{i}(").replace("12345", str(i * 997 + 1)))
            calls.append(f"    x = mix{i}(x);")
        group = [f"pub fn group{n}(mut x: u64) -> u64 {{", *calls, "    x", "}"]
        (folder / f"unit{n}.rs").write_text("\n".join(definitions + group))
    calls = [f"    x = unit{n}::group{n}(x);" for n in range(files)]
    return "\n".join([*units, "fn main() {", "    let mut x = SEED_u64;", *calls, '    println!("{x}");', "}"])


def synthetic(args, work, rows, comparisons):
    settings = {"files": args.files, "functions": args.functions}
    topic = ROOT / "targeted/compiler"
    templates = {}
    if comparisons.needed("project", "go", [topic / "go/helpers_step.go"], **settings):
        templates["go"] = generate(work, "go", args.files, args.functions)
    templates["atl"] = generate(work, "atl", args.files, args.functions)
    if comparisons.needed("project", "rust", [topic / "rust/step.rs"], cargo=True, **settings):
        templates["rust"] = generate_rust(work, args.files, args.functions)

    # Reuse the same input sequence to check cached outputs. A new source
    # nonce keeps Go's persistent build cache from answering changed builds.
    nonce = secrets.token_hex(8)
    outputs = []
    for mode in ("release", "debug"):
        for i in range(args.samples + 1):
            expected = None
            for lang in ordered(list(templates), i):
                folder = work / lang
                main = folder / ("main.rs" if lang == "rust" else "main." + lang)
                seed = 123456789 + i
                main.write_text(templates[lang].replace("SEED", str(seed)) + f"\n// run {nonce}\n")
                out = folder / ("program" + EXE)
                if lang == "go":
                    flags = ["-gcflags=-N -l"] if mode == "debug" else []
                    command = ["go", "build", *flags, "-o", out, "."]
                elif lang == "rust":
                    flags = ["--release"] if mode == "release" else []
                    command = ["cargo", "build", "--offline", "--target-dir", folder / "target", *flags]
                    out = folder / "target" / mode / ("sample" + EXE)
                else:
                    command = [args.atl, "build", "-" + mode, "-cache", work / "cache", "-o", out, "."]
                key = f"project.{mode}.{lang}"
                _, fresh = run(*command, cwd=folder)
                _, cached = run(*command, cwd=folder)
                _, warm = run(*command, cwd=folder)
                value = check_program(out, work, f"check-{lang}-{mode}-{i}")
                if expected is not None and value != expected:
                    raise ValueError(f"output mismatch for seed {seed}")
                expected = value
                if i:
                    rows[key + ".changed_ms"].append(fresh)
                    rows[key + ".cached_ms"].append(cached)
                    rows[key + ".warm_ms"].append(warm)
                    rows[key + ".bytes"].append(out.stat().st_size)
            outputs.append(expected)
    comparisons.finish(rows, outputs)


def self_compile(args, work, rows):
    target = Target(args.darling)
    fixture = args.fixture or args.src
    tools = [("current", args.atl, args.src)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline, fixture))
    modes = (args.level,) if args.only == "self" and args.level else ("release", "debug")
    for mode in modes:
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
            requests, size = compiler_totals(tool, src, fixture, work / name, target, modes[0])
            rows[f"self.{name}.requests"].append(requests)
            rows[f"self.{name}.requested_bytes"].append(size)


CONSTRAINT_TOPICS = ("constraints", "bounds", "aliases", "initializers")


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
    parser.add_argument("--only", choices=["self", "project", "macros", "incremental", *CONSTRAINT_TOPICS, *TOPICS])
    parser.add_argument("--level", choices=["debug", "O1", "O2", "O3"],
                        help="build mode for --only self or --only incremental")
    parser.add_argument("--out", type=Path, required=True)
    target_option(parser)
    args = parser.parse_args()
    if args.darling and args.only not in ("self", "macros"):
        parser.error("select --only self or --only macros with --darling")
    if args.baseline and not args.fixture and args.only not in (*CONSTRAINT_TOPICS, *TOPICS) and not (
        args.only == "macros" and args.skip_meter
    ):
        parser.error("--baseline needs --fixture")
    comparisons = Comparisons(args, __file__, Target(args.darling))
    rows = defaultdict(list)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as scratch:
        work = Path(scratch)
        if args.only in CONSTRAINT_TOPICS:
            compare_constraints(args, work, rows)
        elif args.only in TOPICS:
            compare_programs(args, work, rows)
        elif args.only == "incremental":
            args.level = args.level or "O1"
            main = generate(work, "atl", args.files, args.functions)
            compare_edits(args, work, rows, main)
        elif args.only == "macros":
            main = generate(work, "atl", args.files, args.functions)
            compare_macros(args, work, rows, main.replace("SEED", "2026"))
        else:
            if args.only != "project":
                self_compile(args, work, rows)
            if args.only != "self":
                synthetic(args, work, rows, comparisons)
    comparisons.save(rows)


if __name__ == "__main__":
    main()
