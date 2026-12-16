# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Separate the cost of reachable schema data from explicit typed call sites."""
import re

from measure import EXE, ordered, phase_times, run

HEADER = """// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

"""
DECLARATIONS = """import std.attributes
import std.encoding.protobuf as pb

@attributes.attribute(usage: attributes.AttributeUsage.structure)
struct packet {
    @attributes.unique var id uint32
}

@attributes.attribute(usage: attributes.AttributeUsage.structure)
struct editor {
    var label string
}

"""
ENTRY = r'''import std.encoding.protobuf as pb
import dispatch.protocol

const sample = "\x08\x07\x12\x05title\x1a\x03\x01\x02\x03"

func main() int32 {
    result := dispatch(sample)
    if result is Result.Err {
        println(result.error)
        result.ignore_error()
        return 1
    }
    println(result.value)
    return 0
}

'''
CATALOG = """const messages = attributes.records<protocol.packet, pb.protobuf_field>(protocol)

func dispatch(data string) Result<int64> {
    var total int64
    for i, entry in messages {
        assert(int64(entry.attribute.id) == i.wrap_add(1000))?
        value := pb.decode_dynamic(entry.record, data)?
        defer value.destroy()
        wire := pb.encode_dynamic(value)?
        defer wire.destroy()
        assert(wire == data)?
        total = total.wrap_add(wire.len)
    }
    return total
}
"""


def declarations(count, varied):
    yield HEADER + DECLARATIONS
    for i in range(count):
        # An absent fourth field keeps wire bytes identical across iterations.
        # Vary only its number, so sharing must respect the schema's contents.
        number = i + 4 if varied else 4
        if number >= 19000:
            number += 1000
        yield f"""@packet(id: {1000 + i})
@editor(label: "Unrequested label for message {i}")
@pb.protobuf_message
struct Message{i} {{
    @pb.protobuf_field(number: 1)
    var number uint64
    @pb.protobuf_field(number: 2)
    @owned var title string
    @pb.protobuf_field(number: 3)
    var values List<uint32>
    @pb.protobuf_field(number: {number})
    var optional_counter uint64
}}

"""


def typed_calls(count, operation="typed"):
    # Bound stack use without making one helper per type.
    batches = range(0, count, 50)
    if operation == "counted":
        yield """var calls int64

@inline
func observed<T>(@borrow value T) Result<@owned string> {
    calls = calls.wrap_add(1)
    return pb.encode(value)
}

"""
    yield "func dispatch(data string) Result<int64> {\n    var total int64\n"
    for start in batches:
        yield f"    total = total.wrap_add(batch{start}(data)?)\n"
    if operation == "counted":
        yield f"    assert(calls == {count})?\n"
    yield "    return total\n}\n"
    for start in batches:
        yield f"\nfunc batch{start}(data string) Result<int64> {{\n    var total int64\n"
        for i in range(start, min(count, start + 50)):
            target = f"protocol.Message{i}"
            initial = f"pb.decode<{target}>(data)" if operation in ("typed", "decode") else f"{target}.new()"
            yield f"""    {{
        value := {initial}?
        defer value.destroy()
"""
            if operation == "decode_into":
                yield "        pb.decode_into(value, data)?\n"
            if operation in ("decode", "decode_into"):
                yield """        assert(value.number == 7 && value.title == "title" && value.values.len == 3)?
        total = total.wrap_add(int64.wrap(value.number))
"""
            else:
                expected = "data"
                if operation != "typed":
                    yield "        value.number = 7\n"
                    expected = r'"\x08\x07"'
                encode = "observed" if operation == "counted" else "pb.encode"
                yield f"""        wire := {encode}(value)?
        defer wire.destroy()
        assert(wire == {expected})?
        total = total.wrap_add(wire.len)
"""
            yield "    }\n"
        yield "    return total\n}\n"


def sizes(log):
    for name in ("program code", "program constants", "static descriptors"):
        match = re.search(rf"^{name} (\d+) bytes$", log, re.MULTILINE)
        if not match:
            raise ValueError(f"missing {name} from ATL -timings")
        yield name.replace(" ", "_"), int(match[1])


def write_entry(folder, count, operation):
    if operation == "catalog":
        source = "import std.attributes\n" + ENTRY + CATALOG
    else:
        source = ENTRY + "".join(typed_calls(count, operation))
    (folder / "main.atl").write_text(HEADER + source)


def dispatch(args, work, rows):
    variants = {"one": 1, "shared": args.records, "varied": args.records, "typed": args.records}
    for label, count in variants.items():
        folder = work / label
        folder.mkdir()
        (folder / "atl.mod").write_text("module dispatch\n")
        schema = "".join(declarations(count, label == "varied"))
        (folder / "protocol.atl").write_text(schema)
        write_entry(folder, count, "typed" if label == "typed" else "catalog")

    measure(args, work, rows, "dispatch", {label: 14 * count for label, count in variants.items()})


def group_schemas(records, groups):
    """One marked record per key. The rest must not participate in its scope."""
    yield HEADER + """import std.attributes as meta

func main() int32 {
    println(1)
    return 0
}

"""
    for i in range(groups):
        yield f"""@meta.attribute(usage: meta.AttributeUsage.structure)
struct owner{i} {{}}

@meta.attribute(usage: meta.AttributeUsage.field | meta.AttributeUsage.variant, owner: owner{i})
struct slot{i} {{
    @meta.unique var tag uint32
}}

@meta.group_of(slot{i})
struct group{i} {{}}

oneof Choice{i} {{
    @slot{i}(tag: 1) X(uint64)
    @slot{i}(tag: 2) Y(uint64)
}}

@owner{i}
struct Group{i} {{
    @group{i} var choice Choice{i}?
    @slot{i}(tag: 3) var z uint64
}}

"""
    for i in range(records):
        yield f"struct Unrelated{i} {{ var x uint64 }}\n"


def scaling(args, work, rows):
    """Check individual typed operations and independently scale grouped keys."""
    expected = {}
    schema = "".join(declarations(args.records, False))
    for label, unit in (("encode", 2), ("decode", 7), ("decode_into", 7), ("counted", 2), ("catalog", 14)):
        folder = work / label
        folder.mkdir()
        (folder / "atl.mod").write_text("module dispatch\n")
        (folder / "protocol.atl").write_text(schema)
        write_entry(folder, args.records, label)
        expected[label] = unit * args.records

    for count in sorted({max(1, args.records // 10), args.records}):
        for groups in (1, 16, 64):
            label = f"scopes{count}_keys{groups}"
            folder = work / label
            folder.mkdir()
            (folder / "main.atl").write_text("".join(group_schemas(count, groups)))
            expected[label] = 1
    measure(args, work, rows, "scaling", expected)


def measure(args, work, rows, topic, expected):
    for i in range(args.samples + 1):
        for label in ordered(expected, i):
            folder = work / label
            # Each sample writes a fresh image. Windows can keep the previous
            # executable mapped briefly after the process exits.
            binary = folder / (f"dispatch-{i}" + EXE)
            log, elapsed = run(
                args.atl, "build", "-release", "-timings", "-cache", folder / f"cache-{i}",
                "-o", binary, "main.atl", cwd=folder,
            )
            if int(run(binary)[0]) != expected[label]:
                raise ValueError(f"incomplete dispatch for {label}")
            if b"Unrequested label" in binary.read_bytes():
                raise ValueError(f"unrequested editor metadata in {label}")
            if topic == "scaling":
                for kind in ("function", "record"):
                    match = re.search(rf"^generic {kind} instances (\d+)$", log, re.MULTILINE)
                    if not match:
                        raise ValueError(f"missing generic {kind} count from ATL -timings")
                    if i:
                        rows[f"{topic}.{label}.{kind}_instances"].append(int(match[1]))
            if i:
                key = f"{topic}.{label}."
                rows[key + "build_ms"].append(elapsed)
                rows[key + "exe_bytes"].append(binary.stat().st_size)
                for name, size in sizes(log):
                    rows[key + name + "_bytes"].append(size)
                for phase, us in phase_times(log).items():
                    rows[key + phase + "_ms"].append(us / 1000)
