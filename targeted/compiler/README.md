# Compiler performance

Medians of seven runs on Windows and five on the Linux VM.
Arrows compare published ATL v0.0.6 results with v0.0.7.

## Compiler building itself

Uncached source to object, including process startup and file output.
Phase and allocation rows use release mode. The allocation pass runs separately.

| Self-build | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 158.67 → 160.64 | 382.13 → 468.08 |
| Debug wall, ms | 144.98 → 154.00 | 415.06 → 454.26 |
| Load + parse, ms | 53.47 → 51.73 | 102.87 → 128.26 |
| Resolve, ms | 4.53 → 4.59 | 17.17 → 20.30 |
| Analyze + x64, ms | 63.61 → 66.76 | 201.45 → 249.23 |
| Optimize, ms | 4.93 → 4.95 | 13.69 → 15.91 |
| Encode, ms | 7.13 → 7.49 | 28.45 → 33.28 |
| Serialize object, ms | 0.48 → 0.46 | 3.15 → 4.37 |
| Heap requests | 4,109 → 4,308 | 4,054 → 4,253 |
| Requested MiB | 116.87 → 118.80 | 116.83 → 118.07 |
| Release object, bytes | 1,235,041 → 1,346,188 | 1,423,760 → 1,554,384 |

Each compiler builds its own sources. Use `--fixture <pinned-src>` with
`--baseline <older-atl>` for a comparison on identical input.

## Build an application

Each project calls the same 2,048 integer functions spread across 32 files.
Change a seed, build three times and check the executable's output. Cells give
wall ms for **changed / unchanged / repeat**, including launch and linking.
Go uses a warm standard library. Rust uses Cargo. Each tool keeps its own cache.

| Build | Windows | Linux | Windows / Linux KiB |
| --- | ---: | ---: | ---: |
| ATL release | 68.1 → 59.6 / 52.5 → 47.1 / 13.2 → 11.4 | 126.9 → 127.8 / 4.6 → 5.0 / 4.8 → 4.4 | 191.5 / 196.3 |
| Go release | 1,253.2 / 234.7 / 170.6 | 2,298.3 / 112.5 / 109.6 | 2,046.5 / 2,076.2 |
| Rust release | 1,165.0 / 90.3 / 88.6 | 2,635.4 / 43.4 / 42.0 | 250.0 / 561.4 |
| ATL debug | 68.4 → 59.0 / 51.5 → 45.7 / 14.1 → 13.0 | 140.7 → 127.2 / 5.7 → 5.1 / 5.7 → 5.3 | 542.3 / 432.9 |
| Go debug | 1,054.7 / 232.4 / 169.2 | 1,492.2 / 106.0 / 112.6 | 2,364.0 / 2,382.1 |
| Rust debug | 717.7 / 87.9 / 92.3 | 818.5 / 40.7 / 42.1 | 461.0 / 5,070.5 |

## Macro cost

Expand one constant or multiply-add expression 2,048 times. All four variants
must emit identical release objects. Timings cover loading and parsing.
Heap totals cover the whole object build, including resizes.

| Expansion | Windows ms | Linux ms | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: |
| Plain | 15.81 → 14.66 | 45.55 → 42.29 | 2,352 | 43.99 |
| File constant | 16.11 → 15.66 | 48.62 → 43.24 | 2,370 | 44.47 |
| Entry constant | 15.67 → 15.58 | 50.03 → 44.00 | 2,370 | 44.47 |
| Function-like | 17.21 → 15.46 | 45.38 → 46.30 | 2,372 | 44.21 |

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/compiler.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --only macros --out .local-build/perf/macros.json
```

Use `--only self` to isolate the compiler, or `--only project --files 512 --functions 4` to spread the workload across more files.
