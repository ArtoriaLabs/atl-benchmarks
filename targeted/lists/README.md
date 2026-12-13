# Build and sum int64 lists

Nine release medians after warmup. Each cell gives **early ATL / current ATL / Go**.
The early inline-storage build used 1.5× growth throughout and an 8 KiB Unix
allocation cutoff. Current ATL doubles below 4 KiB and reuses Unix blocks
through 128 KiB. Windows uses the process heap throughout.

| Elements · strategy | Windows ns/element | Linux ns/element | Bytes/element |
| --- | ---: | ---: | ---: |
| 8 · List | 7.75 / 7.87 / 10.57 | 21.89 / 21.26 / 49.22 | 8.0 / 8.0 / 15.0 |
| 8 · FixedList | 4.44 / 3.54 / 1.02 | 15.97 / 10.35 / 2.44 | 0 / 0 / 0 |
| 8 · SmallList | 11.65 / 6.62 / 0.84 | 33.25 / 25.72 / 2.31 | 0 / 0 / 0 |
| 9 · SmallList | 15.86 / 11.50 / 4.52 | 42.97 / 39.17 / 17.09 | 14.2 / 14.2 / 14.2 |
| 64 · List | 9.73 / 5.85 / 5.04 | 15.51 / 14.13 / 19.95 | 31.9 / 15.0 / 15.9 |
| 64 · reserved | 2.94 / 2.50 / 2.52 | 6.60 / 7.02 / 6.59 | 8.0 / 8.0 / 8.0 |
| 8,192 · List | 1.97 / 1.91 / 3.90 | 24.61 / 6.60 / 18.43 | 34.0 / 25.1 / 31.7 |
| 8,192 · reserved | 1.79 / 1.79 / 1.70 | 16.04 / 5.18 / 5.42 | 8.0 / 8.0 / 8.0 |
| 8,192 · reuse | 2.46 / 2.55 / 1.01 | 8.54 / 7.56 / 2.47 | 0 / 0 / 0 |
| 1,048,576 · List | 7.78 / 6.37 / 6.92 | 15.44 / 16.69 / 54.74 | 34.5 / 26.0 / 39.7 |
| 1,048,576 · reserved | 2.95 / 2.92 / 2.00 | 14.38 / 15.97 / 9.77 | 8.0 / 8.0 / 8.0 |

List starts empty. Reserved starts with the exact size. Reuse clears the same
buffer. Inline capacity is eight, compared with a Go array or slice backed by
that array. SmallList's ninth element needs one allocation. At 64 elements
List went from seven requests to four. Go made about seven.

Bytes include each new size requested during growth, measured separately from
timing. Go uses the runtime's allocation counters, which include size rounding.
Windows 11 i5-11300H and Linux VM Xeon Gold 6150, AMD64, Go 1.27.

```
python -B atl-benchmarks/tools/collection.py lists --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/lists.json
```
