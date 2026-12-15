# Compiler performance

ATL v0.0.6. Medians of seven runs on Windows and five on the Linux VM.

## Compiler building itself

Uncached source to object, including process startup and file output.
Phase and allocation rows use release mode. The allocation pass runs separately.

| Self-build | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 158.67 | 422.95 |
| Debug wall, ms | 144.98 | 446.62 |
| Load + parse, ms | 53.47 | 108.00 |
| Resolve, ms | 4.53 | 18.39 |
| Analyze + x64, ms | 63.61 | 217.11 |
| Optimize, ms | 4.93 | 13.69 |
| Encode, ms | 7.13 | 30.55 |
| Serialize object, ms | 0.48 | 3.67 |
| Heap requests | 4,109 | 4,054 |
| Requested MiB | 116.87 | 116.83 |
| Release object, bytes | 1,235,041 | 1,423,760 |

The earlier `9787d73` build took 115.9 ms on Windows and 321.0 ms on Linux
to compile its own sources. Source size and features changed between versions.
Use `--fixture <pinned-src> --baseline <older-atl>` for identical input.

## Build an application

Each project calls the same 2,048 integer functions spread across 32 files.
Change a seed, build three times and check the executable's output. Cells give
wall ms for **changed / unchanged / repeat**, including launch and linking.
Go uses a warm standard library. Rust uses Cargo. Each tool keeps its own cache.

| Build | Windows | Linux | Windows KiB |
| --- | ---: | ---: | ---: |
| ATL release | 68.1 / 52.5 / 13.2 | 133.6 / 5.3 / 5.5 | 191.5 |
| Go release | 1,376.0 / 248.4 / 176.4 | 2,584.9 / 143.8 / 146.3 | 2,047.0 |
| Rust release | 1,403.0 / 116.5 / 100.3 | — | 250.0 |
| ATL debug | 68.4 / 51.5 / 14.1 | 147.9 / 5.8 / 6.3 | 542.3 |
| Go debug | 1,173.5 / 295.4 / 181.6 | 1,709.6 / 136.9 / 125.9 | 2,364.0 |
| Rust debug | 819.7 / 115.4 / 113.6 | — | 461.0 |

## Macro cost

Expand one constant or multiply-add expression 2,048 times. All four variants
must emit identical release objects. Timings cover loading and parsing.
Heap totals cover the whole object build, including resizes.

| Expansion | Windows ms | Linux ms | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: |
| Plain | 15.81 | 45.55 | 2,352 | 43.84 |
| File constant | 16.11 | 48.62 | 2,370 | 44.31 |
| Entry constant | 15.67 | 50.03 | 2,370 | 44.31 |
| Function-like | 17.21 | 45.38 | 2,372 | 44.06 |

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/compiler.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 7 --only macros --out .local-build/perf/macros.json
```

Use `--only self` to isolate the compiler, or `--only project --files 512
--functions 4` to spread the workload across more files.
