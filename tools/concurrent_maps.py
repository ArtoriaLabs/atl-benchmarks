# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure cache growth, insertion, shared reads and mixed map access."""
import argparse
import tempfile
from collections import defaultdict
from pathlib import Path

from batches import compare
from measure import EXE, ROOT, absolute, positive, save
from target import Target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", type=absolute, required=True)
    parser.add_argument("--baseline", type=absolute, help="compiler with the prior stdlib")
    parser.add_argument("--out", type=absolute, required=True)
    parser.add_argument("--n", type=positive, default=32)
    parser.add_argument("--samples", type=positive, default=9)
    parser.add_argument("--no-rust", action="store_true", help="skip the Rust comparison")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    topic = ROOT / "targeted" / "concurrent"
    rows = defaultdict(list)
    keys = 4096
    total = keys * (keys - 1) // 2
    expected = {
        "growing": total, "reserved": total, "serial": keys, "contended": keys,
        "clock": 8192, "readers": 3 * total, "mixed": 2 * total, "snapshots": 3 * total,
    }
    names = {name.capitalize(): name for name in expected}
    with tempfile.TemporaryDirectory(dir=args.out.parent) as scratch:
        work = Path(scratch)
        go = work / ("store" + EXE)
        Target(go_test=True).build_go(topic / "go", go)
        compare(args, work, rows, topic / "atl" / "cache_bench.atl", {"go": go}, names, expected)
    save(args.out, rows, args.samples)


if __name__ == "__main__":
    main()
