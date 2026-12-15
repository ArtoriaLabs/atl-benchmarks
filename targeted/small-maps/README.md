# Maps with few integer keys

ATL v0.0.6, median ns/op. Windows shows **Map / SmallMap / FixedMap / Go map /
Rust HashMap**. Linux uses the first four columns in the same order.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| 2 keys, insert | 92.49 / 32.61 / 11.70 / 9.76 / 35.62 | 214.08 / 99.86 / 40.18 / 37.95 |
| 2 keys, hit | 5.65 / 5.02 / 3.78 / 3.10 / 8.68 | 19.99 / 21.23 / 16.60 / 14.64 |
| 4 keys, insert | 49.19 / 22.35 / 9.64 / 9.09 / 40.62 | 128.24 / 66.61 / 34.37 / 32.40 |
| 4 keys, hit | 5.41 / 5.29 / 4.45 / 3.20 / 8.71 | 22.44 / 23.21 / 18.26 / 13.17 |
| 8 keys, insert | 55.75 / 16.55 / 9.00 / 9.01 / 40.41 | 135.92 / 55.13 / 31.68 / 28.79 |
| 8 keys, hit | 5.48 / 6.49 / 5.46 / 3.98 / 8.66 | 20.95 / 27.75 / 19.40 / 13.81 |
| 9 keys, insert | 49.64 / 44.79 / 9.08 / 37.00 / 36.45 | 122.00 / 127.72 / 35.18 / 159.19 |
| 9 keys, hit | 5.52 / 5.93 / 6.06 / 5.22 / 8.43 | 20.64 / 24.94 / 20.19 / 22.75 |
| 64 keys, insert | 31.39 / 32.47 / 28.69 / 55.48 / 35.56 | 83.03 / 86.94 / 85.05 / 263.75 |
| 64 keys, hit | 5.58 / 6.21 / 26.76 / 5.37 / 8.50 | 22.66 / 23.58 / 77.36 / 25.90 |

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
