"""Compare native switches over different key distributions and case counts."""
import argparse
import re
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

from measure import EXE, ROOT, absolute, ordered, positive, save
from target import Target, target_option


SIZES = (2, 4, 8, 15, 16, 32, 64, 128, 256, 1024)
STRINGS = {
    "keys": ("render.", ""),
    "middle": ("event.", ".ready"),
    "prefix": ("engine.scene.materials.renderer.", ""),
    "mixed": ("render.", ""),
}
PATTERNS = (("middle", 32), ("prefix", 128), ("mixed", 32), ("clusters", 128), ("sparse", 128))


def string_keys(pattern, n, atl):
    prefix, suffix = STRINGS[pattern]
    keys = [f'"{prefix}{1000+i}{suffix}"' for i in range(n)]
    if atl:
        expr = f'f"{prefix}{{id + 1000}}{suffix}"'
    else:
        expr = f'"{prefix}" + strconv.FormatInt(1000+id, 10)'
        if suffix:
            expr += f' + "{suffix}"'
    if pattern != "mixed":
        return keys, f"keys.append_reserved({expr})?" if atl else f"keys[i] = {expr}"

    keys[0] = '"engine.scene.materials.renderer.1000"'
    if atl:
        return keys, f"""if !id {{
            keys.append_reserved({keys[0]}.clone()?)?
        }} else {{
            keys.append_reserved({expr})?
        }}"""
    return keys, f"""if id == 0 {{
			keys[i] = strings.Clone({keys[0]})
		}} else {{
			keys[i] = {expr}
		}}"""


def integer_keys(pattern, n, atl):
    block = 8 if pattern == "clusters" else 1
    keys = [str((i // block) * 10000 + i % block) for i in range(n)]
    expr = f"(id / {block}) * 10000 + id % {block}"
    if atl:
        return keys, f"keys.append_reserved((id / {block}).wrap_mul(10000).wrap_add(id % {block}))?"
    return keys, f"keys[i] = {expr}"


def source(pattern, n, lang):
    template = ROOT / "targeted" / "frozen" / lang / f"scale.{lang}.in"
    atl = lang == "atl"
    indent = "    " if atl else "\t"
    if pattern in STRINGS:
        typ = "string"
        keys, setup = string_keys(pattern, n, atl)
    else:
        typ = "int64"
        keys, setup = integer_keys(pattern, n, atl)
    labels = [
        f"{indent * 2}case {key}:\n{indent * 3}return {(i*73+91) % 4093 + 1}"
        for i, key in enumerate(keys)
    ]
    imports = '\t"strconv"\n' if typ == "string" else ""
    if pattern == "mixed":
        imports += '\t"strings"\n'
    replacements = {
        "CASES": "\n".join(labels),
        "TYPE": typ,
        "ELEMENT": "@owned string" if atl and typ == "string" else typ,
        "SETUP": setup,
        "IMPORTS": imports,
        "COUNT": str(n),
        "NAME": f"{pattern}{n}",
    }
    content = template.read_text()
    for name, value in replacements.items():
        content = content.replace(f"@{name}@", value)
    return content


def compile_atl(work, tools, samples, key, rows, target):
    programs = {}
    for i in range(samples + 1):
        for name, compiler in ordered(tools, i):
            obj = work / (name + ".o")
            log, _ = target.run(compiler, "obj", "-timings", work / "main.atl", obj)
            if i:
                prefix = f"{key}.{name}."
                phases = re.findall(r"^.+?\s+(\d+) us$", log, re.MULTILINE)
                if not phases:
                    raise ValueError(f"missing phase timings: {log}")
                rows[prefix + "compile_us"].append(sum(map(int, phases)))
                rows[prefix + "object_bytes"].append(obj.stat().st_size)
    for name, compiler in tools:
        binary = work / (name + EXE)
        target.run(compiler, "link", work / (name + ".o"), compiler.parent / "runtime.o", binary)
        programs[name] = binary
    return programs


def benchmark(work, args, pattern, n, rows):
    key = f"{pattern}{n}"
    for lang in ("atl", "go"):
        (work / ("main." + lang)).write_text(source(pattern, n, lang))
    tools = [("current", args.atl)]
    if args.baseline:
        tools.append(("baseline", args.baseline))
    target = Target(args.darling)
    programs = compile_atl(work, tools, args.samples, key, rows, target)
    programs["go"] = work / ("go" + EXE)
    target.build_go(work, programs["go"])

    reference = None
    for i in range(args.samples + 1):
        for name, program in ordered(list(programs.items()), i):
            log, _ = target.run(program, go=name == "go")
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
    parser.add_argument("--only", choices=["scale", "patterns"])
    target_option(parser)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    rows = defaultdict(list)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as tmp:
        work = Path(tmp)
        for mod in ("atl.mod", "go.mod"):
            shutil.copyfile(ROOT / mod, work / mod)
        for folder in ("common/support", "internal/meter"):
            shutil.copytree(ROOT / folder, work / folder)
        if args.only != "patterns":
            for n in SIZES:
                benchmark(work, args, "keys", n, rows)
        if args.only != "scale":
            for pattern, n in PATTERNS:
                benchmark(work, args, pattern, n, rows)
    save(args.out, rows, args.samples, Target(args.darling))


if __name__ == "__main__":
    main()
