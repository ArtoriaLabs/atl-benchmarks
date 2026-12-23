# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure preprocessing overhead on programs with identical release objects."""
from allocations import compiler_meter
from measure import ordered, phase_times
from target import Target


MIX = "unchecked(x * 1664525 + 1013904223)"


def wide_definitions(source):
    """Bind a distinct 32-parameter definition per call, including the last name."""
    params = ", ".join(f"p{i}" for i in range(32))
    arguments = ["0"] * 32
    arguments[0], arguments[15], arguments[31] = "1013904223", "1664525", "x"
    args = ", ".join(arguments)
    chunks = source.split(MIX)
    definitions = []
    body = [chunks[0]]
    for i, part in enumerate(chunks[1:]):
        definitions.append(f"#define MIX{i}({params}) unchecked(p31 * p15 + p0)\n")
        body.extend((f"MIX{i}({args})", part))
    return "".join(definitions + body)


def variants(work, main):
    plain = work / "atl"
    (plain / "main.atl").write_text(main)
    cases = {"plain": plain}
    for name, definition, replacement in (
        ("local", "#define MULTIPLIER 1664525", MIX.replace("1664525", "MULTIPLIER")),
        ("global", "#global_define MULTIPLIER 1664525", MIX.replace("1664525", "MULTIPLIER")),
        ("call", "#define MIX(x) " + MIX, "MIX(x)"),
        ("wide", "", ""),
    ):
        folder = work / name
        folder.mkdir()
        cases[name] = folder
        (folder / "atl.mod").write_text("module sample\n")
        header = definition + "\n"
        shared = name == "global"
        (folder / "main.atl").write_text(header + main if shared else main)
        for path in plain.glob("unit*.atl"):
            source = path.read_text()
            if MIX not in source:
                raise ValueError("compiler fixture no longer contains the mix step")
            if name == "wide":
                body = wide_definitions(source)
            else:
                body = ("" if shared else header) + source.replace(MIX, replacement)
            (folder / path.name).write_text(body)
    return cases


def compare_macros(args, work, rows, main):
    target = Target(args.darling)
    cases = list(variants(work, main).items())
    tools = [("current", args.atl, args.src)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline, args.fixture))
    obj = work / "code.o"
    reference = {}
    for i in range(args.samples + 1):
        for name, source in ordered(cases, i // 2):
            for label, tool, _ in ordered(tools, i):
                log, wall = target.run(tool, "obj", "-timings", source, obj)
                parse = phase_times(log).get("load + parse")
                if parse is None:
                    raise ValueError(f"missing parse time from {log}")
                if not i:
                    if name == "plain":
                        reference[label] = obj.read_bytes()
                    elif obj.read_bytes() != reference[label]:
                        raise ValueError(f"{name} produced different release code with {label}")
                else:
                    key = f"{name}.{label}" if args.baseline else name
                    rows[key + ".parse_ms"].append(parse / 1000)
                    rows[key + ".wall_ms"].append(wall)

    if not args.skip_meter:
        for label, tool, src in tools:
            meter = compiler_meter(tool, src, work / "meter" / label, target)
            for name, source in cases:
                count, _ = target.run(meter, "obj", source, obj, src / "stdlib")
                calls, size = map(int, count.split())
                key = f"{name}.{label}" if args.baseline else name
                rows[key + ".requests"].append(calls)
                rows[key + ".requested_bytes"].append(size)
