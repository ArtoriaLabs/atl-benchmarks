# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure source discovery, switch lowering and compile-time proofs."""

import re

from measure import ordered, phase_times, run


TOPICS = ("sdk", "receivers", "guards", "relations", "switches")
HEADER = """// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

"""


def members():
    expressions = {
        "plain": "unchecked(a + b)",
        "method": "Multiplier{}.product(a, b)",
        "integer": "a.wrap_add(b)",
        "float": "int32.wrap(float32(1.5).bits())",
        "length": 'int32.wrap("abc".len)',
    }
    for name, expr in expressions.items():
        record = ""
        if name == "method":
            record = """struct Multiplier {
	@pure
	func product(x, y int32) int32 => unchecked(x * y)
}

"""
        yield name, f"""{record}var a, b int32

@no_heap
func main() int32 => {expr}
"""


def receivers():
    # Increasing numbers of static calls share a single alias chain.
    # The control uses the builtin spelling in otherwise identical source.
    for count in (64, 256, 1024):
        aliases = "".join(f"type Other{i} = byte\n" for i in range(count))
        aliases += "type Id0 = int32\n"
        aliases += "".join(f"type Id{i} = Id{i - 1}\n" for i in range(1, 64))
        for name, receiver in (("direct", "int32"), ("alias", "Id63")):
            calls = f"\t{receiver}.parse(text).ignore_error()\n" * count
            yield f"{count}.{name}", f"""{aliases}
@pure
func scan(text string) {{
{calls}}}

@pure
func main() int32 {{
	scan("42")
	return 0
}}
"""


def switches():
    # A dense numeric table isolates checking. The text classifier also
    # measures the cost of choosing a dispatch strategy and emitting it.
    for count in (64, 256, 1024):
        for kind, typ, input_value in (("integer", "int32", "77"), ("text", "string", '"cmd0077"')):
            arms = []
            for i in range(count):
                key = str(i) if kind == "integer" else f'"cmd{i:04d}"'
                arms.append(f"\t{key} => {(19 * i) % 113},\n")
            yield f"{count}.{kind}", f"""var key {typ} = {input_value}

@pure
func classify(value {typ}) int32 => switch value {{
{"".join(arms)}\t_ => -1,
}}

@no_heap
func main() int32 => classify(key)
"""


def guards():
    for count in (64, 256, 1024):
        for shape in ("windows", "siblings"):
            lines = []
            if shape == "siblings":
                lines.append("\t@readonly var length isize = data.len\n")
            for k in range(1, count + 1):
                # Each sibling's load reaches one byte beyond its own proof.
                # No previous branch may supply the missing byte.
                if shape == "siblings":
                    guard = f"length >= {k * 8}"
                    offset = str(k * 8 - 7)
                else:
                    guard = f"data.len >= {k * 8} && i <= data.len - {k * 8}"
                    offset = f"i + {k * 8 - 8}"
                lines.append(f"""	if {guard} {{
		word := data.get_le<uint64>({offset}) ?? 1
		total = total ^ word
	}}
""")
            body = "".join(lines)
            yield f"{count}.{shape}", f"""@pure
func read(data byte[], i usize) uint64 {{
	var total uint64
{body}	return total
}}

var storage byte[{count * 8}]
var first usize

@no_heap
func main() int32 => int32.wrap(read(storage, first))
"""


def ordered_guards(pairs, indent):
    return "".join(f"{indent}if this.{a} > this.{b} {{\n{indent}\treturn 0\n{indent}}}\n"
                   for a, b in pairs)


def relations():
    # Read through both declared and dynamically established edges. Every
    # capacity check is required to prove that the final subtraction fits.
    for count in (64, 256, 1024):
        fields = [f"x{i}" for i in range(count + 1)]
        pairs = list(zip(fields, fields[1:]))
        for shape in ("declared", "branches", "join"):
            attrs = ""
            extra = ""
            if shape == "declared":
                # The tightest bound is at the far end of the chain.
                rules = [f"{a} <= {b}" for a, b in reversed(pairs)]
                attrs = "from std.contracts import always\n\n@always("
                attrs += " && ".join([f"x{count} <= 65535", *rules]) + ")\n"
                body = f"=> this.x{count} - this.x0"
            elif shape == "branches":
                checks = ordered_guards(pairs, "\t\t")
                body = f"""{{
{checks}		return this.x{count} - this.x0
	}}"""
            else:
                # Both paths prove the same facts in different orders.
                # The join must retain every edge to prove the subtraction.
                extra = "\n\tvar reverse bool"
                forward = ordered_guards(pairs, "\t\t\t")
                reverse = ordered_guards(reversed(pairs), "\t\t\t")
                body = f"""{{
		if this.reverse {{
{reverse}		}} else {{
{forward}		}}
		return this.x{count} - this.x0
	}}"""
            yield f"{count}.{shape}", f"""{attrs}struct Cursor {{
	var {", ".join(fields)} usize{extra}

	@pure
	func distance() usize {body}
}}

var row Cursor

@no_heap
func main() int32 => int32.wrap(row.distance())
"""


def compare_programs(args, work, rows):
    tools = [("current", args.atl)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline))
    sources = []
    generators = {
        "sdk": members,
        "receivers": receivers,
        "guards": guards,
        "relations": relations,
        "switches": switches,
    }
    cases = generators[args.only]()
    for name, body in cases:
        source = work / f"{name}.atl"
        source.write_text(HEADER + body, encoding="utf-8")
        sources.append((name, source))
    for sample in range(args.samples + 1):
        for name, source in ordered(sources, sample // 2):
            for version, tool in ordered(tools, sample):
                obj = work / f"{version}.o"
                log, elapsed = run(tool, "obj", "-O2", "-timings", "-o", obj, source)
                if not sample:
                    continue
                key = f"{args.only}.{name}.{version}"
                rows[key + ".wall_ms"].append(elapsed)
                rows[key + ".object_bytes"].append(obj.stat().st_size)
                for phase, us in phase_times(log).items():
                    rows[f"{key}.{phase.strip()}_ms"].append(us / 1000)
                for stat in ("source files", "generic function instances", "SSA values",
                             "redundant bounds checks", "program code"):
                    value = re.search(rf"^{stat} (\d+)", log, re.MULTILINE)
                    rows[f"{key}.{stat}"].append(int(value.group(1)))
