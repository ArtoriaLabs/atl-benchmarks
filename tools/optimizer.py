# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Compare ATL optimization levels on the same source and check every output."""
import argparse
from collections import defaultdict
from tempfile import TemporaryDirectory
from pathlib import Path

from measure import EXE, ROOT, absolute, phase_times, positive, run, save

LEVELS = ("O0", "O1", "O2", "O3", "Os")
SOURCE = ROOT / "common/compiler/optimizer.atl"


def build_levels(compiler, samples, work, source):
    """Compile one complete source tree. Keep the compiler and release ABI fixed."""
    times = defaultdict(list)
    for i in range(samples + 1):
        start = i % len(LEVELS)
        for level in LEVELS[start:] + LEVELS[:start]:
            obj = work / (level + ".o")
            log, elapsed = run(compiler, "obj", "-release", "-" + level, "-timings",
                               source / "compiler", obj, source / "stdlib")
            if not i:
                continue
            times[f"{level}.wall_ms"].append(elapsed)
            times[f"{level}.bytes"].append(obj.stat().st_size)
            for phase, us in phase_times(log).items():
                times[f"{level}.{phase.strip()}_ms"].append(us / 1000)
    return times


def measure(compiler, samples, work):
    times = defaultdict(list)
    checks = {}
    for level in LEVELS:
        binary = work / (level + EXE)
        run(compiler, "bench", "-c", "-" + level, "-o", binary, SOURCE)
        times[f"{level}.bytes"].append(binary.stat().st_size)
    # Include an unmeasured warmup. Rotate the first level to balance
    # temperature changes and background work across all five variants.
    for i in range(samples + 1):
        start = i % len(LEVELS)
        for level in LEVELS[start:] + LEVELS[:start]:
            output, _ = run(work / (level + EXE), "-raw", timeout=30)
            observed = {}
            for line in output.splitlines():
                case, operations, checksum, elapsed = line.split("\t")
                observed[case] = (int(operations), int(checksum))
                if i:
                    times[f"{level}.{case}.ns"].append(int(elapsed) / int(operations))
            if not observed or (checks and checks != observed):
                raise ValueError(f"{level} results differ: {observed}, expected {checks}")
            checks = observed
    return times, checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", type=absolute, required=True)
    parser.add_argument("--samples", type=positive, default=15)
    parser.add_argument("--build-src", type=absolute, metavar="SRC",
                        help="measure compiler source-to-object cost at each level instead of kernel execution")
    parser.add_argument("--out", type=absolute, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out.parent) as directory:
        if args.build_src:
            times = build_levels(args.atl, args.samples, Path(directory), args.build_src)
            metadata = {"workload": "compiler"}
        else:
            times, checks = measure(args.atl, args.samples, Path(directory))
            metadata = {"workload": "kernels", "checksums": checks}
    save(args.out, times, args.samples, metadata)


if __name__ == "__main__":
    main()
