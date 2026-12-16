# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Deterministic checks that run outside the packet timing samples."""
import re


# Exercise both sides of every tag width transition and the largest legal tag.
SPARSE = (15, 16, 2047, 2048, 262143, 262144, 33554431, 33554432, 536870911)

CHECK_WIRE = r'''import std.attributes
import std.encoding.protobuf as pb
from std.fs.path import Path
import dispatch.protocol

const messages = attributes.records<protocol.packet, pb.protobuf_field>(protocol)

func main() int32 {
    switch check_all() {
        case .Success(count):
            println(count)
            return 0
        case .Err(error):
            eprintln(error)
            error.destroy()
            return 1
    }
}

func check_all() Result<int64, Error> {
    data := Path("wire.bin").read_text()?
    defer data.destroy()
    var pos int64
    for i, entry in messages {
        assert(int64(entry.attribute.id) == i.wrap_add(1000))?
        for pass in 0..2 {
            size := int64(data[pos]?)
            start := pos.wrap_add(1)
            pos = start.wrap_add(size)
            bytes := data.slice(start, pos)?
            record := pb.decode_dynamic(entry.record, bytes)?
            defer record.destroy()
            view := attributes.project<pb.protobuf_field>(record.view())?
            var found bool
            for field in view.fields() {
                if field.attribute.number > 3 {
                    counter := field.value().as_uint64()?
                    assert(!found && counter == (pass == 0 ? uint64(field.attribute.number) : uint64(0)))?
                    found = true
                }
            }
            assert(found)?
            encoded := pb.encode_dynamic(record)?
            defer encoded.destroy()
            assert(encoded == (pass == 0 ? bytes : ""))?
        }
    }
    assert(pos == data.len)?
    return messages.len
}
'''


def varint(value):
    data = bytearray()
    while value >= 128:
        data.append((value & 127) | 128)
        value >>= 7
    data.append(value)
    return data


def wire_pairs(numbers):
    """Encode the field number as its own value, then try the previous tag."""
    previous = numbers[-1]
    for number in numbers:
        for tag in (number, previous):
            wire = varint(tag << 3) + varint(tag)
            yield bytes([len(wire)]) + wire
        previous = number


def instances(log):
    counts = {}
    for kind in ("function", "record"):
        match = re.search(rf"^generic {kind} instances (\d+)$", log, re.MULTILINE)
        if not match:
            raise ValueError(f"missing generic {kind} count from ATL -timings")
        counts[kind] = int(match[1])
    return counts


def require_shared(label, count, measured, control):
    for kind, actual in measured.items():
        if actual > control[kind]:
            raise ValueError(
                f"{label} grew from {control[kind]} generic {kind} instances for 10 records "
                f"to {actual} for {count} records"
            )
