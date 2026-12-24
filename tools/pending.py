# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Scale live fields, block cleanups and consumed constructor temporaries separately."""
import argparse
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from measure import ROOT, absolute, ordered, phase_times, positive, run, save


def program(case, count):
    yield """// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

from std.errors import CommonError

var total int64

struct Resource {
	var id int64

	@no_heap
	func new(initial_id int64) {
		if initial_id < 0 {
			return_err CommonError.InvalidValue
		}
		this.id = initial_id
	}

	@no_heap
	func destroy() {
		total = unchecked(total + this.id)
	}
}

struct Bundle {
"""
    fields = count if case in ("fields", "scoped", "outer") else 1
    for i in range(fields):
        yield f"\tvar field{i} Resource\n"
    yield "\n\t@no_heap\n\tfunc new(seed int64) {\n"
    if case == "outer":
        yield "\t\tscoped scratch := Resource.new(seed)?\n"
    for i in range(count):
        if case == "scoped":
            yield "\t\t{\n\t\t\tscoped scratch := Resource.new(seed)?\n"
        if i < fields:
            indent = "\t" if case == "scoped" else ""
            yield f"{indent}\t\tpending this.field{i} = Resource.new(unchecked(seed + {i}))?\n"
        if case in ("consume", "middle"):
            yield "\t\t{\n\t\t\tpending next := Resource.new(seed)?\n"
            if case == "middle":
                yield "\t\t\tpending tail := Resource.new(seed)?\n"
            yield "\t\t\tnext.destroy()\n"
            if case == "middle":
                yield "\t\t\ttail.destroy()\n"
        if case not in ("fields", "outer"):
            yield "\t\t}\n"
    yield "\t}\n\n\t@no_heap\n\tfunc destroy() {\n"
    for i in reversed(range(fields)):
        yield f"\t\tthis.field{i}.destroy()\n"
    yield """	}
}

@no_heap
func main() int32 {
	switch Bundle.new(1) {
		case .Success(bundle):
			bundle.destroy()
			return 0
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
        for case in ("fields", "scoped", "outer", "consume", "middle"):
            source.write_text("".join(program(case, count)), encoding="utf-8", newline="\n")
            for attempt in range(args.samples + 1):
                for name, tool in ordered(tools, attempt):
                    log, wall = run(tool, "obj", "-timings", source, work / (name + ".o"))
                    if attempt:
                        key = f"{case}.{count}.{name}"
                        rows[key + ".wall_ms"].append(wall)
                        phases = phase_times(log)
                        rows[key + ".resolve_ms"].append(phases["resolve"] / 1000)
                        rows[key + ".lower_ms"].append(phases["analyze + lower"] / 1000)
    save(args.out, rows, args.samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", required=True, type=absolute)
    parser.add_argument("--baseline", type=absolute)
    parser.add_argument("--samples", type=positive, default=7)
    parser.add_argument("--sizes", type=positive, nargs="+", default=[100, 200, 400, 800, 1600])
    parser.add_argument("--out", required=True, type=absolute)
    options = parser.parse_args()
    root = ROOT / ".local-build"
    root.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=root) as folder:
        measure(options, Path(folder))
