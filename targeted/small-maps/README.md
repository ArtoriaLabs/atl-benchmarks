# Maps with few integer keys

Median ns/op.
Both hosts show **Map / SmallMap / FixedMap / Go map / Rust HashMap**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| 2 keys, insert | 92.49 → 90.55 / 32.61 → 31.86 / 11.70 → 11.23 / 9.86 / 33.84 | 214.08 → 210.11 / 99.86 → 95.77 / 40.18 → 37.64 / 36.19 / 89.44 |
| 2 keys, hit | 5.65 → 5.51 / 5.02 → 4.89 / 3.78 → 3.63 / 3.05 / 8.69 | 19.99 → 19.61 / 21.23 → 23.68 / 16.60 → 15.73 / 13.12 / 19.52 |
| 4 keys, insert | 49.19 → 49.70 / 22.35 → 21.33 / 9.64 → 9.21 / 9.19 / 40.51 | 128.24 → 124.28 / 66.61 → 65.87 / 34.37 → 30.75 / 33.20 / 107.52 |
| 4 keys, hit | 5.41 → 5.43 / 5.29 → 5.01 / 4.45 → 4.04 / 3.28 / 8.81 | 22.44 → 20.75 / 23.21 → 24.11 / 18.26 → 16.03 / 14.43 / 18.62 |
| 8 keys, insert | 55.75 → 55.87 / 16.55 → 16.41 / 9.00 → 8.45 / 9.11 / 41.68 | 135.92 → 125.35 / 55.13 → 49.88 / 31.68 → 30.07 / 31.37 / 99.35 |
| 8 keys, hit | 5.48 → 5.36 / 6.49 → 5.81 / 5.46 → 4.67 / 4.00 / 8.58 | 20.95 → 17.65 / 27.75 → 25.75 / 19.40 → 17.76 / 15.79 / 18.02 |
| 9 keys, insert | 49.64 → 48.73 / 44.79 → 43.54 / 9.08 → 8.47 / 40.51 / 37.08 | 122.00 → 112.16 / 127.72 → 114.50 / 35.18 → 31.15 / 163.26 / 93.67 |
| 9 keys, hit | 5.52 → 5.42 / 5.93 → 5.87 / 6.06 → 4.96 / 5.40 / 8.66 | 20.64 → 21.62 / 24.94 → 22.17 / 20.19 → 18.34 / 22.80 / 20.32 |
| 64 keys, insert | 31.39 → 30.69 / 32.47 → 32.38 / 28.69 → 25.52 / 53.45 / 35.53 | 83.03 → 74.84 / 86.94 → 77.62 / 85.05 → 77.69 / 224.01 / 76.71 |
| 64 keys, hit | 5.58 → 5.40 / 6.21 → 5.91 / 26.76 → 24.05 / 5.68 / 8.34 | 22.66 → 19.86 / 23.58 → 22.05 / 77.36 → 67.22 / 24.02 / 19.06 |

Build includes construction and all inserts without a size hint. Hits use
populated maps. SmallMap holds eight entries inline. FixedMap capacity is
8, 16 or 64. Go and Rust use their standard hash tables.

| Build | Windows bytes per insert |
| --- | ---: |
| 8 keys | 60.0 / 0.0 / 0.0 / 0.0 / 65.5 |
| 9 keys | 53.3 / 35.6 / 0.0 / 36.5 / 58.2 |
| 64 keys | 77.5 / 75.0 / 0.0 / 69.7 / 68.4 |

```sh
python -B atl-benchmarks/tools/collection.py small-maps --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/small-maps.json
```
