"""Measure matching workloads in ATL and Go. Fail on disagreeing checksums."""
import argparse
import tempfile
from collections import defaultdict
from pathlib import Path

from allocations import measured_runtime, split
from measure import EXE, ROOT, absolute, ordered, positive, run, save


def build(args, work):
    folder = ROOT / "targeted" / args.topic
    go = work / ("go" + EXE)
    run("go", "build", "-o", go, ".", cwd=folder / "go")
    tools = [(args.atl, args.src, ["current", *args.variant])]
    if args.baseline:
        tools.insert(0, (args.baseline, args.fixture, ["baseline"]))
    programs = {"go": ([go], [go, "alloc"])}
    for tool, src, variants in tools:
        counter = measured_runtime(tool, src, work / (variants[0] + "-src"))
        for name in variants:
            obj = work / (name + ".o")
            plain = work / (name + EXE)
            counted = work / (name + "-meter" + EXE)
            flags = ["-D", name.upper()] if name in args.variant else []
            run(tool, "obj", *flags, folder / "atl", obj)
            run(tool, "link", obj, tool.parent / "runtime.o", plain)
            run(tool, "link", obj, counter, counted)
            programs[name] = ([plain], [counted])
    return programs


def measure(programs, samples):
    expected = {}
    rows = defaultdict(list)
    for repeat in range(samples + 1):
        for name in ordered(list(programs), repeat):
            for counting, command in enumerate(programs[name]):
                # ATL counts runtime requests deterministically. Sample one
                # instrumented process. Go heap totals vary with GC activity.
                if counting and name != "go" and repeat != 1:
                    continue
                log, _ = run(*command)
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
                        calls, size = values if name == "go" else split(values[0])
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
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", choices=["maps", "lists", "frozen"])
    parser.add_argument("--atl", required=True, type=absolute)
    parser.add_argument("--src", default=ROOT.parent / "src", type=absolute)
    parser.add_argument("--variant", action="append", choices=["grouped"], default=[])
    parser.add_argument("--baseline", type=absolute)
    parser.add_argument("--fixture", type=absolute)
    parser.add_argument("--samples", type=positive, default=7)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.baseline and not args.fixture:
        parser.error("--baseline needs --fixture")
    if args.variant and args.topic != "maps":
        parser.error("--variant grouped requires maps")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as scratch:
        programs = build(args, Path(scratch))
        rows = measure(programs, args.samples)
    save(args.out, rows, args.samples)


if __name__ == "__main__":
    main()
