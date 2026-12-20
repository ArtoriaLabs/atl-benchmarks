# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Run the ATL-only runtime workloads or the many-file compiler cache benchmark."""
import argparse
import tempfile
from collections import defaultdict
from pathlib import Path

from batches import raw_results
from measure import EXE, ROOT, absolute, run, save

COMMON = ROOT / "common"
SAMPLES = 5
RUNTIME_CASES = {
    "heap": ("runtime/allocation", [], []),
    "arena": ("runtime/allocation", ["-D", "ARENA"], []),
    "compute": ("runtime/compute", [], ["-n", "4"]),
    "cleanup": ("runtime/cleanup", [], []),
    "bulk": ("collections/bulk", [], []),
    "hash": ("hash/hashing", [], ["-time", "50ms"]),
    "hex": ("hash/hashing", ["-D", "HEX"], ["-time", "50ms"]),
    "stream": ("hash/stream", [], []),
}


def runtime(tool, work, rows, only):
    checks = {}
    for label, (source, defines, options) in RUNTIME_CASES.items():
        if only != "runtime" and only != label:
            continue
        print("Running", label, flush=True)
        entry = COMMON / (source + "_bench.atl")
        # The stream benchmark rotates offsets across five internal batches.
        for measured in (False, True):
            if label == "stream" and measured:
                continue
            program = work / (label + ("-mem" if measured else "") + EXE)
            flags = ["-mem"] if measured else []
            run(tool, "bench", "-c", "-cache", work / "cache", *defines, *flags, "-o", program, entry)
            args = ["-n", "2"] if measured else ["-count", str(SAMPLES), *options]
            if label == "stream":
                args = []
            log, _ = run(program, "-raw", *args)
            if not log:
                raise ValueError(f"empty results for {label}")
            for name, n, checksum, ns, requests, size in raw_results(log):
                if n <= 0 or ns <= 0:
                    raise ValueError(f"invalid measurement for {name}")
                if label in ("hash", "hex"):
                    # The calibrated iteration count varies by input size.
                    checksum, remainder = divmod(checksum, n)
                    if remainder:
                        raise ValueError(f"inconsistent digest for {name}")
                key = label, name, measured
                if checks.setdefault(key, checksum) != checksum:
                    raise ValueError(f"unstable checksum for {name}")
                if label == "stream":
                    name = name.rsplit(".", 1)[0]
                prefix = f"{label}.{name}.current."
                if measured:
                    rows[prefix + "requests"].append(requests)
                    rows[prefix + "bytes"].append(size)
                else:
                    rows[prefix + "ns"].append(ns)


def source_cache(tool, work, rows):
    source = work / "project"
    generator = work / ("generate" + EXE)
    run(tool, "build", "-cache", work / "generator-cache", "-o", generator, COMMON / "compiler/cache.atl")
    print(run(generator, source)[0], flush=True)
    if sum(1 for _ in source.rglob("*.atl")) != 8321:
        raise ValueError("unexpected source count")
    binary = work / ("sample" + EXE)
    for sample in range(SAMPLES + 1):
        cache = work / f"cache-{sample}"
        for step in ("build", "cached", "repeat"):
            _, elapsed = run(tool, "build", "-release", "-cache", cache, "-o", binary, source)
            run(binary)
            if sample:
                rows[f"cache.current.{step}_ms"].append(elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", required=True, type=absolute)
    parser.add_argument("--only", required=True, choices=["runtime", "cache", *RUNTIME_CASES])
    parser.add_argument("--out", required=True, type=absolute)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    rows = defaultdict(list)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as scratch:
        if args.only == "cache":
            source_cache(args.atl, Path(scratch), rows)
        else:
            runtime(args.atl, Path(scratch), rows, args.only)
    for name, values in rows.items():
        if name.endswith((".ns", "_ms")) and len(values) != SAMPLES:
            raise ValueError(f"expected {SAMPLES} samples for {name}, got {len(values)}")
    save(args.out, rows, SAMPLES)


if __name__ == "__main__":
    main()
