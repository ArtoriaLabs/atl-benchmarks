# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure matching workloads in ATL, Go and Rust. Fail on disagreeing checksums."""
import argparse
import tempfile
from collections import defaultdict
from pathlib import Path

from comparisons import Comparisons
from measure import EXE, ROOT, absolute, ordered, positive
from target import Target, target_option

VARIANTS = {
    "errors": [],
    "maps": ["grouped", "flat"],
    "small-maps": ["fixed", "small"],
    "lists": [],
    "order": [],
    "frozen": [],
}


def allocation_free(label, variant):
    # Stable guarantees of these workloads. No machine-specific time limits.
    group, operation = label.rsplit(".", 1)
    if group == "nodes":
        return operation != "build"
    if group in {"math", "domain", "index", "cleanup"}:
        return True
    if operation in {"hit", "miss", "update", "iterate", "sparse", "reuse", "fixed",
                     "static", "mutable", "switch", "contains"}:
        return True
    if operation == "build" and variant == "fixed":
        return True
    inline = operation == "small" or (operation == "build" and variant == "small")
    return inline and int(group.removeprefix("n")) <= 8


def build(args, work, target, comparisons):
    folder = ROOT / "targeted" / args.topic
    entry, = (folder / "atl").glob("*_bench.atl")
    programs = {}
    if comparisons.needed(args.topic, "go"):
        go = work / ("go" + EXE)
        target.build_go(folder / "go", go)
        programs["go"] = ([go], [go, "alloc"])
    if comparisons.needed(args.topic, "rust"):
        programs["rust"] = target.rust_pair(folder / "rust", work)
    tools = {"current": args.atl}
    if args.baseline:
        tools["baseline"] = args.baseline
    for name, tool in tools.items():
        for variant in ["", *VARIANTS[args.topic]]:
            label = name
            if variant:
                label = variant if name == "current" else f"{variant}_baseline"
            programs[label] = build_atl(tool, variant, entry, work / label, work / "cache", target, args.opt)
    return programs


def build_atl(tool, variant, entry, path, cache, target, opt=None):
    flags = ["-D", variant.upper()] if variant else []
    if opt:
        flags.append("-" + opt)
    commands = []
    for suffix, mode in (("", []), ("-mem", ["-mem"])):
        binary = path.with_name(path.name + suffix + EXE)
        target.run(tool, "bench", "-c", "-cache", cache, *flags, *mode, "-o", binary, entry)
        commands.append([binary, "-raw"])
    return commands


def measure(programs, samples, target):
    expected = {}
    rows = defaultdict(list)
    for repeat in range(samples + 1):
        for name in ordered(list(programs), repeat):
            for counting, command in enumerate(programs[name]):
                # Use a separate instrumented pass. Only Go also needs
                # repeated heap samples to account for GC activity.
                if counting and name != "go" and repeat != 1:
                    continue
                log, _ = target.run(*command, go=name == "go")
                checksums = {}
                for line in log.splitlines():
                    label, *data = line.split()
                    operations, checksum, *values = map(int, data)
                    if operations <= 0 or label in checksums:
                        raise ValueError(f"invalid record {line}")
                    checksums[label] = (operations, checksum)
                    if not repeat:
                        continue
                    case = f"{label}.{name}."
                    if counting:
                        # .NET exposes allocated bytes, without the request count.
                        size = values[-1]
                        calls = None if name == "csharp" else values[-2]
                        if (calls or size) and name not in {"go", "rust"} and not name.endswith("baseline") and allocation_free(label, name):
                            raise ValueError(f"{label}.{name} should not allocate, got {calls} requests, {size} B")
                        if calls is not None:
                            rows[case + "allocs"].append(calls)
                        rows[case + "bytes_per_op"].append(size / operations)
                    else:
                        if values[0] <= 0:
                            raise ValueError(f"clock did not advance on {label}")
                        rows[case + "ns_per_op"].append(values[0] / operations)
                if not checksums:
                    raise ValueError("no benchmark results")
                if not expected:
                    expected = checksums
                elif checksums != expected:
                    diff = checksums.items() ^ expected.items()
                    raise ValueError(f"{name} checksum or operation count mismatch: {diff}")
    return rows, {key: list(value) for key, value in expected.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", choices=VARIANTS)
    parser.add_argument("--atl", required=True, type=absolute)
    parser.add_argument("--baseline", type=absolute)
    parser.add_argument("--opt", choices=("O0", "O1", "O2", "O3", "Os"),
                        help="optimization level for both ATL builds")
    parser.add_argument("--samples", type=positive, default=7)
    parser.add_argument("--out", type=Path, required=True)
    target_option(parser)
    args = parser.parse_args()
    target = Target(args.darling)
    comparisons = Comparisons(args, __file__, target)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as scratch:
        programs = build(args, Path(scratch), target, comparisons)
        rows, checksums = measure(programs, args.samples, target)
    comparisons.finish(rows, checksums)
    comparisons.save(rows)


if __name__ == "__main__":
    main()
