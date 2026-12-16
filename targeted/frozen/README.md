# FrozenMap and switch dispatch

Median ns/lookup. Each workload uses matching inputs and verifies checksums.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

## Fixed workloads

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Fixed commands | 1.94 → 1.94 / 7.84 / 10.59 | 6.81 → 6.89 / 37.26 / 40.79 |
| Mutable commands | 16.67 → 16.12 / 7.99 / 10.03 | 55.12 → 57.25 / 37.08 / 38.19 |
| Command switch | 1.74 → 1.73 / 1.96 / 2.06 | 6.41 → 7.31 / 4.31 / 18.69 |
| Command membership | 1.70 → 1.68 / 7.97 / 10.29 | 6.84 → 7.81 / 35.66 / 36.74 |
| Uniform switch | 3.29 → 3.02 / 8.25 / 8.10 | 9.64 → 10.48 / 19.66 / 24.83 |
| Weighted switch | 3.33 → 3.13 / 4.03 / 5.80 | 8.63 → 9.55 / 11.49 / 20.64 |
| Different lengths | 0.72 → 0.74 / 3.71 / 2.18 | 4.54 → 4.52 / 8.69 / 11.36 |
| Missing key | 1.23 → 1.21 / 6.92 / 7.39 | 5.10 → 5.13 / 15.35 / 18.99 |
| Near miss | 2.81 → 3.16 / 7.86 / 7.44 | 10.04 → 11.05 / 19.12 / 20.55 |
| Integer switch | 0.68 → 0.68 / 7.85 / 0.29 | 3.46 → 1.83 / 16.42 / 0.94 |
| Integer table | 0.68 → 0.68 / 0.54 / 0.32 | 1.37 → 2.08 / 1.45 / 1.23 |
| Shared prefix | 1.49 → 1.48 / 10.55 / 4.83 | 4.90 → 5.61 / 22.13 / 21.82 |

The first four rows repeat 15 commands in order. Other rows use 8,192
inputs and 32 passes. Weighted hits favor build, run, test and check.
Timed lookup loops have no heap allocations.

## Generated switches and tables

131,072 hits per sample. Compiler costs cover the ATL benchmark driver
through encoding on Windows. Object sizes exclude the linked runtime.

| Workload | Windows | Linux | Compile ms | Object bytes |
| --- | ---: | ---: | ---: | ---: |
| 2 strings | 1.72 → 1.68 / 3.87 / 3.20 | 6.73 → 6.92 / 8.85 / 8.69 | 3.02 | 13,777 |
| 4 strings | 1.69 → 1.66 / 5.73 / 3.80 | 8.84 → 7.18 / 13.78 / 12.74 | 3.36 | 13,793 |
| 8 strings | 1.65 → 1.64 / 7.96 / 5.37 | 6.52 → 7.08 / 18.85 / 15.28 | 3.16 | 13,835 |
| 15 strings | 1.71 → 1.71 / 10.89 / 6.78 | 7.21 → 6.27 / 26.47 / 21.22 | 3.02 | 13,915 |
| 16 strings | 1.73 → 1.70 / 11.10 / 6.12 | 5.73 → 8.78 / 26.29 / 23.36 | 3.20 | 13,907 |
| 32 strings | 1.98 → 1.99 / 15.54 / 9.16 | 9.09 → 9.44 / 37.66 / 28.93 | 3.08 | 14,085 |
| 64 strings | 1.99 → 1.99 / 17.80 / 14.15 | 8.15 → 9.13 / 41.56 / 44.66 | 3.15 | 14,361 |
| 128 strings | 4.34 → 4.40 / 20.82 / 25.71 | 14.82 → 14.97 / 47.30 / 79.02 | 3.23 | 15,431 |
| 256 strings | 4.00 → 3.75 / 25.61 / 54.91 | 13.63 → 11.54 / 53.88 / 122.91 | 3.29 | 17,007 |
| 1024 strings | 3.88 → 3.24 / 33.81 / 207.57 | 11.34 → 11.99 / 71.79 / 520.48 | 4.02 | 26,231 |
| 32 middle digits | 1.87 → 1.89 / 14.81 / 7.48 | 8.19 → 8.77 / 37.69 / 29.72 | 3.00 | 14,371 |
| 128 long prefixes | 4.88 → 4.78 / 29.59 / 247.92 | 15.72 → 17.18 / 65.95 / 951.97 | 3.15 | 15,527 |
| 32 mixed lengths | 2.29 → 2.34 / 14.93 / 11.07 | 11.26 → 10.57 / 37.19 / 29.53 | 3.15 | 14,483 |
| 64 assignments | 12.76 → 13.16 / 17.84 / 14.35 | 29.33 → 26.42 / 43.58 / 44.85 | 3.19 | 15,339 |
| 128 clustered integers | 3.25 → 2.48 / 17.92 / 14.81 | 9.35 → 9.22 / 39.25 / 36.25 | 3.19 | 15,629 |
| 128 sparse integers | 1.51 → 1.60 / 17.71 / 16.25 | 7.91 → 8.57 / 50.93 / 50.97 | 3.25 | 15,613 |
| 1,024 membership | 3.67 → 3.75 / 14.14 / 17.86 | 14.95 → 15.30 / 51.67 / 53.09 | 4.00 | 24,252 |
| 1,024 values | 3.60 → 3.51 / 13.95 / 17.84 | 14.09 → 14.13 / 50.77 / 58.17 | 3.93 | 28,486 |

Short strings look like `render.1000`. Long prefixes start with
`engine.scene.materials.renderer.`. Most arms return constants. The
assignment case writes a local and returns it after the switch.
The last two rows look up keys with a long shared prefix.

```sh
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/frozen.json
python -B atl-benchmarks/tools/dispatch.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/dispatch.json
```
