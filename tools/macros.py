# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure preprocessing overhead on programs with identical release objects."""
from allocations import compiler_meter
from measure import ordered, phase_times
from target import Target


def variants(work, main):
    plain = work / "atl"
    (plain / "main.atl").write_text(main)
    cases = {"plain": plain}
    operation = "x.wrap_mul(1664525).wrap_add(1013904223)"
    for name, definition, replacement in (
        ("local", "#define MULTIPLIER 1664525", operation.replace("1664525", "MULTIPLIER")),
        ("global", "#global_define MULTIPLIER 1664525", operation.replace("1664525", "MULTIPLIER")),
        ("call", "#define MIX(x) " + operation, "MIX(x)"),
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
            if operation not in source:
                raise ValueError("compiler fixture no longer contains the mix step")
            body = source.replace(operation, replacement)
            (folder / path.name).write_text(body if shared else header + body)
    return cases


def compare_macros(args, work, rows, main):
    target = Target(args.darling)
    cases = variants(work, main)
    obj = work / "code.o"
    reference = None
    for i in range(args.samples + 1):
        for name, source in ordered(list(cases.items()), i):
            log, wall = target.run(args.atl, "obj", "-timings", source, obj)
            parse = phase_times(log).get("load + parse")
            if parse is None:
                raise ValueError(f"missing parse time from {log}")
            if not i:
                if reference is None:
                    reference = obj.read_bytes()
                elif obj.read_bytes() != reference:
                    raise ValueError(f"{name} produced different release code")
            else:
                rows[name + ".parse_ms"].append(parse / 1000)
                rows[name + ".wall_ms"].append(wall)

    if not args.skip_meter:
        meter = compiler_meter(args.atl, args.src, work / "meter", target)
        for name, source in cases.items():
            count, _ = target.run(meter, "obj", source, obj, args.src / "stdlib")
            calls, size = map(int, count.split())
            rows[name + ".requests"].append(calls)
            rows[name + ".requested_bytes"].append(size)
