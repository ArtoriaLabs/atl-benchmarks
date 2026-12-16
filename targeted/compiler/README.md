# Compiler performance

Medians of seven runs on Windows and five on the Linux VM.
Application builds use 16 Windows samples.
Arrows compare published ATL v0.0.7 results with v0.0.8.

## Compiler building itself

Uncached source to object, including process startup and file output.
Phase and allocation rows use release mode. The allocation pass runs separately.

| Self-build | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 160.64 → 146.16 | 468.08 → 437.74 |
| Debug wall, ms | 154.00 → 155.06 | 454.26 → 449.39 |
| Load + parse, ms | 51.73 → 49.77 | 128.26 → 115.03 |
| Resolve, ms | 4.59 → 4.28 | 20.30 → 18.36 |
| Analyze + x64, ms | 66.76 → 60.23 | 249.23 → 226.97 |
| Optimize, ms | 4.95 → 4.53 | 15.91 → 14.32 |
| Encode, ms | 7.49 → 7.29 | 33.28 → 32.40 |
| Serialize object, ms | 0.46 → 0.45 | 4.37 → 4.12 |
| Heap requests | 4,308 → 4,383 | 4,253 → 4,328 |
| Requested MiB | 118.80 → 119.27 | 118.07 → 118.50 |
| Release object, bytes | 1,346,188 → 1,360,764 | 1,554,384 → 1,571,184 |

Each compiler builds its own sources. Use `--fixture <pinned-src>` with
`--baseline <older-atl>` for a comparison on identical input.

## Build an application

Each project calls the same 2,048 integer functions spread across 32 files.
Change a seed, build three times and check the executable's output. Cells give
wall ms for **changed / unchanged / repeat**, including launch and linking.
Go uses a warm standard library. Rust uses Cargo. Each tool keeps its own cache.

| Build | Windows | Linux | Windows / Linux KiB |
| --- | ---: | ---: | ---: |
| ATL release | 59.6 → 62.7 / 47.1 → 52.6 / 11.4 → 12.1 | 127.8 → 127.4 / 5.0 → 5.4 / 4.4 → 4.9 | 191.5 / 196.3 |
| Go release | 1,247.0 / 250.6 / 181.6 | 2,331.2 / 124.9 / 117.5 | 2,047.0 / 2,076.2 |
| Rust release | 1,222.7 / 96.3 / 97.5 | 2,664.9 / 45.9 / 47.5 | 250.0 / 561.4 |
| ATL debug | 59.0 → 69.4 / 45.7 → 52.9 / 13.0 → 13.3 | 127.2 → 127.1 / 5.1 → 5.5 / 5.3 → 5.0 | 542.3 / 433.0 |
| Go debug | 1,163.0 / 301.2 / 182.2 | 1,565.8 / 113.3 / 109.2 | 2,364.5 / 2,382.1 |
| Rust debug | 783.5 / 106.5 / 100.6 | 811.2 / 41.9 / 42.5 | 461.0 / 5,070.5 |

## Macro cost

Expand one constant or multiply-add expression 2,048 times. All four variants
must emit identical release objects. Timings cover loading and parsing.
Heap totals cover the whole object build, including resizes.

| Expansion | Windows ms | Linux ms | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: |
| Plain | 14.66 → 17.07 | 42.29 → 38.59 | 2,352 | 44.15 |
| File constant | 15.66 → 16.95 | 43.24 → 40.79 | 2,370 | 44.62 |
| Entry constant | 15.58 → 17.62 | 44.00 → 39.63 | 2,370 | 44.62 |
| Function-like | 15.46 → 15.30 | 46.30 → 37.75 | 2,372 | 44.37 |

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/compiler.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --only macros --out .local-build/perf/macros.json
```

Use `--only self` to isolate the compiler, or `--only project --files 512 --functions 4` to spread the workload across more files.
