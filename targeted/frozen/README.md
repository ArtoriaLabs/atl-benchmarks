# FrozenMap and switch dispatch

Median ns/lookup. Each workload uses matching inputs and verifies checksums.
Both hosts show **ATL / Go / Rust**.
Fixed workloads use 15 Windows and 30 Linux samples. Generated cases use seven and five.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

## Fixed workloads

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Fixed commands | 1.94 → 1.94 / 7.86 / 10.85 | 6.89 → 6.98 / 37.58 / 38.34 |
| Mutable commands | 16.12 → 16.20 / 7.91 / 10.42 | 57.25 → 54.70 / 35.65 / 36.50 |
| Command switch | 1.73 → 1.76 / 1.99 / 2.07 | 7.31 → 7.40 / 4.34 / 16.65 |
| Command membership | 1.68 → 1.73 / 7.91 / 10.55 | 7.81 → 7.00 / 35.06 / 36.98 |
| Uniform switch | 3.02 → 3.33 / 7.95 / 8.13 | 10.48 → 9.72 / 19.31 / 24.76 |
| Weighted switch | 3.13 → 3.21 / 4.10 / 5.86 | 9.55 → 9.22 / 12.07 / 20.29 |
| Different lengths | 0.74 → 0.74 / 3.70 / 2.18 | 4.52 → 3.96 / 8.33 / 10.69 |
| Missing key | 1.21 → 1.23 / 6.80 / 7.40 | 5.13 → 5.13 / 14.96 / 19.49 |
| Near miss | 3.16 → 2.79 / 7.83 / 7.38 | 11.05 → 9.14 / 19.03 / 19.91 |
| Integer switch | 0.68 → 0.68 / 7.85 / 0.29 | 1.83 → 2.85 / 16.03 / 1.06 |
| Integer table | 0.68 → 0.68 / 0.54 / 0.32 | 2.08 → 1.94 / 1.62 / 1.29 |
| Shared prefix | 1.48 → 1.48 / 11.11 / 5.01 | 5.61 → 4.81 / 21.76 / 22.71 |

The first four rows repeat 15 commands in order. Other rows use 8,192
inputs and 32 passes. Weighted hits favor build, run, test and check.
Timed lookup loops have no heap allocations.

Moving the frozen table to an ATL struct kept these loops allocation-free.
Windows AMD64, 31 alternating ATL pairs, median ns/lookup before → after.
Fixed commands 2.36 → 2.35, membership 1.79 → 1.78, integer table
1.04 → 1.03, shared prefix 1.49 → 1.50.

## Switch expressions

Windows AMD64, ATL only, 31 paired samples of the same expression-bodied
classifiers before and after sharing dispatch with statement switches.
Median ns/lookup. Both forms built with the new compiler produced identical
benchmark executables.

| Command | Uniform | Weighted | Miss | Near miss | Shared prefix |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6.33 → 2.07 | 13.51 → 3.61 | 10.29 → 3.62 | 16.05 → 1.51 | 18.19 → 3.04 | 12.07 → 1.73 |

## Generated switches and tables

131,072 hits per sample. Compiler costs cover the ATL benchmark driver
through encoding on Windows. Object sizes exclude the linked runtime.

| Workload | Windows | Linux | Compile ms | Object bytes |
| --- | ---: | ---: | ---: | ---: |
| 2 strings | 1.68 → 1.68 / 3.91 / 3.41 | 6.92 → 6.74 / 8.59 / 9.02 | 3.17 | 13,713 |
| 4 strings | 1.66 → 1.70 / 5.69 / 3.51 | 7.18 → 7.09 / 14.85 / 13.12 | 3.03 | 13,729 |
| 8 strings | 1.64 → 1.69 / 8.03 / 5.53 | 7.08 → 6.45 / 18.59 / 17.45 | 3.13 | 13,771 |
| 15 strings | 1.71 → 1.68 / 11.00 / 6.87 | 6.27 → 5.19 / 22.96 / 20.93 | 2.99 | 13,851 |
| 16 strings | 1.70 → 1.68 / 11.16 / 6.38 | 8.78 → 6.85 / 22.54 / 19.05 | 3.06 | 13,827 |
| 32 strings | 1.99 → 1.99 / 15.24 / 9.01 | 9.44 → 9.14 / 37.86 / 30.06 | 3.07 | 14,021 |
| 64 strings | 1.99 → 2.00 / 17.76 / 14.31 | 9.13 → 9.01 / 43.15 / 47.21 | 3.18 | 14,297 |
| 128 strings | 4.40 → 4.72 / 20.90 / 25.91 | 14.97 → 14.51 / 49.08 / 79.16 | 3.21 | 15,367 |
| 256 strings | 3.75 → 3.93 / 28.37 / 59.58 | 11.54 → 13.80 / 55.41 / 146.14 | 3.46 | 16,943 |
| 1024 strings | 3.24 → 3.15 / 33.25 / 206.21 | 11.99 → 12.36 / 67.84 / 526.42 | 4.65 | 26,167 |
| 32 middle digits | 1.89 → 2.13 / 16.98 / 8.90 | 8.77 → 9.48 / 35.08 / 27.99 | 2.98 | 14,307 |
| 128 long prefixes | 4.78 → 4.93 / 29.89 / 248.44 | 17.18 → 18.15 / 69.49 / 974.09 | 3.78 | 15,463 |
| 32 mixed lengths | 2.34 → 2.19 / 15.27 / 10.81 | 10.57 → 11.05 / 38.79 / 30.33 | 4.24 | 14,403 |
| 64 assignments | 13.16 → 12.74 / 18.06 / 14.21 | 26.42 → 29.35 / 43.11 / 45.31 | 3.25 | 15,275 |
| 128 clustered integers | 2.48 → 2.31 / 18.58 / 14.96 | 9.22 → 11.04 / 40.50 / 36.91 | 3.17 | 15,549 |
| 128 sparse integers | 1.60 → 1.95 / 17.74 / 16.32 | 8.57 → 6.42 / 40.19 / 38.07 | 3.19 | 15,533 |
| 1,024 membership | 3.75 → 3.51 / 13.81 / 17.81 | 15.30 → 14.61 / 41.36 / 52.55 | 3.90 | 24,188 |
| 1,024 values | 3.51 → 3.80 / 15.13 / 18.87 | 14.13 → 14.70 / 48.55 / 53.17 | 4.05 | 28,422 |

Short strings look like `render.1000`. Long prefixes start with
`engine.scene.materials.renderer.`. Most arms return constants. The
assignment case writes a local and returns it after the switch.
The last two rows look up keys with a long shared prefix.

```sh
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/frozen.json
python -B atl-benchmarks/tools/dispatch.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/dispatch.json
```
