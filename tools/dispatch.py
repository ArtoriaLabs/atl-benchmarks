# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Compare native switches and immutable tables over varied key distributions."""
import argparse
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path
from string import Template

from comparisons import Comparisons
from measure import EXE, ROOT, absolute, ordered, phase_times, positive
from target import Target, target_option

SIZES = (2, 4, 8, 15, 16, 32, 64, 128, 256, 1024)
STRINGS = {
    "keys": ("render.", ""),
    "bodies": ("render.", ""),
    "middle": ("event.", ".ready"),
    "prefix": ("engine.scene.materials.renderer.", ""),
    "contains": ("engine.scene.materials.renderer.", ""),
    "values": ("engine.scene.materials.renderer.", ""),
    "mixed": ("render.", ""),
}
TABLES = (("contains", 1024), ("values", 1024))
PATTERNS = (
    ("middle", 32), ("prefix", 128), ("mixed", 32),
    ("bodies", 64), ("clusters", 128), ("sparse", 128),
)


def string_keys(pattern, n, atl):
    prefix, suffix = STRINGS[pattern]
    keys = [f'"{prefix}{1000+i}{suffix}"' for i in range(n)]
    if atl:
        expr = f'f"{prefix}{{id + 1000}}{suffix}"?'
    else:
        expr = f'"{prefix}" + strconv.FormatInt(1000+id, 10)'
        if suffix:
            expr += f' + "{suffix}"'
    if pattern != "mixed":
        return keys, f"keys.append_reserved({expr})?" if atl else f"keys[i] = {expr}"

    keys[0] = '"engine.scene.materials.renderer.1000"'
    if atl:
        return keys, f"""if id == 0 {{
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
        return keys, f"keys.append_reserved(unchecked((id / {block}) * 10000 + id % {block}))?"
    return keys, f"keys[i] = {expr}"


def score(i):
    return (i * 73 + 91) % 4093 + 1


def table(keys, atl):
    lines = ["const entries := {" if atl else "var entries = map[string]int32{"]
    lines.extend(f"\t{key}: {score(i)}," for i, key in enumerate(keys))
    lines.append("}")
    return "\n".join(lines) + "\n"


def classifier(keys, typ, bodies, atl):
    lines = ["@pure"] if atl else []
    if atl and not bodies:
        lines.append(f"func classify(key {typ}) int32 => switch key {{")
        lines.extend(f"\t{key} => {score(i)}," for i, key in enumerate(keys))
        lines.extend(["\t_ => 0,", "}"])
        return "\n".join(lines) + "\n"

    lines.append(f"func classify(key {typ}) int32 {{")
    if bodies:
        lines.append("\tvar result int32")
    lines.append("\tswitch key {")
    action = "result =" if bodies else "return"
    for i, key in enumerate(keys):
        lines.append(f"\t\tcase {key}:")
        lines.append(f"\t\t\t{action} {score(i)}")
    lines.append("\t}")
    lines.append("\t" + ("return result" if bodies else "return 0"))
    lines.append("}")
    return "\n".join(lines) + "\n"


def rust_source(pattern, n):
    template = ROOT / "targeted/frozen/rust/scale.rs.in"
    if pattern in STRINGS:
        keys, _ = string_keys(pattern, n, False)
        prefix, suffix = STRINGS[pattern]
        setup = f'format!("{prefix}{{}}{suffix}", id + 1000)'
        if pattern == "mixed":
            setup = f"if id == 0 {{ {keys[0]}.to_owned() }} else {{ {setup} }}"
        typ, arg = "&str", "key"
    else:
        keys, assignment = integer_keys(pattern, n, False)
        setup = assignment.split(" = ")[1]
        typ, arg = "i64", "*key"

    score_expr = "(id * 73 + 91) % 4093 + 1"
    classifier = table = ""
    if pattern in ("contains", "values"):
        entries = ",\n".join(f"({key}, {score(i)}_i32)" for i, key in enumerate(keys))
        table = f"let entries = std::collections::HashMap::from([{entries}]);"
        lookup = "entries[key.as_str()]"
        if pattern == "contains":
            lookup = "i32::from(entries.contains_key(key.as_str()))"
            score_expr = "1"
    else:
        arms = ",\n".join(f"{key} => {score(i)}" for i, key in enumerate(keys))
        match = f"match key {{\n{arms},\n_ => 0,\n}}"
        if pattern == "bodies":
            match = f"let result = {match};\nresult"
        classifier = f"fn classify(key: {typ}) -> i32 {{\n{match}\n}}\n"
        lookup = f"classify({arg})"

    return Template(template.read_text()).substitute(
        COUNT=n, NAME=f"{pattern}{n}", SETUP=setup, TABLE=table, SCORE=score_expr, LOOKUP=lookup
    ) + "\n" + classifier


def source(pattern, n, lang):
    template = ROOT / "targeted" / "frozen" / lang / f"scale.{lang}.in"
    atl = lang == "atl"
    if pattern in STRINGS:
        typ = "string"
        keys, setup = string_keys(pattern, n, atl)
    else:
        typ = "int64"
        keys, setup = integer_keys(pattern, n, atl)
    name = f'"{pattern}{n}"'
    if atl:
        lookup = {
            "contains": "(entries.contains(key) ? 1 : 0)",
            "values": "entries[key]?",
        }.get(pattern, "classify(key)")
        expected = "1" if pattern == "contains" else "unchecked((id * 73 + 91) % 4093 + 1)"
        storage = "@owned string" if typ == "string" else typ
        statement = setup.replace("\n", " \\\n")
        definitions = (
            f"#define ELEMENT {storage}\n"
            f"#define COUNT {n}\n"
            f"#define NAME {name}\n"
            f"#define SETUP(keys, id) {statement}\n"
            f"#define LOOKUP(key) {lookup}\n"
            f"#define SCORE(id) {expected}\n"
        )
        content = definitions + template.read_text()
    else:
        imports = '\t"strconv"\n' if typ == "string" else ""
        if pattern == "mixed":
            imports += '\t"strings"\n'
        expected = "(id*73+91)%4093 + 1"
        update = "sum += int64(classify(key))"
        if pattern == "contains":
            expected = "1"
            update = """if _, ok := entries[key]; ok {
                sum++
            }"""
        elif pattern == "values":
            update = """value, ok := entries[key]
            if !ok {
                panic("missing benchmark key")
            }
            sum += int64(value)"""
        content = Template(template.read_text()).substitute(
            IMPORTS=imports, ELEMENT=typ, SETUP=setup, COUNT=n, NAME=name,
            SCORE=expected, UPDATE=update
        )
    if pattern in ("contains", "values"):
        return content + "\n" + table(keys, atl)
    return content + "\n" + classifier(keys, typ, pattern == "bodies", atl)


def compile_atl(work, tools, samples, key, rows, target):
    programs = {}
    source_path = work / "main.atl"
    for i in range(samples + 1):
        for name, compiler in ordered(tools, i):
            obj = work / (name + ".o")
            log, _ = target.run(compiler, "obj", "-bench", "-timings", source_path, obj)
            if i:
                prefix = f"{key}.{name}."
                phases = phase_times(log, through="encode")
                rows[prefix + "compile_us"].append(sum(phases.values()))
                rows[prefix + "object_bytes"].append(obj.stat().st_size)
    for name, compiler in tools:
        binary = work / (key + "-" + name + EXE)
        target.run(compiler, "link", work / (name + ".o"), binary)
        programs[name] = binary
    return programs


def benchmark(work, args, pattern, n, rows, comparisons, target):
    key = f"{pattern}{n}"
    (work / "main.atl").write_text(source(pattern, n, "atl"))
    topic = ROOT / "targeted/frozen"
    go_inputs = [topic / "go/scale.go.in", ROOT / "go.mod", *(ROOT / "internal/meter").glob("*.go")]
    rust_inputs = [topic / "rust/scale.rs.in", ROOT / "internal/rust/meter.rs"]
    tools = [("current", args.atl)]
    if args.baseline:
        tools.append(("baseline", args.baseline))
    programs = compile_atl(work, tools, args.samples, key, rows, target)
    if comparisons.needed(key, "go", go_inputs):
        (work / "main.go").write_text(source(pattern, n, "go"))
        programs["go"] = work / (key + "-go" + EXE)
        target.build_go(work, programs["go"])
    if comparisons.needed(key, "rust", rust_inputs):
        source_path = work / "main.rs"
        source_path.write_text(rust_source(pattern, n))
        programs["rust"] = work / (key + "-rust" + EXE)
        target.build_rust(source_path, programs["rust"])

    reference = None
    for i in range(args.samples + 1):
        for name, program in ordered(list(programs.items()), i):
            flags = [] if name in ("go", "rust") else ["-raw"]
            log, _ = target.run(program, *flags, go=name == "go")
            record = log.split()
            if len(record) != 4:
                raise ValueError(f"expected one {key} measurement from {name}, got {log!r}")
            label, count, checksum, elapsed = record
            if reference is None:
                reference = (count, checksum)
            if label != key + ".hit" or reference != (count, checksum) or int(elapsed) <= 0:
                raise ValueError(f"invalid dispatch measurement from {name}: {log}")
            if i:
                rows[f"{key}.{name}.ns_per_op"].append(int(elapsed) / int(count))
    comparisons.finish(rows, list(reference))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", type=absolute, required=True)
    parser.add_argument("--baseline", type=absolute)
    parser.add_argument("--samples", type=positive, default=9)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", choices=["scale", "patterns", "tables"])
    target_option(parser)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    target = Target(args.darling)
    comparisons = Comparisons(args, __file__, target)
    rows = {}
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as tmp:
        work = Path(tmp)
        shutil.copyfile(ROOT / "atl.mod", work / "atl.mod")
        if not args.atl_only:
            shutil.copyfile(ROOT / "go.mod", work / "go.mod")
            shutil.copytree(ROOT / "internal/meter", work / "internal/meter")
            if not args.no_rust:
                shutil.copyfile(ROOT / "internal/rust/meter.rs", work / "meter.rs")
        cases = []
        if args.only in (None, "scale"):
            cases.extend(("keys", n) for n in SIZES)
        if args.only in (None, "patterns"):
            cases.extend(PATTERNS)
        if args.only in (None, "tables"):
            cases.extend(TABLES)
        for pattern, n in cases:
            measurements = defaultdict(list)
            benchmark(work, args, pattern, n, measurements, comparisons, target)
            rows.update(measurements)
    comparisons.save(rows)


if __name__ == "__main__":
    main()
