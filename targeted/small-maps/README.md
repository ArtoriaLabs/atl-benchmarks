# Maps with few integer keys

Median ns/op.
Both hosts show **Map / SmallMap / FixedMap / Go map / Rust HashMap**.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| 2 keys, insert | 90.55 → 86.25 / 31.86 → 31.08 / 11.23 → 11.21 / 10.11 / 38.28 | 210.11 → 206.98 / 95.77 → 92.94 / 37.64 → 39.24 / 38.51 / 94.55 |
| 2 keys, hit | 5.51 → 5.45 / 4.89 → 4.80 / 3.63 → 3.53 / 3.06 / 8.68 | 19.61 → 21.87 / 23.68 → 22.84 / 15.73 → 15.03 / 12.72 / 22.14 |
| 4 keys, insert | 49.70 → 49.16 / 21.33 → 20.44 / 9.21 → 8.76 / 9.32 / 41.74 | 124.28 → 125.77 / 65.87 → 60.13 / 30.75 → 33.14 / 30.43 / 105.63 |
| 4 keys, hit | 5.43 → 5.32 / 5.01 → 4.96 / 4.04 → 3.94 / 3.34 / 8.78 | 20.75 → 20.68 / 24.11 → 21.93 / 16.03 → 15.44 / 12.96 / 20.20 |
| 8 keys, insert | 55.87 → 53.22 / 16.41 → 15.84 / 8.45 → 8.39 / 9.01 / 44.50 | 125.35 → 119.09 / 49.88 → 48.18 / 30.07 → 32.35 / 31.33 / 100.96 |
| 8 keys, hit | 5.36 → 5.28 / 5.81 → 5.59 / 4.67 → 4.67 / 3.93 / 8.26 | 17.65 → 19.81 / 25.75 → 23.44 / 17.76 → 17.34 / 14.23 / 17.68 |
| 9 keys, insert | 48.73 → 46.98 / 43.54 → 41.90 / 8.47 → 8.48 / 41.73 / 39.11 | 112.16 → 113.46 / 114.50 → 115.73 / 31.15 → 29.74 / 163.05 / 91.64 |
| 9 keys, hit | 5.42 → 5.27 / 5.87 → 5.88 / 4.96 → 5.58 / 5.81 / 8.55 | 21.62 → 20.08 / 22.17 → 20.79 / 18.34 → 18.77 / 23.35 / 16.61 |
| 64 keys, insert | 30.69 → 30.04 / 32.38 → 31.88 / 25.52 → 26.38 / 57.22 / 34.98 | 74.84 → 69.66 / 77.62 → 75.55 / 77.69 → 76.96 / 225.41 / 76.78 |
| 64 keys, hit | 5.40 → 5.31 / 5.91 → 6.16 / 24.05 → 24.02 / 5.81 / 8.19 | 19.86 → 20.09 / 22.05 → 20.43 / 67.22 → 61.96 / 22.12 / 17.35 |

Build includes construction and all inserts without a size hint. Hits use
populated maps. SmallMap holds eight entries inline. FixedMap capacity is
8, 16 or 64. Go and Rust use their standard hash tables.

| Build | Windows bytes per insert |
| --- | ---: |
| 8 keys | 60.0 / 0.0 / 0.0 / 0.0 / 65.5 |
| 9 keys | 53.3 / 35.6 / 0.0 / 36.5 / 58.2 |
| 64 keys | 77.5 / 75.0 / 0.0 / 69.6 / 68.4 |

```sh
python -B atl-benchmarks/tools/collection.py small-maps --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/small-maps.json
```
