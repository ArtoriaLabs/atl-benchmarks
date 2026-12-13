# Typed packets

AMD64 medians from nine alternating samples after warmup. ± is median
absolute deviation. Go 1.27.4 on Windows and
1.27.1 on Linux, with `GOEXPERIMENT=jsonv2` for the v2 rows.

## One packet

ATL `e513252` integer masks → `087c974` typed flags. 50,000 operations per process.
Nested point, UTF-8 name and 16 integers.
Each decode creates a fresh value. Each encode returns a fresh buffer.
Checksums cover the decoded data and encoded lengths (124, 44 and 103 bytes).

| Codec | Windows ns/op | Linux ns/op | Calls / bytes per op |
| --- | ---: | ---: | ---: |
| JSON decode | 1,196 → 1,159 ± 5 | 4,215 → 4,098 ± 61 | 3 / 105 |
| JSON encode | 718 → 707 ± 9 | 2,505 → 2,420 ± 96 | 1 / 128 |
| Protobuf decode | 691 → 667 ± 8 | 2,445 → 2,332 ± 58 | 3 / 105 |
| Protobuf encode | 502 → 484 ± 4 | 1,789 → 1,711 ± 90 | 1 / 64 |
| Ordered binary decode | 295 → 275 ± 1 | 956 → 948 ± 62 | 2 / 73 |
| Ordered binary encode | 198 → 201 ± 3 | 690 → 614 ± 100 | 1 / 128 |
| Go v1 decode | 1,693 ± 18 | 6,696 ± 177 | 5 / 184 |
| Go v1 encode | 576 ± 14 | 2,810 ± 84 | 1 / 128 |
| Go v2 decode | 1,373 ± 9 | 5,604 ± 131 | 5 / 184 |
| Go v2 encode | 592 ± 15 | 2,762 ± 98 | 1 / 128 |

Go rows use JSON. The last column counts current ATL heap requests including
resizes, or Go heap allocations. Typed flags kept allocation counts and the
16-byte record header and 32-byte field descriptor unchanged.

## Catalog build

ATL `b72c02c` → `9787d73`. Both programs declare 5,500 packet structs (12,100 fields), 55 groups and
a root. One reaches just Packet0. All reaches the entire tree. Each sample
changes an input ID, builds twice and checks the executable's output.
ATL uses release mode and Go uses `-ldflags="-s -w"`. Wall time includes
launch and linking. Dependencies are warm.

| Reachable | Windows changed / cached ms | Linux changed / cached ms | Windows / Linux KiB |
| --- | ---: | ---: | ---: |
| one · ATL before | 57.6 ± 6.4 / 34.5 | 128.1 ± 7.8 / 5.0 | 43.5 / 44.3 |
| one · ATL | 47.7 ± 5.8 / 28.4 | 103.6 ± 6.1 / 4.9 | 49.0 / 52.3 |
| one · Go | 956.2 ± 97.6 / 202.8 | 1,602.8 ± 81.7 / 173.5 | 2,670.5 / 2,492.2 |
| all · ATL before | 63.6 ± 5.0 / 29.8 | 149.0 ± 6.0 / 7.9 | 786.0 / 788.3 |
| all · ATL | 54.2 ± 3.9 / 30.1 | 120.7 ± 3.6 / 7.7 | 791.0 / 792.3 |
| all · Go | 880.2 ± 36.5 / 190.4 | 1,746.3 ± 60.0 / 173.4 | 4,259.5 / 3,948.2 |

Full catalog resolution took 18.2 → 11.3 ms on Windows and 77.1 → 48.0 ms on Linux.
Compiling the full ATL object requested 43.0 MiB on both hosts. Totals include resizes.

```sh
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --out .local-build/perf/packets.json
```

Add `--baseline <older-atl>` to measure both revisions in the same run.
