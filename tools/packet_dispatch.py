# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Separate the cost of reachable schema data from explicit typed call sites."""
import re

from measure import EXE, ordered, phase_times, run
from packet_checks import CHECK_WIRE, SPARSE, instances, require_shared, wire_pairs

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


REPEATED = """func set_number(@borrow_mut view attributes.MutableRecordView<pb.protobuf_field>, number uint64) Result {
    for field in view.fields() {
        if field.attribute.number == 1 {
            field.set_uint64(number)?
        }
    }
}

func number(view attributes.RecordView<pb.protobuf_field>) Result<uint64> {
    for field in view.fields() {
        if field.attribute.number == 1 {
            return field.value().as_uint64()
        }
    }
    return 0
}

func write_twice<T>(@borrow_mut value T) Result {
    first := attributes.view_mut<pb.protobuf_field>(value)
    set_number(first, 3)?
    second := attributes.view_mut<pb.protobuf_field>(value)
    set_number(second, 7)?
}

func read_twice<T>(@borrow value T) Result<uint64> {
    a := number(attributes.view<pb.protobuf_field>(value))?
    b := number(attributes.view<pb.protobuf_field>(value))?
    return a.wrap_add(b)
}

"""


def field_numbers(count):
    for i in range(4, count + 4):
        yield i if i < 19000 else i + 1000


def declarations(numbers):
    yield HEADER + DECLARATIONS
    for i, number in enumerate(numbers):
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
    if operation == "repeated":
        yield REPEATED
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
            if operation == "repeated":
                yield """        write_twice(value)?
        pair := read_twice(value)?
        assert(pair == 14 && value.number == 7)?
        total = total.wrap_add(int64.wrap(pair))
"""
            elif operation in ("decode", "decode_into"):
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
    imports = "import std.attributes\n" if operation in ("catalog", "repeated") else ""
    body = CATALOG if operation == "catalog" else "".join(typed_calls(count, operation))
    source = imports + ENTRY + body
    (folder / "main.atl").write_text(HEADER + source)


def prepare(folder, schema):
    folder.mkdir()
    (folder / "atl.mod").write_text("module dispatch\n")
    (folder / "protocol.atl").write_text(schema)


def dispatch(args, work, rows):
    # The timed input omits the fourth field to keep the wire bytes equal.
    # Separately exercise every varied tag, including widely spaced values.
    numbers = sorted(set(field_numbers(args.records)).union(SPARSE))
    folder = work / "wire"
    prepare(folder, "".join(declarations(numbers)))
    (folder / "main.atl").write_text(HEADER + CHECK_WIRE)
    (folder / "wire.bin").write_bytes(b"".join(wire_pairs(numbers)))
    build_and_run(args, folder, 0, len(numbers))

    variants = {"one": 1, "shared": args.records, "varied": args.records, "typed": args.records}
    for label, count in variants.items():
        folder = work / label
        numbers = field_numbers(count) if label == "varied" else [4] * count
        prepare(folder, "".join(declarations(numbers)))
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
    operations = {"encode": 2, "decode": 7, "decode_into": 7, "counted": 2, "repeated": 14, "catalog": 14}
    controls = {}
    for count in (10, 100):
        schema = "".join(declarations([4] * count))
        for label, unit in operations.items():
            folder = work / f"control-{label}-{count}"
            prepare(folder, schema)
            write_entry(folder, count, label)
            log, _, _ = build_and_run(args, folder, 0, unit * count)
            if count == 10:
                controls[label] = instances(log)
            else:
                require_shared(label, count, instances(log), controls[label])

    expected = {}
    schema = "".join(declarations([4] * args.records))
    for label, unit in operations.items():
        folder = work / label
        prepare(folder, schema)
        write_entry(folder, args.records, label)
        expected[label] = unit * args.records

    for count in sorted({max(1, args.records // 10), args.records}):
        for groups in (1, 16, 64):
            label = f"scopes{count}_keys{groups}"
            folder = work / label
            folder.mkdir()
            (folder / "main.atl").write_text("".join(group_schemas(count, groups)))
            expected[label] = 1
    measure(args, work, rows, "scaling", expected, controls)


def build_and_run(args, folder, iteration, expected):
    # Windows can keep the previous image mapped briefly after process exit.
    binary = folder / (f"dispatch-{iteration}" + EXE)
    log, elapsed = run(
        args.atl, "build", "-release", "-timings", "-cache", folder / f"cache-{iteration}",
        "-o", binary, "main.atl", cwd=folder,
    )
    if int(run(binary, cwd=folder)[0]) != expected:
        raise ValueError(f"incomplete dispatch for {folder.name}")
    if b"Unrequested label" in binary.read_bytes():
        raise ValueError(f"unrequested editor metadata in {folder.name}")
    return log, elapsed, binary


def measure(args, work, rows, topic, expected, controls=None):
    for i in range(args.samples + 1):
        for label in ordered(expected, i):
            log, elapsed, binary = build_and_run(args, work / label, i, expected[label])
            if controls:
                counts = instances(log)
                if label in controls:
                    require_shared(label, args.records, counts, controls[label])
                if i:
                    for kind, value in counts.items():
                        rows[f"{topic}.{label}.{kind}_instances"].append(value)
            if i:
                key = f"{topic}.{label}."
                rows[key + "build_ms"].append(elapsed)
                rows[key + "exe_bytes"].append(binary.stat().st_size)
                for name, size in sizes(log):
                    rows[key + name + "_bytes"].append(size)
                for phase, us in phase_times(log).items():
                    rows[key + phase + "_ms"].append(us / 1000)
