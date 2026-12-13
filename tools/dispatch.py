"""Compare short string switches over a range of case counts."""
import argparse
import re
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

from measure import EXE, ROOT, absolute, ordered, positive, run, save


def source(n, lang):
    template = ROOT / "targeted" / "frozen" / lang / f"scale.{lang}.in"
    indent = "    " if lang == "atl" else "\t"
    labels = [
        f'{indent * 2}case "render.{1000+i}":\n{indent * 3}return {(i*73+91) % 4093 + 1}'
        for i in range(n)
    ]
    return template.read_text().replace("@CASES@", "\n".join(labels)).replace("@COUNT@", str(n))


def compile_atl(work, tools, samples, key, rows):
    programs = {}
    for i in range(samples + 1):
        for name, compiler in ordered(tools, i):
            obj = work / (name + ".o")
            log, _ = run(compiler, "obj", "-timings", work / "main.atl", obj)
            if i:
                prefix = f"{key}.{name}."
                phases = re.findall(r"^.+?\s+(\d+) us$", log, re.MULTILINE)
                if not phases:
                    raise ValueError(f"missing phase timings: {log}")
                rows[prefix + "compile_us"].append(sum(map(int, phases)))
                rows[prefix + "object_bytes"].append(obj.stat().st_size)
    for name, compiler in tools:
        binary = work / (name + EXE)
        run(compiler, "link", work / (name + ".o"), compiler.parent / "runtime.o", binary)
        programs[name] = binary
    return programs


def benchmark(work, args, n, rows):
    key = f"keys{n}"
    for lang in ("atl", "go"):
        (work / ("main." + lang)).write_text(source(n, lang))
    tools = [("current", args.atl)]
    if args.baseline:
        tools.append(("baseline", args.baseline))
    programs = compile_atl(work, tools, args.samples, key, rows)
    programs["go"] = work / ("go" + EXE)
    run("go", "build", "-o", programs["go"], ".", cwd=work)

    reference = None
    for i in range(args.samples + 1):
        for name, program in ordered(list(programs.items()), i):
            log, _ = run(program)
            label, count, checksum, elapsed = log.split()
            if reference is None:
                reference = (count, checksum)
            if label != key + ".hit" or reference != (count, checksum) or int(elapsed) <= 0:
                raise ValueError(f"invalid dispatch measurement from {name}: {log}")
            if i:
                rows[f"{key}.{name}.ns_per_op"].append(int(elapsed) / int(count))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", type=absolute, required=True)
    parser.add_argument("--baseline", type=absolute)
    parser.add_argument("--samples", type=positive, default=9)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    rows = defaultdict(list)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as tmp:
        work = Path(tmp)
        for mod in ("atl.mod", "go.mod"):
            shutil.copyfile(ROOT / mod, work / mod)
        for folder in ("common/support", "internal/meter"):
            shutil.copytree(ROOT / folder, work / folder)
        for n in (2, 4, 8, 15, 16, 32, 64, 128, 256, 1024):
            benchmark(work, args, n, rows)
    save(args.out, rows, args.samples)


if __name__ == "__main__":
    main()
