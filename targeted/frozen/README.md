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
| Commands · FrozenMap / global map | 2.06 / 7.82 | 8.11 / 40.25 | 7.89 / 40.27 |
| Commands · mutable map | 25.15 / 7.88 | 75.71 / 39.81 | 78.64 / 37.54 |
| Commands · switch | 1.75 / 1.97 | 6.58 / 4.62 | 7.94 / 5.34 |
| Commands · contains | 1.64 / 8.25 | 4.78 / 37.97 | 4.72 / 36.51 |
| Uniform hits · switch | 3.02 / 8.07 | 10.69 / 19.87 | 11.12 / 22.06 |
| Uniform hits · contains | 2.99 / 9.01 | 12.02 / 39.63 | 12.84 / 41.68 |
| Weighted hits · switch | 3.21 / 4.16 | 10.21 / 12.16 | 10.64 / 11.46 |
| Impossible length · switch | 0.72 / 3.95 | 4.51 / 8.86 | 5.88 / 9.17 |
| Unrelated miss · switch | 1.20 / 7.03 | 5.27 / 15.70 | 6.04 / 17.89 |
| One byte off · switch | 3.07 / 7.81 | 10.70 / 20.22 | 11.49 / 22.38 |
| One byte off · contains | 3.80 / 6.58 | 11.65 / 27.78 | 13.89 / 35.25 |
| Shared prefix · switch | 1.50 / 10.82 | 4.26 / 22.81 | 4.66 / 24.10 |
| Shared prefix · contains | 1.35 / 8.63 | 4.94 / 35.71 | 6.24 / 40.73 |
| 16 opcodes · switch | 0.69 / 7.92 | 2.16 / 16.85 | 2.35 / 16.18 |
| 16 opcodes · FrozenMap / array | 0.81 / 0.54 | 4.39 / 1.69 | 5.15 / 1.88 |

## Generated switches and tables

Each sample uses 131,072 hits. Switches use eleven native samples and seven
under Darling. The two FrozenMap rows use 31 and nine with ATL `8b540f2`.
Short strings have the form `render.1000`. The long prefix is
`engine.scene.materials.renderer.`. Most arms return integer constants.
The assignment case writes a local and returns it after the switch.
The last two rows use long common-prefix keys and a Go global map.
The lookup checks presence in both languages.

| Labels | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 2 short strings | 1.69 / 3.96 | 6.23 / 9.29 | 7.65 / 10.74 |
| 4 short strings | 1.67 / 5.77 | 6.57 / 14.00 | 6.07 / 16.52 |
| 8 short strings | 1.73 / 8.00 | 6.93 / 18.39 | 6.63 / 18.83 |
| 15 short strings | 1.72 / 11.12 | 6.04 / 24.68 | 6.49 / 26.44 |
| 16 short strings | 1.85 / 12.21 | 6.40 / 23.67 | 6.13 / 24.84 |
| 32 short strings | 1.86 / 15.42 | 9.63 / 37.88 | 9.03 / 40.78 |
| 64 short strings | 1.87 / 17.83 | 9.49 / 44.53 | 11.14 / 53.79 |
| 128 short strings | 4.18 / 21.14 | 15.72 / 49.45 | 16.99 / 54.90 |
| 256 short strings | 3.72 / 25.28 | 13.18 / 56.93 | 14.37 / 55.56 |
| 1,024 short strings | 3.08 / 33.60 | 12.55 / 70.93 | 14.27 / 99.60 |
| 32 · differing middle | 1.73 / 15.05 | 9.02 / 34.23 | 13.89 / 46.45 |
| 128 · long common prefix | 4.60 / 29.23 | 16.14 / 69.96 | 17.29 / 72.49 |
| 32 · one long outlier | 2.19 / 14.91 | 11.60 / 38.12 | 11.54 / 43.97 |
| 64 · assignment per arm | 12.79 / 18.11 | 30.29 / 44.45 | 29.83 / 55.68 |
| 128 · clusters of 8 integers | 2.44 / 17.76 | 13.55 / 45.61 | 9.74 / 39.44 |
| 128 · sparse integers | 1.71 / 17.58 | 8.21 / 45.89 | 8.15 / 42.69 |
| 1,024 · FrozenMap membership | 3.90 / 15.39 | 13.95 / 50.47 | 13.15 / 55.09 |
| 1,024 · FrozenMap lookup | 3.76 / 14.98 | 13.30 / 43.97 | 13.25 / 57.38 |

At 1,024 short labels, the ATL change from 3f3bf38 measured
529.44 → 3.08 ns on Windows and 1359.84 → 12.55 ns on Linux.

## Compiler cost

**ATL 3f3bf38 → v0.0.2** on the same expanded input. The runner also checks
that compiling the macro source directly emits the same current object.
Times sum the compiler's phases through object encoding. Sizes include the
benchmark harness and exclude the linked runtime.

| Labels | Windows µs | Linux µs | Windows bytes | Linux bytes |
| --- | ---: | ---: | ---: | ---: |
| 16 short strings | 669 → 721 | 1177 → 1087 | 4062 → 3324 | 5224 → 4624 |
| 1,024 short strings | 4310 → 1607 | 14988 → 5305 | 70810 → 15574 | 71960 → 16888 |
| 128 long labels | 1007 → 805 | 2684 → 1689 | 21707 → 4890 | 29816 → 6240 |
| 64 assignments | 802 → 769 | 1745 → 1635 | 6662 → 4722 | 7824 → 6056 |
| 128 sparse integers | 898 → 765 | 2458 → 1650 | 5972 → 5028 | 7024 → 6248 |
| 1,024 membership | 1607 → 1909 | 5468 → 6194 | 79016 → 13579 | 94616 → 14912 |
| 1,024 lookup | 1822 → 2184 | 4741 → 6009 | 79314 → 17935 | 94984 → 19368 |

The long-key tables use **v0.0.3 → 8b540f2** on the same expanded input.
Median compile µs through encoding over 31 native runs and nine under
Darling. Object sizes stayed the same for each target.

| 1,024 keys | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Membership | 1,708 → 1,648 | 5,139 → 4,842 | 4,855 → 4,488 |
| Checked lookup | 1,669 → 1,574 | 4,487 → 4,192 | 5,063 → 4,207 |

```sh
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --samples 13 --out .local-build/perf/frozen.json
python -B atl-benchmarks/tools/dispatch.py --atl .local-build/toolchain/atl --samples 11 --out .local-build/perf/dispatch.json
```

Add `--baseline <older-tool>` for a paired run or `--only tables` to isolate
the constant-map cases.
