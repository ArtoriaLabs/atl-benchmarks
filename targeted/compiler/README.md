# Compiler performance

Self-build arrows compare the development builds after v0.0.9 and v0.0.10.
Application and macro arrows retain the v0.0.8 to post-v0.0.9 comparison.
Windows and Linux VM medians use 31 and 15 samples for self-builds,
16 and five for application builds, and seven and five for macros.
Go and Rust rows retain the v0.0.8 comparison results.

## Compiler building itself

Uncached source to object, including process startup and file output.
Phase and allocation rows use release mode. The allocation pass runs separately.

| Self-build | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 146.00 → 153.61 | 438.08 → 466.96 |
| Debug wall, ms | 157.88 → 166.18 | 471.43 → 521.39 |
| Load + parse, ms | 46.24 → 47.34 | 114.76 → 122.43 |
| Resolve, ms | 4.66 → 4.95 | 18.40 → 20.99 |
| Analyze + x64, ms | 63.63 → 68.93 | 233.60 → 253.22 |
| Optimize, ms | 4.85 → 5.17 | 14.25 → 15.58 |
| Encode, ms | 7.68 → 8.04 | 32.52 → 33.40 |
| Serialize object, ms | 0.47 → 0.49 | 3.62 → 4.10 |
| Heap requests | 4,717 → 4,836 | 4,663 → 4,781 |
| Requested MiB | 112.66 → 112.55 | 112.71 → 108.33 |
| Release object, bytes | 1,464,767 → 1,476,425 | 1,691,336 → 1,703,952 |

Each compiler builds its own sources. For a fixed-input comparison, use
`--fixture <pinned-src> --baseline <older-atl>`. Both tools built the same
`1b0f67a` tree with the old `pending` identifiers renamed. Windows includes
91 alternating pairs and Linux 15. The paired change is the median difference
within each pair. It can differ from the difference between the two medians.

| Fixed source, `1b0f67a` → `28a2e48` | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 155.83 → 153.94 | 467.96 → 458.02 |
| Debug wall, ms | 175.90 → 173.50 | 546.18 → 522.90 |
| Paired release change, ms | +1.26 | -1.15 |
| Paired debug change, ms | -0.54 | -9.97 |
| Release object, bytes | 1,465,766 → 1,462,034 | 1,692,440 → 1,688,248 |

### Cleanup analysis

Windows release builds of `tests/toolchain/cleanup.py`'s generated function.
Alternate `543c172` and `28a2e48` for 15 pairs. Every initializer can fail,
and every pair must emit identical objects. Times include startup and output.

| Bindings | Median wall, ms | Object, bytes |
| ---: | ---: | ---: |
| 192 | 12.33 → 11.85 | 34,542 |
| 768 | 24.34 → 17.91 | 140,386 |
| 2,048 | 85.35 → 38.84 | 375,486 |
| 4,096 | 264.86 → 82.36 | 751,654 |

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
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only self --atl-only --samples 31 --out .local-build/perf/compiler.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --only macros --out .local-build/perf/macros.json
```

Use `--atl-only` to skip Go and Rust. `--only self` isolates the compiler.
`--only project --files 512 --functions 4` spreads the workload over more files.
