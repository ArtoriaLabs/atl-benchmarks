# Build and sum int64 lists

Median ns/element for **ATL / Go**. Nine native release samples and seven
under Darling. List grows from empty, reserved starts with exact capacity,
and reuse clears a retained buffer. Inline capacity is eight, compared with
a Go array or a slice backed by that array.

| Elements · strategy | Windows | Linux | Darling | Windows B/element |
| --- | ---: | ---: | ---: | ---: |
| 8 · List | 7.58 / 10.20 | 22.72 / 54.98 | 21.85 / 62.04 | 8.0 / 15.0 |
| 8 · FixedList | 3.49 / 1.04 | 12.18 / 2.50 | 10.57 / 2.81 | 0 |
| 8 · SmallList | 6.34 / 1.10 | 26.52 / 2.29 | 26.52 / 2.29 | 0 |
| 9 · SmallList | 11.29 / 4.39 | 36.08 / 14.90 | 36.16 / 17.17 | 14.2 / 14.2 |
| 64 · List | 5.61 / 4.76 | 12.99 / 19.13 | 13.20 / 22.43 | 15.0 / 15.9 |
| 64 · reserved | 2.55 / 2.20 | 6.67 / 5.59 | 6.52 / 7.30 | 8.0 / 8.0 |
| 8,192 · List | 1.80 / 3.82 | 6.50 / 17.15 | 5.81 / 14.15 | 25.1 / 31.7 |
| 8,192 · reserved | 1.68 / 1.72 | 5.19 / 5.30 | 5.14 / 4.96 | 8.0 / 8.0 |
| 8,192 · reuse | 2.06 / 0.99 | 6.20 / 1.92 | 4.79 / 2.67 | 0 |
| 1,048,576 · List | 6.19 / 6.47 | 17.52 / 55.58 | 42.34 / 24.98 | 26.0 / 39.7 |
| 1,048,576 · reserved | 2.80 / 2.14 | 16.87 / 10.15 | 16.38 / 5.07 | 8.0 / 8.0 |

SmallList's ninth element needs one allocation. Growing a 64-element ATL
list took four allocations, down from seven with uniform 1.5× growth.
On Linux the change reduced requests at 8,192 elements from
34.0 to 25.1 B per element.

```sh
python -B atl-benchmarks/tools/collection.py lists --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/lists.json
```
