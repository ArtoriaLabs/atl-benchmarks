# Compiler performance

## Same ATL compiler sources

Both versions compile the compiler and standard library sources from
`286ee9b` to a native object without using the build cache. Medians of nine
measured builds, **286ee9b → 72edce6**. Wall time includes launch and output.
The allocation pass rebuilds each compiler with a counting runtime.

| Metric | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 128.0 → 107.5 | 386.5 → 324.1 |
| Debug wall, ms | 129.2 → 110.2 | 386.8 → 344.6 |
| Release load + parse, ms | 40.7 → 34.3 | 101.5 → 80.4 |
| Release resolve, ms | 6.7 → 2.6 | 27.8 → 12.9 |
| Release analysis + AMD64, ms | 54.2 → 47.5 | 208.5 → 177.7 |
| Release encode, ms | 8.4 → 6.9 | 34.7 → 27.5 |
| Heap requests | 12,795 → 2,962 | 12,696 → 2,921 |
| Requested MiB | 105.6 → 71.1 | 105.3 → 70.5 |

The macOS compiler under Darling took 178.3 / 14.1 / 231.1 / 31.2 ms for the same four
release phases. It made 2,911 requests totaling 70.5 MiB. Shell startup is excluded.

## Build an application

Median wall ms for **ATL / Go**, including process startup and linking when
needed. Both programs call all 2,048 integer functions in the same order.
Each round changes the seed in main, builds, repeats the unchanged build
twice, then checks both programs' output. The Go standard library is warm.
Go debug uses `-gcflags="-N -l"`. Nine samples at 32 files, seven at 512.

| Files × functions per file | Windows changed | Linux changed | Windows cached | Linux cached | Windows repeat | Linux repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 × 64 · release | 65.6 / 1124.7 | 151.6 / 2595.2 | 44.5 / 226.3 | 5.6 / 127.2 | 12.6 / 175.7 | 6.8 / 132.5 |
| 32 × 64 · debug | 72.1 / 1175.3 | 155.5 / 1764.0 | 60.6 / 249.4 | 5.9 / 138.3 | 13.4 / 171.5 | 6.3 / 137.6 |
| 512 × 4 · release | 97.0 / 1258.4 | 177.2 / 3151.6 | 51.0 / 338.6 | 11.0 / 253.0 | 24.4 / 277.7 | 14.1 / 276.3 |
| 512 × 4 · debug | 103.1 / 1370.8 | 183.5 / 2213.3 | 67.8 / 369.4 | 12.8 / 265.3 | 32.7 / 277.7 | 12.2 / 252.4 |

On Windows, reading the just-written cached executable accounted for most
of the first-hit delay. Release sizes for 32 files were 192 / 2,046 KiB on
Windows and 196 / 2,076 KiB on Linux.

## Macro cost

The 32-file workload expands a constant or a multiply-add expression 2,048
times. All four variants must emit identical release objects. Median load
and parse time in ms across 15 native samples and nine under Darling.
Heap totals cover the full object build.

| Source | Windows | Linux | Darling | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain | 16.47 | 51.33 | 99.20 | 2,366 | 43.76 |
| File constant | 17.59 | 63.23 | 99.82 | 2,384 | 44.23 |
| Entry constant | 17.55 | 54.75 | 98.13 | 2,384 | 44.23 |
| Function-like | 17.80 | 57.77 | 90.91 | 2,386 | 43.98 |

## Run

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/compiler.json
```

Use `--fixture <pinned-src> --baseline <older-tool>` for the historical pair,
`--only project --files 512 --functions 4 --samples 7` for the wide project,
or `--only macros --samples 15` for expansion. Darling supports `--only self`
and `--only macros`.
