# Maps with few integer keys

Median of nine release runs after warmup. Each cell gives **Map / SmallMap / FixedMap / Go map**.
SmallMap holds eight inline. FixedMap has room for 8, 16 or 64 entries.
Build includes creating an empty map and inserting all keys, with no size hint.
Lookups use a populated map. Both programs verify values after updates.

| Keys | Windows ns/insert | Linux ns/insert | Windows ns/hit | Linux ns/hit |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 101.72 / 30.24 / 11.40 / 9.76 | 259.92 / 107.44 / 40.80 / 37.77 | 13.55 / 5.36 / 4.32 / 3.06 | 41.89 / 23.63 / 17.25 / 12.00 |
| 4 | 60.91 / 18.88 / 9.12 / 9.18 | 167.30 / 66.97 / 33.15 / 28.06 | 14.19 / 5.81 / 4.79 / 3.21 | 43.50 / 23.66 / 17.17 / 11.76 |
| 8 | 67.05 / 14.01 / 8.58 / 9.19 | 170.85 / 47.75 / 34.21 / 26.76 | 13.31 / 7.04 / 5.86 / 4.16 | 41.76 / 26.71 / 20.47 / 14.35 |
| 9 | 60.37 / 56.83 / 9.41 / 37.97 | 157.79 / 160.67 / 34.05 / 183.63 | 13.67 / 14.39 / 6.50 / 5.14 | 45.01 / 47.24 / 20.88 / 24.01 |
| 64 | 45.82 / 46.60 / 26.46 / 57.21 | 114.02 / 121.32 / 129.50 / 244.03 | 14.12 / 14.97 / 25.82 / 5.70 | 43.50 / 49.36 / 112.14 / 21.42 |

At eight keys, Map made six heap requests (480 bytes) per build. The other
three made none. At nine keys, SmallMap made three requests (320 bytes).
All lookups and updates allocated zero. FixedMap's linear scan costs more
than hashing at 64 keys on both hosts.

Windows 11 i5-11300H and Linux VM Xeon Gold 6150, AMD64, Go 1.27.
From the language repository with a native toolchain

```
python -B atl-benchmarks/tools/collection.py small-maps --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/small-maps.json
```
