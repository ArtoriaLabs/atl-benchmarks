# Build and sum int64 lists

Median ns/element for **ATL / Go** using ATL `43c5da4`. Thirteen native
release samples and seven under Darling. List grows from empty. Reserved
starts with exact capacity, reuse clears a retained buffer. Inline capacity
is eight, compared with a Go array or a slice backed by that array.

| Elements · strategy | Windows | Linux | Darling | Windows B/element |
| --- | ---: | ---: | ---: | ---: |
| 8 · List | 7.59 / 10.12 | 18.36 / 46.25 | 19.86 / 57.87 | 8.0 / 15.0 |
| 8 · FixedList | 3.36 / 1.13 | 8.81 / 2.29 | 10.25 / 2.50 | 0 |
| 8 · SmallList | 6.18 / 1.16 | 22.03 / 2.14 | 23.70 / 2.56 | 0 |
| 9 · SmallList | 10.80 / 4.32 | 31.87 / 15.03 | 34.77 / 17.35 | 14.2 / 14.2 |
| 64 · List | 5.55 / 4.74 | 11.01 / 19.20 | 10.66 / 20.81 | 15.0 / 15.9 |
| 64 · reserved | 2.66 / 2.29 | 6.13 / 5.95 | 5.74 / 7.57 | 8.0 / 8.0 |
| 8,192 · List | 1.55 / 3.91 | 5.61 / 17.26 | 5.56 / 17.13 | 25.1 / 31.7 |
| 8,192 · reserved | 1.41 / 1.76 | 4.58 / 4.23 | 4.61 / 5.17 | 8.0 / 8.0 |
| 8,192 · reuse | 1.94 / 1.00 | 5.80 / 1.90 | 5.75 / 2.81 | 0 |
| 1,048,576 · List | 6.01 / 6.14 | 16.29 / 56.66 | 39.98 / 24.85 | 26.0 / 39.7 |
| 1,048,576 · reserved | 2.64 / 1.84 | 15.80 / 8.06 | 14.26 / 5.82 | 8.0 / 8.0 |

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
