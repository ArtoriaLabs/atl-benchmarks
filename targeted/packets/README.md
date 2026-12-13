# Typed packets

AMD64 medians from nine alternating samples after warmup. ± is median
absolute deviation. ATL `b72c02c` → `1298937`. Go 1.27.4 on Windows and
1.27.1 on Linux, with `GOEXPERIMENT=jsonv2` for the v2 rows.

## One packet

50,000 operations per process. Nested point, UTF-8 name and 16 integers.
Each decode creates a fresh value. Each encode returns a fresh buffer.
Checksums cover the decoded data and encoded lengths (124, 44 and 103 bytes).

| Codec | Windows ns/op | Linux ns/op | Calls / bytes per op |
| --- | ---: | ---: | ---: |
| JSON decode | 1,959 → 1,249 ± 20 | 7,667 → 4,475 ± 85 | 3 / 105 |
| JSON encode | 1,157 → 753 ± 8 | 3,710 → 2,631 ± 128 | 1 / 128 |
| Protobuf decode | 699 → 677 ± 6 | 2,498 → 2,411 ± 92 | 3 / 105 |
| Protobuf encode | 534 → 506 ± 10 | 2,131 → 1,804 ± 61 | 1 / 64 |
| Ordered binary decode | 593 → 295 ± 1 | 1,983 → 960 ± 36 | 2 / 73 |
| Ordered binary encode | 255 → 198 ± 4 | 768 → 666 ± 27 | 1 / 128 |
| Go v1 decode | 1,777 ± 56 | 6,610 ± 467 | 5 / 184 |
| Go v1 encode | 625 ± 40 | 2,729 ± 103 | 1 / 128 |
| Go v2 decode | 1,415 ± 37 | 5,677 ± 162 | 5 / 184 |
| Go v2 encode | 587 ± 11 | 2,689 ± 141 | 1 / 128 |

Go rows use JSON. The last column counts current ATL heap requests including
resizes, or Go heap allocations. JSON and binary encoding each went from
two requests (192 B) to one (128 B).

## Catalog build

Both programs declare 5,500 packet structs (12,100 fields), 55 groups and
a root. One reaches just Packet0. All reaches the entire tree. Each sample
changes an input ID, builds twice and checks the executable's output.
ATL uses release mode and Go uses `-ldflags="-s -w"`. Wall time includes
launch and linking. Dependencies are warm.

| Reachable | Windows changed / cached ms | Linux changed / cached ms | Windows / Linux KiB |
| --- | ---: | ---: | ---: |
| one · ATL before | 58.6 ± 4.9 / 36.1 | 139.1 ± 9.7 / 5.2 | 43.5 / 44.3 |
| one · ATL | 45.9 ± 5.1 / 26.3 | 105.1 ± 6.9 / 5.2 | 47.0 / 44.3 |
| one · Go | 901.2 ± 79.0 / 226.4 | 1,720.2 ± 91.6 / 164.8 | 2,670.5 / 2,492.2 |
| all · ATL before | 61.1 ± 3.5 / 28.2 | 171.4 ± 8.1 / 8.6 | 786.0 / 788.3 |
| all · ATL | 57.0 ± 3.9 / 30.9 | 128.8 ± 5.9 / 8.3 | 789.0 / 788.3 |
| all · Go | 962.8 ± 69.9 / 218.0 | 1,941.1 ± 163.5 / 219.9 | 4,259.5 / 3,948.2 |

Full catalog resolution took 18.5 → 11.2 ms on Windows and 83.3 → 51.5 ms on Linux.
Compiling the full ATL object requested 43.4 MiB on both hosts. Totals include resizes.

```sh
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --out .local-build/perf/packets.json
```

Add `--baseline <older-atl>` to measure both revisions in the same run.
