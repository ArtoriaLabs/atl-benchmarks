# Compiler performance

Arrows compare ATL v0.0.8 with the development build after v0.0.9.
Windows and Linux VM medians use 31 and 15 samples for self-builds,
16 and five for application builds, and seven and five for macros.
Go and Rust rows retain the v0.0.8 comparison results.

## Compiler building itself

Uncached source to object, including process startup and file output.
Phase and allocation rows use release mode. The allocation pass runs separately.

| Self-build | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 146.16 → 146.00 | 437.74 → 438.08 |
| Debug wall, ms | 155.06 → 157.88 | 449.39 → 471.43 |
| Load + parse, ms | 49.77 → 46.24 | 115.03 → 114.76 |
| Resolve, ms | 4.28 → 4.66 | 18.36 → 18.40 |
| Analyze + x64, ms | 60.23 → 63.63 | 226.97 → 233.60 |
| Optimize, ms | 4.53 → 4.85 | 14.32 → 14.25 |
| Encode, ms | 7.29 → 7.68 | 32.40 → 32.52 |
| Serialize object, ms | 0.45 → 0.47 | 4.12 → 3.62 |
| Heap requests | 4,383 → 4,717 | 4,328 → 4,663 |
| Requested MiB | 119.27 → 112.66 | 118.50 → 112.71 |
| Release object, bytes | 1,360,764 → 1,464,767 | 1,571,184 → 1,691,336 |

Each compiler builds its own sources. Use `--fixture <pinned-src>` with
`--baseline <older-atl>` for a comparison on identical input.

## Build an application

Each project calls the same 2,048 integer functions spread across 32 files.
Change a seed, build three times and check the executable's output. Cells give
wall ms for **changed / unchanged / repeat**, including launch and linking.
Go uses a warm standard library. Rust uses Cargo. Each tool keeps its own cache.

| Build | Windows | Linux | Windows / Linux KiB |
| --- | ---: | ---: | ---: |
| ATL release | 62.7 → 54.2 / 52.6 → 13.1 / 12.1 → 12.1 | 127.4 → 115.3 / 5.4 → 5.3 / 4.9 → 5.4 | 160.0 / 164.3 |
| Go release | 1,247.0 / 250.6 / 181.6 | 2,331.2 / 124.9 / 117.5 | 2,047.0 / 2,076.2 |
| Rust release | 1,222.7 / 96.3 / 97.5 | 2,664.9 / 45.9 / 47.5 | 250.0 / 561.4 |
| ATL debug | 69.4 → 52.1 / 52.9 → 14.7 / 13.3 → 14.8 | 127.1 → 129.3 / 5.5 → 5.7 / 5.0 → 5.5 | 542.3 / 432.3 |
| Go debug | 1,163.0 / 301.2 / 182.2 | 1,565.8 / 113.3 / 109.2 | 2,364.5 / 2,382.1 |
| Rust debug | 783.5 / 106.5 / 100.6 | 811.2 / 41.9 / 42.5 | 461.0 / 5,070.5 |

## Macro cost

Expand one constant or multiply-add expression 2,048 times. All four variants
must emit identical release objects. Timings cover loading and parsing.
Heap totals cover the whole object build, including resizes.

| Expansion | Windows ms | Linux ms | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: |
| Plain | 17.07 → 12.63 | 38.59 → 35.80 | 2,325 | 35.84 |
| File constant | 16.95 → 12.94 | 40.79 → 36.52 | 2,343 | 36.32 |
| Entry constant | 17.62 → 12.79 | 39.63 → 38.67 | 2,343 | 36.32 |
| Function-like | 15.30 → 12.71 | 37.75 → 36.10 | 2,345 | 36.06 |

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/compiler.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --only macros --out .local-build/perf/macros.json
```

Use `--atl-only` to skip Go and Rust. `--only self` isolates the compiler.
`--only project --files 512 --functions 4` spreads the workload over more files.
