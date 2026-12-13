# Compiler performance

## Same ATL compiler sources

Both versions compile the compiler and standard library sources from
`286ee9b` to a native object without using the build cache. Medians of nine
measured builds, **286ee9b → v0.0.2**. Wall time includes launch and output.
The allocation pass rebuilds each compiler with a counting runtime.

| Metric | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 133.6 → 120.8 | 410.6 → 339.2 |
| Debug wall, ms | 137.2 → 124.1 | 408.5 → 350.4 |
| Release load + parse, ms | 41.2 → 36.9 | 105.4 → 80.9 |
| Release resolve, ms | 7.3 → 2.6 | 26.8 → 12.3 |
| Release analysis + AMD64, ms | 58.2 → 56.9 | 214.6 → 191.4 |
| Release encode, ms | 8.3 → 6.9 | 36.7 → 29.3 |
| Heap requests | 12,795 → 2,962 | 12,696 → 2,921 |
| Requested MiB | 105.6 → 71.1 | 105.3 → 70.5 |

The macOS compiler under Darling took 133.2 / 12.4 / 205.6 / 28.7 ms for the same four
release phases. It made 2,911 requests totaling 70.5 MiB. Shell startup is excluded.

## Build an application

Median wall ms for **ATL / Go**, including process startup and linking when
needed. Both programs call all 2,048 integer functions in the same order.
Each round changes the seed in main, builds, repeats the unchanged build
twice, then checks both programs' output. The Go standard library is warm.
Go debug uses `-gcflags="-N -l"`. Nine samples at 32 files, seven at 512.

| Files × functions per file | Windows changed | Linux changed | Windows cached | Linux cached | Windows repeat | Linux repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 × 64 · release | 68.1 / 1037.0 | 172.9 / 3092.0 | 51.3 / 179.0 | 7.1 / 191.5 | 11.0 / 175.9 | 6.3 / 149.4 |
| 32 × 64 · debug | 60.5 / 799.3 | 165.8 / 1945.6 | 46.7 / 163.8 | 6.9 / 152.3 | 12.5 / 164.3 | 7.3 / 189.2 |
| 512 × 4 · release | 86.7 / 1069.8 | 193.4 / 3457.1 | 52.1 / 257.0 | 13.3 / 283.2 | 24.6 / 249.2 | 11.5 / 343.4 |
| 512 × 4 · debug | 92.1 / 945.2 | 189.7 / 2196.1 | 54.2 / 260.6 | 12.8 / 255.1 | 26.7 / 246.2 | 12.4 / 233.5 |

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
| Plain | 17.84 | 52.81 | 96.67 | 2,366 | 43.76 |
| File constant | 19.68 | 60.79 | 106.21 | 2,384 | 44.23 |
| Entry constant | 21.44 | 57.19 | 101.69 | 2,384 | 44.23 |
| Function-like | 19.16 | 58.73 | 100.33 | 2,386 | 43.98 |

## Run

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/compiler.json
```

Use `--fixture <pinned-src> --baseline <older-tool>` for the historical pair,
`--only project --files 512 --functions 4 --samples 7` for the wide project,
or `--only macros --samples 15` for expansion. Darling supports `--only self`
and `--only macros`.
