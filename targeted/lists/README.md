# Build and sum int64 lists

Median ns/element for **ATL / Go** using ATL `8b540f2`. Thirteen native
release samples and seven under Darling. List grows from empty. Reserved
starts with exact capacity, reuse clears a retained buffer. Inline capacity
is eight, compared with a Go array or a slice backed by that array.

| Elements · strategy | Windows | Linux | Darling | Windows B/element |
| --- | ---: | ---: | ---: | ---: |
| 8 · List | 7.68 / 10.54 | 18.76 / 61.36 | 19.90 / 59.10 | 8.0 / 15.0 |
| 8 · FixedList | 3.32 / 1.08 | 10.46 / 2.53 | 10.82 / 2.45 | 0 |
| 8 · SmallList | 6.33 / 1.13 | 24.59 / 2.92 | 22.71 / 2.46 | 0 |
| 9 · SmallList | 10.85 / 4.64 | 38.80 / 22.03 | 34.59 / 20.88 | 14.2 / 14.2 |
| 64 · List | 5.51 / 4.86 | 11.40 / 23.40 | 12.87 / 23.55 | 15.0 / 15.9 |
| 64 · reserved | 2.69 / 2.34 | 6.23 / 9.87 | 6.56 / 9.93 | 8.0 / 8.0 |
| 8,192 · List | 1.55 / 3.84 | 5.83 / 23.12 | 6.19 / 17.83 | 25.1 / 31.7 |
| 8,192 · reserved | 1.42 / 1.81 | 4.96 / 6.48 | 5.28 / 5.76 | 8.0 / 8.0 |
| 8,192 · reuse | 1.91 / 0.99 | 5.52 / 2.23 | 5.64 / 2.97 | 0 |
| 1,048,576 · List | 6.19 / 6.41 | 16.88 / 67.63 | 43.69 / 24.33 | 26.0 / 39.7 |
| 1,048,576 · reserved | 2.67 / 2.12 | 16.98 / 10.74 | 16.42 / 6.42 | 8.0 / 8.0 |

SmallList allocates once at element nine. List grows to 64 elements in four
allocations. At 8,192 elements, direct `?` propagation reduced append time
for growing and reserved lists. Reuse slowed down on Linux. Allocation
counts stayed the same. Paired ns/element for `72edce6 → 1892bd1` follow.

| Strategy | Windows | Linux |
| --- | ---: | ---: |
| Grow | 1.80 → 1.52 | 6.70 → 5.99 |
| Reserve | 1.68 → 1.44 | 5.40 → 4.95 |
| Reuse | 2.12 → 1.94 | 4.88 → 5.53 |

```sh
python -B atl-benchmarks/tools/collection.py lists --atl .local-build/toolchain/atl --samples 13 --out .local-build/perf/lists.json
```
