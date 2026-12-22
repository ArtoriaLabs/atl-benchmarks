# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Build the compiler as a library and measure heap requests with -mem."""
import os
import shutil
from pathlib import Path

from measure import EXE, ROOT


def compiler_meter(atl, source, work, target):
    work.mkdir(parents=True)
    dependencies = [Path(os.path.relpath(source / name, work)).as_posix() for name in ("compiler", "stdlib")]
    manifest = "module meter\n" + "".join(f'require "{path}"\n' for path in dependencies)
    (work / "atl.mod").write_text(manifest, encoding="utf8")
    shutil.copyfile(ROOT / "targeted/compiler/atl/meter.atl", work / "main.atl")
    program = work / ("compiler-meter" + EXE)
    target.run(atl, "build", "-mem", "-cache", work / "cache", "-o", program, work)
    return program


def compiler_totals(atl, source, fixture, work, target, mode="release"):
    program = compiler_meter(atl, source, work, target)
    count, _ = target.run(program, "obj", "-" + mode, fixture / "compiler", work / "output.o", fixture / "stdlib")
    calls, size = map(int, count.split())
    return calls, size
