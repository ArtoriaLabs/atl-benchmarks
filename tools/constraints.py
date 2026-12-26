# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Compare requirement order, long signatures and shared contract expressions."""
from measure import ordered, phase_times, run


HEADER = """// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

"""


SOURCE = """
interface Source {
	type Item Any
}

interface Feed<T Any> {
	type Item Any

	@pure
	func read() T
}

"""

MAIN = """
@pure
func main() int32 => 0
"""


def chain(length, shape):
    clauses = []
    if shape == "params":
        params = [f"P{i} Feed<P{i - 1}.Item>" for i in range(length, 0, -1)]
        params.append("P0 Source")
    elif shape == "repeated":
        params = ["P0 Source", "P1 Any"]
        clauses = ["P1 is Feed<P0.Item>"] * length
    else:
        params = [f"P{i} Any" for i in range(length + 1)]
        clauses = ["P0 is Source"]
        clauses.extend(f"P{i} is Feed<P{i - 1}.Item>" for i in range(1, length + 1))
        if shape == "reverse":
            clauses.reverse()
    condition = f"\t@always({' && '.join(clauses)})\n" if clauses else ""
    argument = "" if clauses else f"@borrow value P{length}"
    imports = "from std.generics import Any\n"
    if clauses:
        imports += "from std.contracts import always\n"
    return HEADER + imports + SOURCE + f"""struct Chain<{", ".join(params)}> {{
{condition}	@pure
	func available({argument}) bool => true
}}
""" + MAIN


def flat(length, operator):
    expression = operator.join(["Plain", "Copyable"] * (length // 2))
    return HEADER + f"""from std.generics import Plain, Copyable

type Bound = {expression}

@pure
func accept<T Bound>(value T) bool => true
""" + MAIN


def shared(depth):
    # The number of paths doubles at each level, but the syntax only grows
    # by two references to the same alias. Force member and projection lookup.
    aliases = ["type A0 = Reader & Plain"]
    for i in range(1, depth + 1):
        aliases.append(f"type A{i} = (A{i-1} & Plain) | (A{i-1} & Copyable)")
    return HEADER + """from std.generics import Plain, Copyable

interface Reader {
	type Item Plain

	@pure
	func read() Item
}

""" + "\n".join(aliases) + f"""

@pure
func read_value<T A{depth}>(input T) T.Item => input.read()
""" + MAIN


def initializers(length, order):
    lines = ["const n0 usize = 0"]
    for i in range(1, length + 1):
        lines.append(f"const n{i} = n{i - 1} + 1")
    if order in ("reverse", "layout"):
        lines.reverse()
    elif order == "shared":
        # One forward reference per term and a common dependency. A
        # resolver that repeatedly evaluates the suffix becomes quadratic.
        lines = [f"const n{i} = n{i + 1} + unit" for i in range(length)]
        lines.extend([f"const n{length} usize = 0", "const unit usize = 1"])
    root = 0 if order == "shared" else length
    if order == "layout":
        lines.insert(0, f"struct Packet {{\n\tvar data byte[n{root}]\n}}")
    return HEADER + "\n".join(lines) + f"\n\n@pure\nfunc count() usize => n{root}\n"


def cases(topic, length):
    if topic == "initializers":
        return {order: initializers(length, order) for order in ("forward", "reverse", "shared", "layout")}
    if topic == "aliases":
        return {"shared": shared(length)}
    if topic == "bounds":
        return {
            "params": chain(length, "params"),
            "repeated": chain(length, "repeated"),
            "intersection": flat(length, " & "),
            "union": flat(length, " | "),
        }
    return {order: chain(length, order) for order in ("forward", "reverse")}


def compare_constraints(args, work, rows):
    tools = [("current", args.atl)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline))
    sizes = (8, 12, 15) if args.only == "aliases" else (256, 1024, 4096)
    if args.only == "initializers":
        sizes = (1024, 4096, 16384)
    for length in sizes:
        sources = []
        for shape, text in cases(args.only, length).items():
            source = work / f"{shape}.atl"
            source.write_text(text, encoding="utf8")
            sources.append((shape, source))
        for i in range(args.samples + 1):
            for shape, source in ordered(sources, i // 2):
                for name, tool in ordered(tools, i):
                    log, elapsed = run(tool, "check", "-timings", source)
                    phases = phase_times(log, through="analyze + lower")
                    if i:
                        key = f"{args.only}.{length}.{shape}.{name}"
                        rows[key + ".wall_ms"].append(elapsed)
                        for phase, us in phases.items():
                            rows[f"{key}.{phase}_ms"].append(us / 1000)
