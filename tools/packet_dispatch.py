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
ENTRY = r'''import std.attributes
import std.encoding.protobuf as pb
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


def typed_calls(count):
    # Exercise both typed wrappers at each site. Bound individual stack frames.
    batches = range(0, count, 50)
    yield "func dispatch(data string) Result<int64> {\n    var total int64\n"
    for start in batches:
        yield f"    total = total.wrap_add(batch{start}(data)?)\n"
    yield "    return total\n}\n"
    for start in batches:
        yield f"\nfunc batch{start}(data string) Result<int64> {{\n    var total int64\n"
        for i in range(start, min(count, start + 50)):
            yield f"""    {{
        value := pb.decode<protocol.Message{i}>(data)?
        defer value.destroy()
        wire := pb.encode(value)?
        defer wire.destroy()
        assert(wire == data)?
        total = total.wrap_add(wire.len)
    }}
"""
        yield "    return total\n}\n"


def sizes(log):
    for name in ("program code", "program constants", "static descriptors"):
        match = re.search(rf"^{name} (\d+) bytes$", log, re.MULTILINE)
        if not match:
            raise ValueError(f"missing {name} from ATL -timings")
        yield name.replace(" ", "_"), int(match[1])


def dispatch(args, work, rows):
    variants = {"one": 1, "shared": args.records, "varied": args.records, "typed": args.records}
    for label, count in variants.items():
        folder = work / label
        folder.mkdir()
        (folder / "atl.mod").write_text("module dispatch\n")
        schema = "".join(declarations(count, label == "varied"))
        (folder / "protocol.atl").write_text(schema)
        calls = "".join(typed_calls(count)) if label == "typed" else CATALOG
        (folder / "main.atl").write_text(HEADER + ENTRY + calls)

    for i in range(args.samples + 1):
        for label in ordered(variants, i):
            folder = work / label
            binary = folder / ("dispatch" + EXE)
            log, elapsed = run(
                args.atl, "build", "-release", "-timings", "-cache", folder / f"cache-{i}",
                "-o", binary, "main.atl", cwd=folder,
            )
            if int(run(binary)[0]) != 14 * variants[label]:
                raise ValueError(f"incomplete dispatch for {label}")
            if b"Unrequested label" in binary.read_bytes():
                raise ValueError(f"unrequested editor metadata in {label}")
            if i:
                key = f"dispatch.{label}."
                rows[key + "build_ms"].append(elapsed)
                rows[key + "exe_bytes"].append(binary.stat().st_size)
                for name, size in sizes(log):
                    rows[key + name + "_bytes"].append(size)
                for phase, us in phase_times(log).items():
                    rows[key + phase + "_ms"].append(us / 1000)
