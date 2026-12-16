# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Common command runner. Every measured program is a fresh process."""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import time
from functools import cache
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
EXE = ".exe" if os.name == "nt" else ""
ENV = dict(os.environ, GOENV="off", GOWORK="off", GOTOOLCHAIN="local", GOFLAGS="-buildvcs=false")


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return n


def absolute(path):
    return Path(path).resolve()


def run(*command, cwd=None, env=ENV, timeout=None):
    start = time.perf_counter_ns()
    child = subprocess.run(
        command, check=False, cwd=cwd, env=env, timeout=timeout,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    ms = (time.perf_counter_ns() - start) / 1e6
    if child.returncode:
        raise SystemExit(f"{' '.join(map(str, command))}\n{child.stdout}")
    return child.stdout.strip(), ms


def check_program(binary, work, name):
    # Windows may still have the last image mapped when the next build
    # starts. Keep the timed output path stable and verify a private copy.
    if os.name == "nt":
        binary = shutil.copyfile(binary, work / (name + EXE))
    return int(run(binary, cwd=binary.parent)[0])


def phase_times(log, through=None):
    """Microseconds in report order, optionally ending at a shared phase."""
    phases = {}
    for name, elapsed in re.findall(r"^(.+?)[ \t]+(\d+) us$", log, re.MULTILINE):
        phases[name] = int(elapsed)
        if name == through:
            return phases
    if through is not None:
        raise ValueError(f"missing {through} timing: {log}")
    return phases


def ordered(items, repetition):
    return items if repetition % 2 == 0 else reversed(items)


@cache
def version(tool):
    return run(tool, "version" if tool == "go" else "--version")[0]


def save(path, rows, samples, metadata=None, comparisons=None):
    result = {
        "host": platform.platform(),
        "samples": samples,
        "medians": {key: round(median(series), 4) for key, series in rows.items()},
        "raw": rows,
    }
    languages = {key.split(".")[-2] for key in rows}
    if languages.intersection({"go", "go2"}):
        result["go"] = version("go")
    if "rust" in languages:
        result["rust"] = version("rustc")
    if comparisons:
        result["comparisons"] = comparisons
    if metadata:
        result.update(metadata)
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    for key, value in result["medians"].items():
        print(key, value)
