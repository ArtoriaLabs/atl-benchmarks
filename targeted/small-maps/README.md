# Maps with few integer keys

Median ns/op for **Map / SmallMap / FixedMap / Go map**.
Nine native release samples and seven under Darling. Build includes
construction and all inserts without a size hint. Hits use populated maps.
SmallMap holds eight entries inline. FixedMap capacity is 8, 16 or 64.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 2 keys · insert | 110.81 / 30.14 / 11.55 / 10.56 | 270.22 / 108.23 / 46.17 / 37.02 | 271.42 / 117.86 / 40.26 / 35.06 |
| 2 keys · hit | 14.52 / 5.41 / 3.99 / 3.41 | 41.68 / 23.53 / 20.76 / 13.16 | 42.92 / 25.69 / 19.27 / 13.19 |
| 4 keys · insert | 63.31 / 19.60 / 8.95 / 9.88 | 159.02 / 70.03 / 35.88 / 33.95 | 189.05 / 70.15 / 35.96 / 36.97 |
| 4 keys · hit | 15.47 / 5.56 / 4.69 / 3.51 | 42.80 / 24.03 / 20.96 / 12.83 | 46.88 / 25.24 / 23.10 / 15.93 |
| 8 keys · insert | 69.88 / 14.40 / 8.47 / 9.36 | 162.82 / 50.58 / 38.07 / 29.79 | 171.19 / 52.74 / 40.13 / 30.46 |
| 8 keys · hit | 14.27 / 6.65 / 5.87 / 4.02 | 43.47 / 27.85 / 27.69 / 16.29 | 45.28 / 26.36 / 29.16 / 16.15 |
| 9 keys · insert | 65.08 / 63.12 / 9.65 / 41.38 | 151.65 / 167.34 / 34.79 / 168.22 | 162.08 / 158.64 / 33.95 / 176.92 |
| 9 keys · hit | 14.62 / 14.86 / 6.46 / 5.43 | 42.03 / 48.18 / 23.35 / 22.66 | 45.72 / 48.00 / 24.04 / 22.81 |
| 64 keys · insert | 47.43 / 48.40 / 26.57 / 60.08 | 123.33 / 137.29 / 90.61 / 271.86 | 128.10 / 136.56 / 89.09 / 239.38 |
| 64 keys · hit | 14.34 / 14.63 / 25.36 / 5.66 | 44.68 / 50.21 / 74.41 / 24.32 | 47.71 / 49.14 / 77.10 / 22.22 |

At eight keys, Map made six heap requests (480 B) per build. The other
three made none. SmallMap's ninth key needed three requests (320 B).
Lookups and updates allocated zero. At 64 keys a linear scan cost more
per hit than hashing on all three runs.

```sh
python -B atl-benchmarks/tools/collection.py small-maps --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/small-maps.json
```
