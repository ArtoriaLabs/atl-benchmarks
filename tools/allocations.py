# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Build the compiler as a library and measure heap requests with -mem."""
import os
import shutil
from pathlib import Path

from measure import EXE, ROOT


def compiler_meter(atl, source, work, target):
    work.mkdir(parents=True)
    dependency = Path(os.path.relpath(source / "compiler", work)).as_posix()
    (work / "atl.mod").write_text(f'module meter\nrequire "{dependency}"\n', encoding="utf8")
    shutil.copyfile(ROOT / "targeted/compiler/atl/meter.atl", work / "main.atl")
    program = work / ("compiler-meter" + EXE)
    target.run(atl, "build", "-mem", "-cache", work / "cache", "-o", program, work)
    return program


def compiler_totals(atl, source, fixture, work, target, mode="release"):
    program = compiler_meter(atl, source, work, target)
    count, _ = target.run(program, "obj", "-" + mode, fixture / "compiler", work / "output.o", fixture / "stdlib")
    calls, size = map(int, count.split())
    return calls, size
