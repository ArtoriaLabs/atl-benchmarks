# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure loop overhead against counted batches with the same observable results."""
import argparse
import tempfile
from collections import defaultdict
from pathlib import Path

from comparisons import Comparisons
from measure import EXE, ROOT, absolute, ordered, positive
from target import Target, target_option

CASES = ("add_loop", "add_batch", "mix_loop", "mix_batch")
GO_NAMES = {"Benchmark" + name.title().replace("_", ""): name for name in CASES}


def go_results(log):
    for line in log.splitlines():
        if not line.startswith("Benchmark"):
            continue
        label, n, *cells = line.split()
        name = GO_NAMES[label.split("-")[0]]
        metrics = dict(zip(cells[1::2], map(float, cells[::2]), strict=True))
        if metrics["allocs/op"] or metrics["B/op"]:
            raise ValueError(f"unexpected Go heap traffic: {line}")
        yield name, int(n), int(metrics["checksum"]), metrics["ns/op"]


def raw_results(log, *, counted):
    for line in log.splitlines():
        name, n, checksum, elapsed, *heap = line.split("\t")
        if len(heap) != (2 if counted else 0):
            raise ValueError(f"unexpected benchmark columns: {line}")
        if any(map(int, heap)):
            raise ValueError(f"unexpected heap traffic: {line}")
        yield name, int(n), int(checksum), int(elapsed) / int(n)


def measure(args, work, target, comparisons):
    folder = ROOT / "targeted" / "harness"
    commands = {}
    if comparisons.needed("harness", "go", n=args.n):
        go = work / ("go" + EXE)
        target.build_go(folder / "go", go)
        commands["go"] = [go, "-test.bench=.", f"-test.benchtime={args.n}x", "-test.benchmem"]
    if comparisons.needed("harness", "rust", n=args.n):
        commands["rust"], commands["rust_mem"] = target.rust_pair(folder / "rust", work, str(args.n))
    for name, tool in (("current", args.atl), ("baseline", args.baseline), ("mem", args.atl)):
        if not tool:
            continue
        binary = work / (name + EXE)
        flags = ["-mem"] if name == "mem" else []
        target.run(
            tool, "bench", "-c", *flags, "-D", f"ROUNDS={args.n}", "-cache", work / "cache",
            "-o", binary, folder / "atl" / "loop_bench.atl",
        )
        commands[name] = [binary, "-raw", "-n", str(args.n)]

    rows = defaultdict(list)
    reference = {"add": (args.n * 21) & 0xFFFFFFFF}
    for repeat in range(args.samples + 1):
        for language, cmd in ordered(list(commands.items()), repeat):
            counted = language in ("mem", "rust_mem")
            if counted and repeat:
                continue
            log, _ = target.run(*cmd, go=language == "go")
            records = go_results(log) if language == "go" else raw_results(log, counted=counted)
            seen = set()
            for case, n, checksum, ns in records:
                op = case.split("_")[0]
                if case in seen or n != args.n or reference.setdefault(op, checksum) != checksum or ns < 0:
                    raise ValueError(f"invalid {language} measurement: {log}")
                seen.add(case)
                if ns == 0 and not (language.startswith("rust") and case == "add_batch"):
                    raise ValueError(f"clock did not advance for {language} {case}")
                if repeat:
                    rows[f"{case}.{language}.ns_per_op"].append(ns)
            if seen != set(CASES):
                raise ValueError(f"missing cases for {language}: {log}")
    comparisons.finish(rows, reference)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", required=True, type=absolute)
    parser.add_argument("--baseline", type=absolute)
    parser.add_argument("--n", type=positive, default=16777216)
    parser.add_argument("--samples", type=positive, default=13)
    parser.add_argument("--out", type=Path, required=True)
    target_option(parser)
    args = parser.parse_args()
    target = Target(args.darling, go_test=True)
    comparisons = Comparisons(args, __file__, target)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as scratch:
        rows = measure(args, Path(scratch), target, comparisons)
    comparisons.save(rows)


if __name__ == "__main__":
    main()
