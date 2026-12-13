# Compiler performance

## Compiler building itself

ATL `1298937`, no object cache. Medians of 13 native runs and nine under
Darling. Wall time includes launch and output. ± is median absolute deviation
for the current build. Darling columns omit launcher time. Phases and heap
requests are for release builds, with a separate allocation-counting pass.

| Metric | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Release wall, ms | 113.6 ± 0.5 | 342.9 ± 9.7 | — |
| Debug wall, ms | 118.9 ± 4.5 | 360.6 ± 9.7 | — |
| Load + parse, ms | 39.6 | 90.5 | 182.4 |
| Resolve, ms | 3.1 | 15.4 | 16.8 |
| Analyze + x64, ms | 44.4 | 172.8 | 208.2 |
| Optimize, ms | 3.8 | 12.8 | 13.8 |
| Encode, ms | 6.6 | 27.9 | 31.5 |
| Serialize object, ms | 0.4 | 3.6 | 3.9 |
| Heap requests | 3,649 | 3,597 | 3,595 |
| Requested MiB | 93.2 | 93.2 | 93.1 |
| Release object, bytes | 1,212,424 | 1,398,248 | 1,118,024 |

## Fixed compiler sources

Both tools compile `v0.0.4` in alternating order. **v0.0.4 → 1298937**.
The older timer grouped optimization and analysis, so only comparable
phases are shown.

| Metric | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Release wall, ms | 106.5 → 110.6 ± 3.4 | 312.9 → 317.4 ± 10.6 | — |
| Debug wall, ms | 109.1 → 110.7 ± 1.3 | 340.3 → 349.6 ± 8.9 | — |
| Load + parse, ms | 36.1 → 36.4 | 83.9 → 83.7 | 154.1 → 164.1 |
| Resolve, ms | 2.8 → 3.0 | 13.9 → 14.1 | 14.9 → 16.1 |
| Encode, ms | 6.6 → 6.5 | 27.2 → 27.7 | 29.4 → 29.4 |
| Heap requests | 3,521 → 3,521 | 3,469 → 3,469 | 3,466 → 3,466 |
| Requested MiB | 81.0 → 81.0 | 81.0 → 81.0 | 80.8 → 80.8 |
| Release object, bytes | 1,162,323 → 1,162,323 | 1,338,104 → 1,338,104 | 1,070,624 → 1,070,624 |

## Error propagation and short-circuit branches

Each comparison uses the earlier source tree and 13 paired builds.
**Propagation** (`72edce6 → 1892bd1`) skips temporary Results when `?`
consumes a built-in operation. **Branches** (`v0.0.3 → 8b540f2`) measures
direct branches on `&&`, `||` and `!` together with the new object writers.

| Metric | Propagation · Windows | Propagation · Linux | Branches · Windows | Branches · Linux |
| --- | ---: | ---: | ---: | ---: |
| Release object, bytes | 1,270,317 → 1,189,613 | 1,441,272 → 1,360,904 | 1,195,708 → 1,148,302 | 1,366,920 → 1,320,488 |
| Debug object, bytes | 1,881,711 → 1,804,670 | 2,117,304 → 2,040,504 | 1,806,394 → 1,773,769 | 2,048,936 → 2,016,688 |
| Release wall, ms | 123.2 → 119.2 | 436.9 → 419.2 | 135.2 → 122.4 | 309.6 → 294.6 |
| Debug wall, ms | 123.6 → 120.4 | 362.1 → 345.3 | 148.6 → 131.2 | 323.5 → 299.0 |
| Requested MiB | 91.7 → 82.7 | 91.5 → 82.5 | 83.1 → 81.8 | 83.0 → 81.8 |

## Object writers

Both compilers use direct branches. The optimized writers reserve sections
and tables up front and group relocations in two passes. Both wrote identical
bytes on each host from the `v0.0.3` sources. Debug data includes host paths.
Median `serialize object` µs over 13 paired runs, excluding file I/O.
Savings count heap bytes requested over the full build, including resizes.

| Target · mode | Windows µs | Linux µs | Windows MiB saved | Linux MiB saved |
| --- | ---: | ---: | ---: | ---: |
| COFF · release | 1,142 → 422 | 4,397 → 2,491 | 1.01 | 1.01 |
| COFF · debug | 1,774 → 639 | 6,737 → 3,604 | 1.25 | 1.17 |
| ELF · release | 1,415 → 557 | 4,758 → 3,531 | 2.75 | 2.75 |
| ELF · debug | 2,236 → 942 | 7,272 → 5,306 | 3.56 | 3.37 |
| Mach-O · release | 759 → 602 | 4,001 → 3,419 | 1.13 | 1.13 |
| Mach-O · debug | 1,376 → 879 | 5,428 → 5,063 | 1.41 | 1.34 |

## Build an application

Median wall ms for **ATL / Go**, including process startup and linking when
needed. Both programs call all 2,048 integer functions in the same order.
Each round changes the seed in main, builds, repeats the unchanged build
twice, then checks both programs' output. The Go standard library is warm.
Go debug uses `-gcflags="-N -l"`. Nine samples at 32 files, seven at 512.

| Files × functions per file | Windows changed | Linux changed | Windows cached | Linux cached | Windows repeat | Linux repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 × 64 · release | 59.2 / 1109.8 | 117.6 / 2203.3 | 48.1 / 219.8 | 5.0 / 103.2 | 10.9 / 163.8 | 5.2 / 114.2 |
| 32 × 64 · debug | 56.1 / 1108.8 | 143.1 / 1622.0 | 51.1 / 253.3 | 5.9 / 122.9 | 12.8 / 170.3 | 5.9 / 129.5 |
| 512 × 4 · release | 93.2 / 1351.7 | 135.3 / 2586.4 | 56.9 / 358.6 | 10.5 / 200.0 | 26.9 / 259.0 | 10.2 / 193.1 |
| 512 × 4 · debug | 101.3 / 1365.6 | 166.4 / 1745.6 | 56.3 / 362.3 | 11.9 / 196.3 | 30.1 / 276.8 | 11.5 / 195.3 |

Release sizes were 192 / 2,046 KiB on Windows and 196 / 2,076 KiB on Linux
for 32 files.

## Macro cost

The 32-file workload expands a constant or a multiply-add expression 2,048
times. All four variants must emit identical release objects. Median load
and parse time in ms across 15 native samples and nine under Darling.
Heap totals cover the full object build.

| Source | Windows | Linux | Darling | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain | 15.35 | 44.48 | 74.11 | 2,353 | 43.53 |
| File constant | 16.43 | 44.47 | 73.61 | 2,371 | 44.00 |
| Entry constant | 16.20 | 42.88 | 73.57 | 2,371 | 44.00 |
| Function-like | 16.14 | 44.52 | 74.64 | 2,373 | 43.74 |

## Run

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/compiler.json
```

Add `--fixture <pinned-src> --baseline <older-tool>` for a paired run,
`--only self --samples 13` to measure self-compilation,
`--only project --files 512 --functions 4 --samples 7` for the wide project,
or `--only macros --samples 15` for expansion. Darling supports `--only self`
and `--only macros`. Use `--skip-meter` if a tool lacks `-mem`.
