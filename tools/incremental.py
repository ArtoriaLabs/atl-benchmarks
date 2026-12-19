# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Time a clean build, an edit and an unchanged rebuild with new output paths."""
import re
import shutil
from tempfile import TemporaryDirectory

from measure import EXE, ordered, phase_times, run


def record(rows, key, wall, log):
    rows[key + ".wall_ms"].append(wall)
    for phase, us in phase_times(log).items():
        if phase in ("load + parse", "analyze + lower", "encode", "store modules", "write"):
            rows[f"{key}.{phase}_ms"].append(us / 1000)
    for stage, reused in re.findall(r"^reused (\w+) \w+ (\d+) of ", log, re.MULTILINE):
        rows[f"{key}.{stage}_hits"].append(int(reused))


def compare_edits(args, work, rows, main):
    tools = [("current", args.atl)]
    if args.baseline:
        tools.insert(0, ("baseline", args.baseline))
    # Both compilers read the same snapshot, even during active development.
    for folder in ("compiler", "stdlib"):
        shutil.copytree((args.fixture or args.src) / folder, work / folder)
    version = 'println(f"atl version: '
    compiler = (work / "compiler/main.atl").read_text(encoding="utf8")
    if compiler.count(version) != 1:
        raise ValueError("cannot find version output in the compiler fixture")
    for case in ("application", "compiler"):
        source = work / ("atl" if case == "application" else "compiler")
        entry = source / "main.atl"
        for i in range(args.samples + 1):
            seed = str(123456789 + i)
            if case == "application":
                text = main.replace("SEED", seed)
                arguments = []
            else:
                text = compiler.replace(version, version + "{" + seed + "} ")
                arguments = ["version"]
            entry.write_text(text, encoding="utf8")
            expected = None
            for name, tool in ordered(tools, i):
                edited = None
                with TemporaryDirectory(dir=work) as cold:
                    for step in ("edit", "unchanged", "clean"):
                        if step == "clean":
                            cache = cold
                        else:
                            cache = work / f"{case}-{name}-cache"
                        out = work / f"{case}-{name}-{i}-{step}{EXE}"
                        log, wall = run(tool, "build", "-" + args.level, "-timings", "-cache", cache,
                                        "-o", out, source, work / "stdlib")
                        binary = out.read_bytes()
                        if step == "edit":
                            edited = binary
                            value, _ = run(out, *arguments)
                            if case == "compiler" and seed not in value:
                                raise ValueError("stale compiler version")
                            if expected is not None and value != expected:
                                raise ValueError(f"output mismatch for seed {seed}")
                            expected = value
                        elif binary != edited:
                            raise ValueError(f"{case} {step} differs from edited image")
                        if i:
                            record(rows, f"{case}.{args.level}.{name}.{step}", wall, log)
