# Compiler performance

## Same ATL compiler sources

Both versions compile the compiler and standard library sources from
`286ee9b` to a native object without using the build cache. Medians of nine
measured builds, **286ee9b → current**. Wall time includes launch and output.
The allocation pass rebuilds each compiler with a counting runtime.

| Metric | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 135.4 → 108.9 | 392.8 → 325.7 |
| Debug wall, ms | 160.5 → 122.1 | 368.1 → 317.7 |
| Release load + parse, ms | 43.4 → 35.3 | 102.5 → 84.6 |
| Release resolve, ms | 9.0 → 2.6 | 27.3 → 12.1 |
| Release analysis + AMD64, ms | 56.3 → 48.1 | 208.7 → 180.7 |
| Release encode, ms | 8.5 → 6.8 | 35.6 → 30.0 |
| Heap requests | 12,795 → 2,958 | 12,696 → 2,917 |
| Requested MiB | 105.6 → 71.0 | 105.3 → 70.4 |

The macOS compiler under Darling took 156.0 / 13.2 / 209.6 / 30.6 ms for the same four
release phases. It made 2,907 requests totaling 70.4 MiB. Shell startup is excluded.

## Build an application

Median wall ms for **ATL / Go**, including process startup and linking when
needed. Both programs call all 2,048 integer functions in the same order.
Each round changes the seed in main, builds, repeats the unchanged build
twice, then checks both programs' output. The Go standard library is warm.
Go debug uses `-gcflags="-N -l"`. Nine samples at 32 files, seven at 512.

| Files × functions per file | Windows changed | Linux changed | Windows cached | Linux cached | Windows repeat | Linux repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 × 64 · release | 67.2 / 972.9 | 144.4 / 2614.4 | 50.7 / 189.9 | 5.6 / 140.1 | 12.5 / 165.4 | 5.7 / 129.4 |
| 32 × 64 · debug | 70.1 / 804.3 | 143.8 / 1650.2 | 54.6 / 173.8 | 5.8 / 131.6 | 13.4 / 171.6 | 6.2 / 128.4 |
| 512 × 4 · release | 85.0 / 1061.0 | 189.1 / 3276.2 | 51.7 / 273.3 | 11.1 / 251.1 | 25.3 / 264.9 | 11.3 / 261.4 |
| 512 × 4 · debug | 90.5 / 1000.1 | 187.3 / 2123.4 | 58.7 / 272.4 | 13.3 / 237.7 | 26.6 / 262.7 | 13.0 / 253.1 |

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
| Plain | 23.17 | 46.50 | 97.43 | 2,366 | 43.76 |
| File constant | 23.08 | 49.67 | 98.50 | 2,384 | 44.23 |
| Entry constant | 20.80 | 50.24 | 101.45 | 2,384 | 44.23 |
| Function-like | 20.10 | 48.89 | 104.83 | 2,386 | 43.98 |

## Run

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/compiler.json
```

Use `--fixture <pinned-src> --baseline <older-tool>` for the historical pair,
`--only project --files 512 --functions 4 --samples 7` for the wide project,
or `--only macros --samples 15` for expansion. Darling supports `--only self`
and `--only macros`.
