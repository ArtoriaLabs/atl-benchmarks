# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure SDK dependencies, branch-sensitive byte access and order proofs."""

import re

from measure import ordered, phase_times, run


TOPICS = ("sdk", "guards", "relations")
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


def relations():
    # Read through both declared and dynamically established edges. Every
    # capacity check is required to prove that the final subtraction fits.
    for count in (64, 256, 1024):
        fields = [f"x{i}" for i in range(count + 1)]
        pairs = list(zip(fields, fields[1:]))
        for shape in ("declared", "branches"):
            attrs = ""
            if shape == "declared":
                # The tightest bound is at the far end of the chain.
                rules = [f"{a} <= {b}" for a, b in reversed(pairs)]
                attrs = "from std.contracts import always\n\n@always("
                attrs += " && ".join([f"x{count} <= 65535", *rules]) + ")\n"
                body = f"=> this.x{count} - this.x0"
            else:
                checks = "".join(f"""		if this.{a} > this.{b} {{
			return 0
		}}
""" for a, b in pairs)
                body = f"""{{
{checks}		return this.x{count} - this.x0
	}}"""
            yield f"{count}.{shape}", f"""{attrs}struct Cursor {{
	var {", ".join(fields)} usize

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
    cases = {"sdk": members, "guards": guards, "relations": relations}[args.only]()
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
                for phase, us in phase_times(log).items():
                    rows[f"{key}.{phase.strip()}_ms"].append(us / 1000)
                for stat in ("source files", "generic function instances", "SSA values",
                             "redundant bounds checks", "program code"):
                    value = re.search(rf"^{stat} (\d+)", log, re.MULTILINE)
                    rows[f"{key}.{stat}"].append(int(value.group(1)))
