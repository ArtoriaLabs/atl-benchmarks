# FrozenMap and switch dispatch

Each cell gives median ns/lookup for **ATL / Go**. Darling runs both Mach-O
binaries on Linux. Each pair uses the same input order and verifies checksums.

## Fixed workloads

Thirteen native samples and nine under Darling. The first four rows repeat
15 commands in order. The other rows use 8,192 generated inputs and 32
passes. Weighted hits favor build, run, test and check. All timed loops made
zero heap allocations. Go uses a map for string membership and a fixed
array for dense integer indexing.

| Workload | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Commands · FrozenMap / global map | 2.18 / 7.85 | 8.39 / 35.25 | 8.38 / 37.59 |
| Commands · mutable map | 25.53 / 7.94 | 72.11 / 33.77 | 67.33 / 34.63 |
| Commands · switch | 1.81 / 1.99 | 6.90 / 4.18 | 5.99 / 4.59 |
| Commands · contains | 1.75 / 7.96 | 5.24 / 32.65 | 6.50 / 34.12 |
| Uniform hits · switch | 3.28 / 7.99 | 9.51 / 18.02 | 10.64 / 19.90 |
| Uniform hits · contains | 3.31 / 8.24 | 9.63 / 34.67 | 9.98 / 38.51 |
| Weighted hits · switch | 3.22 / 4.04 | 8.92 / 10.50 | 8.50 / 14.23 |
| Impossible length · switch | 0.72 / 3.75 | 3.10 / 7.94 | 2.93 / 9.42 |
| Unrelated miss · switch | 1.20 / 6.80 | 3.62 / 14.76 | 3.54 / 16.41 |
| One byte off · switch | 2.79 / 7.83 | 9.01 / 18.94 | 9.11 / 18.96 |
| One byte off · contains | 3.46 / 7.03 | 10.92 / 26.32 | 11.24 / 27.80 |
| Shared prefix · switch | 1.47 / 10.43 | 3.74 / 22.68 | 3.79 / 22.59 |
| Shared prefix · contains | 1.35 / 8.25 | 5.90 / 33.95 | 4.97 / 35.77 |
| 16 opcodes · switch | 0.68 / 7.91 | 2.31 / 15.79 | 2.19 / 16.38 |
| 16 opcodes · FrozenMap / array | 1.14 / 0.54 | 4.25 / 1.61 | 4.15 / 2.08 |

## Generated switches

Eleven native samples and seven under Darling, each with 131,072 hits.
Short strings have the form `render.1000`. The long prefix is
`engine.scene.materials.renderer.`. Most arms return integer constants.
The assignment case writes a local and returns it after the switch.

| Labels | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 2 short strings | 1.81 / 4.02 | 5.98 / 10.68 | 7.18 / 10.73 |
| 4 short strings | 1.69 / 5.65 | 5.37 / 13.82 | 6.32 / 15.40 |
| 8 short strings | 1.80 / 8.26 | 6.76 / 19.95 | 7.50 / 21.09 |
| 15 short strings | 1.82 / 12.03 | 5.37 / 22.85 | 6.59 / 22.80 |
| 16 short strings | 1.68 / 10.98 | 6.77 / 23.31 | 5.37 / 22.72 |
| 32 short strings | 1.87 / 16.01 | 11.06 / 38.10 | 8.93 / 38.67 |
| 64 short strings | 1.84 / 18.09 | 10.89 / 44.26 | 8.12 / 48.48 |
| 128 short strings | 4.18 / 20.87 | 14.95 / 48.65 | 13.48 / 47.21 |
| 256 short strings | 3.75 / 25.49 | 14.33 / 57.45 | 12.71 / 58.64 |
| 1,024 short strings | 3.27 / 34.00 | 11.11 / 70.88 | 11.51 / 70.22 |
| 32 · differing middle | 4.06 / 21.34 | 9.65 / 35.51 | 8.84 / 35.69 |
| 128 · long common prefix | 5.73 / 38.96 | 15.53 / 69.19 | 15.45 / 68.05 |
| 32 · one long outlier | 3.12 / 19.36 | 10.88 / 37.27 | 10.57 / 41.39 |
| 64 · assignment per arm | 17.39 / 25.31 | 27.64 / 45.75 | 28.10 / 48.10 |
| 128 · clusters of 8 integers | 2.74 / 20.27 | 9.85 / 39.01 | 9.53 / 42.35 |
| 128 · sparse integers | 1.84 / 20.35 | 7.76 / 39.26 | 7.91 / 40.50 |

At 1,024 short labels, the ATL change from 3f3bf38 measured
530.00 → 3.27 ns on Windows and 1400.32 → 11.11 ns on Linux.

## Compiler cost

**ATL 3f3bf38 → current** on the same expanded input. The runner also checks
that compiling the macro source directly emits the same current object.
Times sum the compiler's phases through object encoding. Sizes include the
benchmark harness and exclude the linked runtime.

| Labels | Windows µs | Linux µs | Windows bytes | Linux bytes |
| --- | ---: | ---: | ---: | ---: |
| 16 short strings | 673 → 716 | 1181 → 1032 | 4062 → 3324 | 5224 → 4624 |
| 1,024 short strings | 4524 → 1703 | 14582 → 5002 | 70810 → 15574 | 71960 → 16888 |
| 128 long labels | 1729 → 1322 | 2475 → 1641 | 21707 → 4890 | 29816 → 6240 |
| 64 assignments | 1368 → 1244 | 1658 → 1471 | 6662 → 4722 | 7824 → 6056 |
| 128 sparse integers | 1020 → 851 | 1918 → 1454 | 5972 → 5028 | 7024 → 6248 |

```sh
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --samples 13 --out .local-build/perf/frozen.json
python -B atl-benchmarks/tools/dispatch.py --atl .local-build/toolchain/atl --samples 11 --out .local-build/perf/dispatch.json
```

Add `--baseline <older-tool>` to the dispatch command for a paired run.
