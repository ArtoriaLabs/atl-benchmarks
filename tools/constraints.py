# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Vary the source order of the same chain of associated-type requirements."""
from measure import ordered, phase_times, run


def chain(length, reverse):
    params = ", ".join(f"P{i} Any" for i in range(length + 1))
    clauses = ["P0 is Source"]
    clauses.extend(f"P{i} is Feed<P{i - 1}.Item>" for i in range(1, length + 1))
    if reverse:
        clauses.reverse()
    return f"""// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

from std.generics import Any
from std.contracts import always

interface Source {{
	type Item Any
}}

interface Feed<T Any> {{
	type Item Any

	@pure
	func read() T
}}

struct Chain<{params}> {{
	@always({" && ".join(clauses)})
	@pure
	func available() bool {{
		return true
	}}
}}

@pure
func main() int32 {{
	return 0
}}
"""


def compare_constraints(args, work, rows):
    tools = [("current", args.atl)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline))
    for length in (256, 1024, 4096):
        cases = []
        for order in ("forward", "reverse"):
            source = work / f"{order}.atl"
            source.write_text(chain(length, order == "reverse"), encoding="utf8")
            cases.append((order, source))
        for i in range(args.samples + 1):
            for order, source in ordered(cases, i // 2):
                for name, tool in ordered(tools, i):
                    log, elapsed = run(tool, "check", "-timings", source)
                    phases = phase_times(log, through="analyze + lower")
                    if i:
                        key = f"constraints.{length}.{order}.{name}"
                        rows[key + ".wall_ms"].append(elapsed)
                        for phase, us in phases.items():
                            rows[f"{key}.{phase}_ms"].append(us / 1000)
