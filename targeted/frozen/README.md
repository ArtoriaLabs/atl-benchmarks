# FrozenMap and switch dispatch

ATL v0.0.6, median ns/lookup. Windows shows **ATL / Go / Rust** and Linux
**ATL / Go**. Each workload uses matching inputs and verifies checksums.

## Fixed workloads

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Fixed commands | 1.94 / 7.98 / 10.95 | 6.81 / 35.50 |
| Mutable commands | 16.67 / 8.14 / 10.36 | 55.12 / 35.65 |
| Command switch | 1.74 / 1.96 / 2.10 | 6.41 / 4.06 |
| Command membership | 1.70 / 8.12 / 10.91 | 6.84 / 35.60 |
| Uniform switch | 3.29 / 8.54 / 8.22 | 9.64 / 18.86 |
| Weighted switch | 3.33 / 4.11 / 5.94 | 8.63 / 11.26 |
| Different lengths | 0.72 / 4.07 / 2.17 | 4.54 / 8.56 |
| Missing key | 1.23 / 6.86 / 7.49 | 5.10 / 14.88 |
| Near miss | 2.81 / 7.93 / 7.28 | 10.04 / 18.72 |
| Integer switch | 0.68 / 7.95 / 0.29 | 3.46 / 16.32 |
| Integer table | 0.68 / 0.56 / 0.32 | 1.37 / 1.44 |
| Shared prefix | 1.49 / 10.42 / 4.87 | 4.90 / 22.63 |

The first four rows repeat 15 commands in order. Other rows use 8,192
inputs and 32 passes. Weighted hits favor build, run, test and check.
Timed lookup loops have no heap allocations.

## Generated switches and tables

131,072 hits per sample. Compiler costs cover the ATL benchmark driver
through encoding on Windows. Object sizes exclude the linked runtime.

| Workload | Windows | Linux | Compile ms | Object bytes |
| --- | ---: | ---: | ---: | ---: |
| 2 strings | 1.72 / 4.13 / 3.51 | 6.73 / 8.82 | 3.20 | 13,777 |
| 4 strings | 1.69 / 5.69 / 3.52 | 8.84 / 14.50 | 3.38 | 13,793 |
| 8 strings | 1.65 / 8.04 / 5.37 | 6.52 / 19.46 | 3.10 | 13,835 |
| 15 strings | 1.71 / 10.83 / 6.81 | 7.21 / 22.73 | 3.06 | 13,915 |
| 16 strings | 1.73 / 11.98 / 7.45 | 5.73 / 24.25 | 3.05 | 13,907 |
| 32 strings | 1.98 / 15.47 / 9.59 | 9.09 / 37.12 | 3.00 | 14,085 |
| 64 strings | 1.99 / 17.92 / 14.06 | 8.15 / 44.43 | 3.11 | 14,361 |
| 128 strings | 4.34 / 20.70 / 26.09 | 14.82 / 49.81 | 3.33 | 15,431 |
| 256 strings | 4.00 / 26.50 / 55.80 | 13.63 / 55.56 | 3.42 | 17,007 |
| 1024 strings | 3.88 / 39.84 / 292.86 | 11.34 / 75.00 | 4.09 | 26,231 |
| 32 middle digits | 1.87 / 16.24 / 8.54 | 8.19 / 34.84 | 4.53 | 14,371 |
| 128 long prefixes | 4.88 / 30.00 / 255.43 | 15.72 / 65.07 | 3.96 | 15,527 |
| 32 mixed lengths | 2.29 / 14.82 / 10.91 | 11.26 / 38.25 | 3.22 | 14,483 |
| 64 assignments | 12.76 / 18.38 / 15.32 | 29.33 / 43.87 | 3.21 | 15,339 |
| 128 clustered integers | 3.25 / 21.24 / 16.75 | 9.35 / 43.28 | 3.18 | 15,629 |
| 128 sparse integers | 1.51 / 18.03 / 16.20 | 7.91 / 39.19 | 3.20 | 15,613 |
| 1,024 membership | 3.67 / 14.79 / 18.31 | 14.95 / 48.36 | 4.02 | 24,252 |
| 1,024 values | 3.60 / 14.03 / 18.64 | 14.09 / 49.46 | 5.25 | 28,486 |

Short strings look like `render.1000`. Long prefixes start with
`engine.scene.materials.renderer.`. Most arms return constants. The
assignment case writes a local and returns it after the switch.
The last two rows look up keys with a long shared prefix.

```sh
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/frozen.json
python -B atl-benchmarks/tools/dispatch.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/dispatch.json
```
