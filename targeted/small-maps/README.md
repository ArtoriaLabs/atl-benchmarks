# Maps with few integer keys

Median ns/op for **Map / SmallMap / FixedMap / Go map** using ATL `43c5da4`.
Nine native release samples and seven under Darling. Build includes
construction and all inserts without a size hint. Hits use populated maps.
SmallMap holds eight entries inline. FixedMap capacity is 8, 16 or 64.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 2 keys · insert | 98.14 / 28.09 / 10.94 / 9.66 | 232.77 / 99.63 / 38.87 / 33.81 | 236.94 / 97.22 / 39.56 / 36.70 |
| 2 keys · hit | 12.50 / 5.44 / 4.22 / 3.08 | 35.62 / 20.96 / 15.93 / 12.72 | 35.99 / 19.95 / 13.75 / 12.24 |
| 4 keys · insert | 58.25 / 18.24 / 8.87 / 9.28 | 144.11 / 66.29 / 32.48 / 28.97 | 140.54 / 63.64 / 34.33 / 31.82 |
| 4 keys · hit | 13.07 / 5.58 / 4.65 / 3.23 | 36.21 / 23.02 / 15.70 / 12.58 | 36.70 / 20.91 / 17.00 / 14.12 |
| 8 keys · insert | 64.68 / 13.77 / 8.50 / 9.07 | 167.38 / 48.47 / 34.33 / 28.18 | 141.09 / 49.34 / 34.01 / 29.26 |
| 8 keys · hit | 12.52 / 6.71 / 5.73 / 3.97 | 35.76 / 25.45 / 19.60 / 13.15 | 34.05 / 26.10 / 18.73 / 15.38 |
| 9 keys · insert | 58.43 / 53.75 / 8.64 / 38.81 | 138.09 / 141.00 / 33.55 / 158.15 | 126.72 / 137.49 / 35.50 / 169.60 |
| 9 keys · hit | 12.54 / 13.17 / 5.40 / 5.15 | 34.97 / 38.84 / 19.42 / 21.37 | 36.18 / 39.04 / 20.22 / 23.00 |
| 64 keys · insert | 42.06 / 43.14 / 27.49 / 52.59 | 107.61 / 107.13 / 84.70 / 217.51 | 93.77 / 105.83 / 94.94 / 218.71 |
| 64 keys · hit | 12.73 / 13.34 / 26.96 / 5.65 | 36.29 / 39.44 / 78.58 / 22.50 | 35.62 / 38.84 / 85.97 / 22.71 |

At eight keys, Map made six heap requests (480 B) per build. The other
three made none. SmallMap's ninth key needed three requests (320 B).
Lookups and updates allocated zero. At 64 keys a linear scan cost more
per hit than hashing on all three runs.

```sh
python -B atl-benchmarks/tools/collection.py small-maps --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/small-maps.json
```
