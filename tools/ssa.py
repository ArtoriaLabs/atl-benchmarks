# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure SSA growth when checked calls separate definitions from uses."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from measure import ROOT, absolute, ordered, phase_times, positive, run, save


def fan_in(count):
    # Unequal path lengths discover predecessors one at a time. Every
    # incoming value is 37, so no early conflict can end propagation.
    yield """// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

@pure
func classify(x int64) int64 {
	var value int64
	for {
"""
    for i in range(count):
        yield f"""		if x == {i} {{
			value = 37
			break
		}}
"""
    yield """		value = 37
		break
	}
	return value
}

@pure
func main() int32 {
	return classify(3) == 37 ? 0 : 1
}
"""


def program(case, count):
    if case == "fanin":
        yield from fan_in(count)
        return
    yield """// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

from std.errors import CommonError

@pure
func read(seed int64) Result<int64> {
	if seed < 0 {
		return_err CommonError.InvalidValue
	}
	return seed.wrap_mul(31)
}

@pure
func decode(seed int64) Result<int64> {
	var total int64
"""
    for i in range(count):
        yield f"\tx{i} := read(seed.wrap_add({i}))?\n"
        if case == "early":
            yield f"\ttotal = total.wrap_add(x{i})\n"
    if case == "independent":
        # Each field has its own merge, with uses delayed until the end.
        for i in range(count):
            yield f"\tif seed != {i} {{\n"
            yield f"\t\tx{i} = x{i}.wrap_add(1)\n"
            yield "\t}\n"
    elif case == "branch":
        yield "\tif seed > 5 {\n"
        for i in range(count):
            yield f"\t\tx{i} = x{i}.wrap_add(1)\n"
        yield "\t}\n"
    if case != "early":
        for i in range(count):
            yield f"\ttotal = total.wrap_add(x{i})\n"
    yield """	return total
}

@pure
func main() int32 {
	switch decode(7) {
		case .Success(value):
			return value == 0 ? 1 : 0
		case .Err(error):
			return 1
	}
}
"""


def measure(args, work):
    tools = [("current", args.atl)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline))
    rows = defaultdict(list)
    source = work / "main.atl"
    for count in args.sizes:
        for case in args.cases:
            source.write_text("".join(program(case, count)), encoding="utf-8", newline="\n")
            for attempt in range(args.samples + 1):
                for name, tool in ordered(tools, attempt):
                    log, wall = run(tool, "obj", "-O2", "-timings", "-verify-ir", source, work / (name + ".o"))
                    if attempt:
                        key = f"{case}.{count}.{name}"
                        rows[key + ".wall_ms"].append(wall)
                        phases = phase_times(log)
                        middle = next(t for phase, t in phases.items() if "middle end" in phase)
                        rows[key + ".ssa_ms"].append(middle / 1000)
                        for phase, us in phases.items():
                            if phase.strip() == "build SSA":
                                rows[key + ".build_ms"].append(us / 1000)
                            if phase.strip() == "propagate constants":
                                rows[key + ".propagate_ms"].append(us / 1000)
                        for metric, amount in re.findall(r"^SSA ([\w ]+) (\d+)$", log, re.MULTILINE):
                            rows[key + "." + metric.replace(" ", "_")].append(int(amount))
    save(args.out, rows, args.samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", required=True, type=absolute)
    parser.add_argument("--baseline", type=absolute)
    parser.add_argument("--samples", type=positive, default=7)
    cases = ("late", "early", "branch", "independent", "fanin")
    parser.add_argument("--cases", choices=cases, nargs="+", default=cases)
    parser.add_argument("--sizes", type=positive, nargs="+", default=[100, 200, 400, 800])
    parser.add_argument("--out", required=True, type=absolute)
    options = parser.parse_args()
    root = ROOT / ".local-build"
    root.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=root) as folder:
        measure(options, Path(folder))
