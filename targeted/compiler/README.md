# Compiler performance

## Compiler building itself

ATL `8b540f2` compiled its own sources to a native object with caching off.
Medians of 13 native runs and nine for macOS under Darling. Wall time
includes launch and output. The Darling figures exclude launcher time.
Heap totals cover one release build with allocation counting enabled.

| Metric | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Release wall, ms | 118.1 | 310.3 | — |
| Debug wall, ms | 108.1 | 338.3 | — |
| Release load + parse, ms | 37.6 | 81.6 | 135.5 |
| Release resolve, ms | 3.0 | 13.0 | 12.8 |
| Release analysis + AMD64, ms | 52.2 | 176.2 | 172.4 |
| Release encode, ms | 7.3 | 26.3 | 25.2 |
| Release object writer, ms | 0.41 | 3.28 | 2.59 |
| Heap requests | 3,468 | 3,416 | 3,414 |
| Requested MiB | 81.8 | 81.9 | 81.7 |

## Fixed compiler sources

Both compilers build the same `286ee9b` compiler and standard library
sources. Medians over nine builds, **286ee9b → 8b540f2**.

| Metric | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 128.1 → 94.7 | 316.3 → 236.4 |
| Debug wall, ms | 135.2 → 104.7 | 343.6 → 266.0 |
| Release load + parse, ms | 40.5 → 30.2 | 86.3 → 67.1 |
| Release resolve, ms | 6.7 → 2.3 | 22.3 → 9.7 |
| Release analysis + AMD64, ms | 55.7 → 41.3 | 163.8 → 130.3 |
| Release encode, ms | 8.5 → 5.6 | 30.9 → 21.5 |
| Heap requests | 12,795 → 2,935 | 12,696 → 2,884 |
| Requested MiB | 105.6 → 69.7 | 105.3 → 69.2 |

Under Darling, ATL took 111.2 / 11.1 / 142.8 / 20.3 ms for the same four
release phases. It made 2,881 requests totaling 69.0 MiB. Shell startup is excluded.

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
| 32 × 64 · release | 68.6 / 1241.1 | 132.2 / 2333.1 | 48.2 / 282.3 | 5.0 / 126.0 | 11.7 / 179.4 | 5.1 / 123.6 |
| 32 × 64 · debug | 64.2 / 1187.1 | 142.7 / 1744.9 | 56.5 / 276.4 | 6.3 / 133.6 | 13.3 / 180.4 | 6.0 / 123.5 |
| 512 × 4 · release | 87.5 / 1301.8 | 161.1 / 2785.9 | 52.5 / 336.9 | 11.1 / 218.1 | 24.8 / 250.8 | 12.4 / 227.4 |
| 512 × 4 · debug | 98.2 / 1418.5 | 175.2 / 2056.8 | 58.9 / 418.7 | 13.0 / 216.9 | 29.7 / 356.4 | 11.6 / 217.9 |

Release sizes were 192 / 2,046 KiB on Windows and 196 / 2,076 KiB on Linux
for 32 files.

## Macro cost

The 32-file workload expands a constant or a multiply-add expression 2,048
times. All four variants must emit identical release objects. Median load
and parse time in ms across 15 native samples and nine under Darling.
Heap totals cover the full object build.

| Source | Windows | Linux | Darling | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain | 16.66 | 44.11 | 78.58 | 2,353 | 43.53 |
| File constant | 17.83 | 49.14 | 82.59 | 2,371 | 44.01 |
| Entry constant | 17.50 | 49.33 | 81.73 | 2,371 | 44.01 |
| Function-like | 16.52 | 45.80 | 79.71 | 2,373 | 43.75 |

## Run

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/compiler.json
```

Add `--fixture <pinned-src> --baseline <older-tool>` for a historical pair,
`--only self --samples 13` for the shorter comparisons,
`--only project --files 512 --functions 4 --samples 7` for the wide project,
or `--only macros --samples 15` for expansion. Darling supports `--only self`
and `--only macros`.
