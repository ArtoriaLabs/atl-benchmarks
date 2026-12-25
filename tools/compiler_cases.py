# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure source discovery, switch lowering and compile-time proofs."""

import re

from measure import ordered, phase_times, run


TOPICS = ("sdk", "output", "payloads", "callbacks", "conversions", "receivers", "guards", "relations", "switches", "scopes",
          "arrays", "index_joins", "offsets", "returns", "reservations", "initializers", "lifetimes", "gaps", "imports",
          "loops")
HEADER = """// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

"""


def members():
    expressions = {
        "plain": "unchecked(a + b)",
        "method": "Multiplier{}.product(a, b)",
        "integer": "a.wrap_add(b)",
        "wrap": "int32.wrap(unchecked(int64(a) * 11))",
        "rotate": "a.rotate_left(b)",
        "scan": "a.leading_zeros()",
        "reverse": "a.swap_bytes()",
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
    yield "try_from", """var raw int64

@no_heap
func main() int32 {
	result := int32.try_from(raw)
	if result is Result.Err(_) {
		return -1
	}
	return result.value
}
"""


def output():
    yield "empty", "func main() => println()\n"
    yield "literal", 'func main() => println("hello")\n'
    yield "mixed", 'var n int32\n\nfunc main() => println("index", n, n < 0)\n'
    # Keep the input dynamic. Crossing 256 cases changes the tag width
    # and the availability of zero as an unused tag.
    for count in (2, 255, 256, 257):
        cases = ", ".join(f"Case{i}" for i in range(count))
        yield f"{count}.cases", f"""oneof Event {{
	@default {cases}
}}

var event Event

func main() => println(event)
"""


def initializers():
    # Reverse the required fields and leave one default at the end.
    # Only the partial literal needs a default image.
    for count in (256, 1024, 4096):
        for partial in (True, False):
            label = "partial" if partial else "complete"
            lines = ["struct Row {"]
            lines.extend(f"\t@required var column{i} int32" for i in range(count))
            lines.append("\tvar version int32 = 1\n}")
            lines.append("\n@pure\nfunc row(value int32) Row => Row{")
            lines.extend(f"\tcolumn{i}: value," for i in reversed(range(count)))
            if not partial:
                lines.append("\tversion: 1,")
            lines.append("}\n\nvar seed int32\n\n@no_heap\nfunc main() int32 {")
            lines.append("\titem := row(seed)\n\treturn item.column0 ^ item.version ^ 1\n}")
            yield f"{count}.{label}", "\n".join(lines) + "\n"


def lifetimes():
    # The final owner is thread-bound. Each list and its parent therefore
    # lose transferability. Reversing the declarations removes forward edges.
    for count in (64, 256, 1024):
        nodes = [f"@transferable\nstruct Node{i} {{ var children List<@owned Node{i + 1}> }}"
                 for i in range(count)]
        nodes.append(f"struct Node{count} {{ var data bytes }}")
        for order, declarations in (("forward", nodes), ("reverse", reversed(nodes))):
            lines = ["from std.memory.ownership import transferable", *declarations,
                     "@pure\nfunc main() int32 => 0"]
            yield f"{count}.{order}", "\n\n".join(lines) + "\n"


def callbacks():
    # Keep all signatures and handlers live. Reuse the same shape to
    # separate the cost of grouping from that of lowering the calls.
    for count in (256, 1024, 4096):
        for shared in (True, False):
            label = "shared" if shared else "distinct"
            lines = []
            for i in range(count):
                signature = 0 if shared else i
                if not shared or i == 0:
                    lines.append(f"type Action{i} = func(value int32) int32")
                lines.append(f"""@pure
func step{i}(value int32) int32 => value ^ {i}

func invoke{i}(value int32) int32 {{
	var action Action{signature} = step{i}
	return action(value)
}}
""")
            lines.append("func main() int32 {\n\tvar state int32")
            lines.extend(f"\tstate = invoke{i}(state)" for i in range(count))
            lines.append("\treturn state\n}")
            yield f"{count}.{label}", "\n".join(lines) + "\n"


def payloads():
    # Each payload has distinct identity and an identical layout. The
    # formatter's literal is unique so constant pooling cannot hide it.
    for count in (64, 256, 1024):
        for mode in ("typed", "get", "drop", "custom", "print"):
            lines = []
            if mode == "custom":
                lines.append("from std.text.format import ReprWriter\n")
            for i in range(count):
                name = f"EngineInternalFailure{i:04}"
                lines.append(f"struct {name} {{\n\tvar code int32")
                if mode == "custom":
                    lines.append(f"""
	@readonly
	func repr(@borrow_mut out ReprWriter) Result => out.write("EngineFormatBody{i:04}")""")
                lines.append("}\n")
                if mode == "typed":
                    lines.append(f"""@pure
func sample{i}() Result<void, {name}> {{
	return_err {name}{{code: {i}}}
}}""")
                    continue
                lines.append(f"func sample{i}() Result {{")
                if mode == "get":
                    lines.append("\tscoped failure := Error.Native(4)")
                    lines.append(f"\tassert(failure.get<{name}>() == null)?")
                else:
                    lines.append(f"\tscoped failure := Error.box({name}{{code: {i}}})?")
                    if mode == "print":
                        lines.append("\tprintln(failure)")
                lines.append("}\n")
            if mode == "typed":
                lines.append("@pure")
            lines.append("func main() {")
            lines.extend(f"\tsample{i}().ignore_error()" for i in range(count))
            lines.append("}")
            yield f"{count}.{mode}", "\n".join(lines) + "\n"


def reservations():
    # The length is unknown on entry. Each successful append establishes
    # a new length, preserving a chain of immutable earlier values.
    for count in (64, 256, 1024):
        for name, parameter, argument in (
            ("append", "byte", "17"),
            ("extend", "byte[]", '"abc"'),
        ):
            calls = "\n\t".join([f"out.{name}(value)?"] * count)
            yield f"{count}.{name}", f"""func fill(@borrow_mut out bytes, value {parameter}) Result {{
	{calls}
}}

func example() Result {{
	scoped out := bytes.new()?
	fill(out, {argument})?
}}

func main() int32 {{
	status := example()
	if status is Result.Err {{
		status.ignore_error()
		return 1
	}}
	return 0
}}
"""


def conversions():
    # Each static call has the same signature but a distinct, dynamic
    # argument. The direct expression is the equivalent method body.
    forms = {
        "unchecked": "unchecked(int32(value ^ {i}))",
        "wrap": "int32.wrap(value ^ {i})",
        "checked": "checked(int32(value ^ {i}))?",
        "try_from": "int32.try_from(value ^ {i})?",
    }
    for count in (64, 256, 1024):
        for name, form in forms.items():
            calls = "".join(f"\tword = {form.format(i=i)}\n\ttotal = unchecked(total + word)\n"
                            for i in range(1, count + 1))
            yield f"{count}.{name}", f"""var input int64

@pure
func accumulate(value int64) Result<int32> {{
	var total, word int32
{calls}	return total
}}

@no_heap
func main() int32 {{
	result := accumulate(input)
	if result is Result.Err(_) {{
		return -1
	}}
	return result.value
}}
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


def loops():
    # Each sibling has its own borrowed descriptor and two local bindings.
    # Only the use in its own body can keep that borrow alive on a back edge.
    for count in (128, 512, 2048):
        bodies = []
        for i in range(count):
            bodies.append(f"""	{{
		@borrow part{i} := input[..]
		for item{i} in part{i} {{
			value{i} := item{i} ^ {i}
			total ^= value{i}
		}}
	}}""")
        yield f"{count}.siblings", """@pure
func visit(input int32[]) int32 {
	var total int32
""" + "\n".join(bodies) + """
	return total
}

var data int32[4]

@no_heap
func main() int32 => visit(data)
"""


def scopes():
    # Compare many children of one type with disjoint scopes that all
    # declare a child of the same name. Both need unqualified lookups.
    for count in (64, 256, 1024):
        fields = "\n".join(f"\tvar field{i} int32" for i in range(count))
        methods = "\n".join(
            f"\t@pure\n\tfunc read{i}(arg{i} int32) int32 => this.field{i} ^ arg{i}"
            for i in range(count)
        )
        yield f"{count}.fields", f"""struct Directory {{
{fields}
{methods}
}}

@pure
func main() int32 => Directory{{}}.read{count - 1}(42)
"""
        for shape in ("siblings", "owners"):
            lines = []
            if shape == "siblings":
                lines.append("struct Directory {\n")
            for i in range(count):
                child = f"Item{i}" if shape == "siblings" else "Item"
                if shape == "owners":
                    lines.append(f"struct Directory{i} {{\n")
                lines.append(f"""
	struct {child} {{
		var value int32
	}}

	@pure
	func read{i}(item {child}) int32 {{
		copy := item
		return copy.value
	}}
""")
                if shape == "owners":
                    lines.append("}\n")
            if shape == "siblings":
                lines.append("}\n")
            owner = "Directory" if shape == "siblings" else f"Directory{count - 1}"
            lines.append(f"""
@pure
func main() int32 => {owner}{{}}.read{count - 1}({owner}.{child}{{value: 42}})
""")
            yield f"{count}.{shape}", "".join(lines)


def arrays():
    # Keep the same number of type uses. Only the number of distinct
    # fixed extents changes. An unrelated method must stay uninstantiated.
    for count in (256, 1024, 4096):
        for shape in ("shared", "distinct"):
            lines = []
            for i in range(count):
                extent = i + 1 if shape == "distinct" else count
                lines.append(f"@pure\nfunc width{i}(data byte[{extent}]) usize => data.len\n")
            lines.append(f"""
@pure
func main() int32 {{
	var data byte[{count}]
	return width{count - 1}(data) == {count} ? 42 : 0
}}
""")
            yield f"{count}.{shape}", "".join(lines)


def index_joins():
    # Both traversals have the same symbolic limit. No constant array size
    # or guard at the final access can substitute for joining the arms.
    for count in (64, 256, 1024):
        fields = [f"pos{i}" for i in range(count)]
        guards = "\n".join(f"\tif indices.{key} >= data.len {{\n\t\treturn 0\n\t}}" for key in fields)
        # All comparisons share a high-degree endpoint. A subtraction
        # must not expand every one of these edges in every arm.
        arms = "\n".join(f"\t\t{i} => data.len - 1 - indices.{key}," for i, key in enumerate(fields))
        yield f"{count}.shared", f"""struct Positions {{
	var {", ".join(fields)} usize
}}

var offsets Positions
var selector int32

@pure
func read(data byte[], indices Positions, code int32) byte {{
{guards}
	index := switch code {{
{arms}
		_ => indices.pos0,
	}}
	return data[index]
}}

@no_heap
func main() int32 {{
	var data byte[8]
	return int32(read(data, offsets, selector))
}}
"""
        for shape in ("switch", "choices"):
            if shape == "switch":
                arms = ["i" if i % 2 == 0 else "data.len - 1 - i" for i in range(count)]
                lines = ["index := switch code {"]
                lines += [f"\t{k} => {arm}," for k, arm in enumerate(arms)]
                lines += ["\t_ => i,", "}"]
            else:
                lines = ["index := i"]
                lines += [f"index = code == {i} ? data.len - 1 - i : index" for i in range(count)]
            body = "\n\t\t".join(lines)
            yield f"{count}.{shape}", f"""var selector int32

@pure
func scan(data byte[], code int32) uint32 {{
	var sum uint32
	for i in 0..data.len {{
		{body}
		sum = unchecked(sum + uint32(data[index]))
	}}
	return sum
}}

@no_heap
func main() int32 {{
	var data byte[8]
	return int32.wrap(scan(data, selector))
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


def offsets():
    # Keep all bounds live at once. A linear search of every edge incident
    # on the shared length for every access would make this quadratic.
    for count in (64, 256, 1024):
        fields = [f"start{i}" for i in range(count)]
        for shape in ("direct", "saved", "window"):
            guards = []
            reads = []
            for i, field in enumerate(fields):
                start = f"positions.{field}"
                if shape == "direct":
                    guard = f"{start} >= data.len || {start} + 2 >= data.len"
                else:
                    guards.append(f"if {start} >= data.len {{\n\t\treturn 0\n\t}}")
                    guards.append(f"left{i} := data.len - {start}")
                    guard = f"left{i} < 3"
                guards.append(f"if {guard} {{\n\t\treturn 0\n\t}}")
                if shape == "window":
                    reads.append(f"@borrow part{i} := data[{start}..{start} + 3]")
                    access = f"part{i}[2]"
                else:
                    access = f"data[{start} + 2]"
                reads.append(f"total = unchecked(total + uint32({access}))")
            body = "\n\t".join([*guards, "var total uint32", *reads])
            yield f"{count}.{shape}", f"""struct Positions {{
	var {", ".join(fields)} usize
}}

@pure
func scan(data byte[], positions Positions) uint32 {{
	{body}
	return total
}}

var offsets Positions
var storage byte[128]

@no_heap
func main() int32 => int32.wrap(scan(storage, offsets))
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


def gaps():
    # Only the last addition needs a multi-edge proof. A diamond chain
    # has 2**count paths but only 4 * count comparisons.
    for count in (64, 256, 1024):
        for shape in ("chain", "diamonds", "cycles"):
            fields = ["x0"]
            guards = []
            for i in range(count):
                a, b = f"x{i}", f"x{i + 1}"
                if shape == "diamonds":
                    fields.extend([f"left{i}", f"right{i}"])
                    guards.extend([(a, ">=", f"left{i}"), (f"left{i}", ">=", b),
                                   (a, ">=", f"right{i}"), (f"right{i}", ">=", b)])
                elif shape == "cycles":
                    fields.append(f"peer{i}")
                    guards.extend([(a, ">", f"peer{i}"), (f"peer{i}", ">", a), (f"peer{i}", ">=", b)])
                else:
                    guards.append((a, ">=", b))
                fields.append(b)
            checks = "\n".join(
                f"\t\tif this.{x} {op} this.{y} {{\n\t\t\treturn 0\n\t\t}}"
                for x, op, y in guards
            )
            gap = count * (2 if shape == "diamonds" else 1)
            yield f"{count}.{shape}", f"""struct Bounds {{
	var {", ".join(fields)} usize

	@pure
	func advance() usize {{
{checks}
		return this.x0 + {gap}
	}}
}}

var row Bounds

@no_heap
func main() int32 => int32.wrap(row.advance())
"""


def returned_indices():
    # Keep every index live. Each call contributes one comparison to
    # the same endpoint. Access the slots only after the last call.
    for count in (64, 256, 1024, 3072):
        for name, result, value, propagate in (
            ("direct", "usize", "offset & 15", ""),
            ("fallible", "Result<usize>", "offset", "?"),
        ):
            check = ""
            limit = "16"
            parameters = "offset usize"
            arguments = "offset"
            data = "byte[16]"
            if propagate:
                limit = "slots.len"
                parameters = "slots byte[], offset usize"
                arguments = "slots, offset"
                data = "byte[]"
                check = "\tif offset >= slots.len {\n\t\treturn_err CommonError.Bounds\n\t}\n"
            calls = "\n".join(f"\ti{i} := locate({arguments}){propagate}" for i in range(count))
            reads = "\n".join(f"\tsum ^= slots[i{i}]" for i in range(count))
            imports = "from std.errors import CommonError\n" if propagate else ""
            yield f"{count}.{name}", f"""from std.contracts import ensures
{imports}
@ensures(return < {limit}) @pure
func locate({parameters}) {result} {{
{check}	return {value}
}}

@pure
func scan(slots {data}, offset usize) Result<byte> {{
{calls}
	var sum byte
{reads}
	return sum
}}

var cursor usize

@no_heap
func main() int32 {{
	var slots byte[16]
	value := scan(slots, cursor)
	if value is Result.Err {{
		value.ignore_error()
		return 1
	}}
	return int32(value.value)
}}
"""


def compare_imports(args, work, rows, tools):
    """Link identical COFF inputs, including interleaved imports from many DLLs."""
    cases = []
    for count, libraries in ((32, 2), (4096, 4), (4096, 256), (4096, 4096)):
        name = f"{count}.{libraries}"
        source = work / f"{name}.atl"
        obj = source.with_suffix(".o")
        declarations = [
            f'@extern("library{i % libraries}.dll", "symbol{i}") func call{i}()'
            for i in range(count)
        ]
        calls = [f"\t\tcall{i}()" for i in range(count)]
        body = [*declarations, "", "func main() {", "\tunsafe {", *calls, "\t}", "}", ""]
        source.write_text(HEADER + "\n".join(body), encoding="utf-8")
        run(args.atl, "obj", "-target", "windows-amd64", "-o", obj, source)
        cases.append((name, obj))

    for sample in range(args.samples + 1):
        for name, obj in ordered(cases, sample // 2):
            expected = None
            for version, tool in ordered(tools, sample):
                image = work / f"{version}.exe"
                _, elapsed = run(tool, "link", obj, image)
                data = image.read_bytes()
                if expected is not None and data != expected:
                    raise ValueError(f"Linked images differ for {name}")
                expected = data
                if sample:
                    key = f"imports.{name}.{version}"
                    rows[key + ".wall_ms"].append(elapsed)
                    rows[key + ".image_bytes"].append(len(data))


def compare_programs(args, work, rows):
    tools = [("current", args.atl)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline))
    if args.only == "imports":
        return compare_imports(args, work, rows, tools)
    sources = []
    generators = {
        "sdk": members,
        "output": output,
        "payloads": payloads,
        "callbacks": callbacks,
        "initializers": initializers,
        "lifetimes": lifetimes,
        "loops": loops,
        "reservations": reservations,
        "conversions": conversions,
        "receivers": receivers,
        "guards": guards,
        "relations": relations,
        "gaps": gaps,
        "switches": switches,
        "scopes": scopes,
        "arrays": arrays,
        "index_joins": index_joins,
        "offsets": offsets,
        "returns": returned_indices,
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
                for stat in ("source files", "generic function instances", "generic proof instances",
                             "generic signature instances", "SSA values", "redundant bounds checks",
                             "program code", "program constants"):
                    value = re.search(rf"^{stat} (\d+)", log, re.MULTILINE)
                    if not value and stat in ("generic proof instances", "generic signature instances", "program constants"):
                        continue
                    rows[f"{key}.{stat}"].append(int(value.group(1)))
