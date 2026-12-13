# Mutable maps

Median ns/op for **Map / GroupedMap / Go map**. 21 native release samples
across two runs and seven under Darling. IDs are shuffled int64s. The
12,288 paths differ from absent paths by extension. All three maps
copy new string keys.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 4 IDs · hit | 13.38 / 15.48 / 3.54 | 37.74 / 50.35 / 13.56 | 36.64 / 49.42 / 16.37 |
| 16,384 IDs · miss | 24.11 / 18.16 / 7.85 | 58.13 / 53.03 / 28.41 | 56.90 / 56.19 / 30.02 |
| 24,576 IDs · hit | 20.97 / 17.19 / 8.37 | 56.28 / 64.32 / 32.25 | 57.11 / 62.29 / 40.06 |
| 24,576 IDs · miss | 35.11 / 25.93 / 16.32 | 75.43 / 70.16 / 45.49 | 73.27 / 71.83 / 42.92 |
| 24,576 IDs · update | 24.62 / 21.76 / 9.69 | 73.34 / 74.53 / 40.53 | 77.69 / 71.45 / 41.60 |
| 24,576 IDs · replace | 143.09 / 111.57 / 45.42 | 404.87 / 373.53 / 378.85 | 373.29 / 329.45 / 343.33 |
| 24,576 IDs · scan | 0.71 / 0.71 / 6.74 | 2.93 / 2.99 / 22.53 | 3.09 / 2.95 / 24.56 |
| 24,576 IDs · scan after deleting 7/8 | 0.38 / 0.38 / 24.69 | 2.19 / 2.22 / 67.44 | 2.23 / 2.25 / 70.55 |
| 28,672 IDs · miss | 22.80 / 35.66 / 16.82 | 63.10 / 100.12 / 52.23 | 57.41 / 86.42 / 54.23 |
| 196,608 IDs · hit | 24.69 / 20.67 / 14.03 | 159.95 / 206.72 / 233.15 | 143.77 / 167.04 / 195.36 |
| Paths · grow | 135.00 / 149.14 / 105.69 | 486.88 / 524.93 / 610.22 | 467.82 / 462.19 / 564.54 |
| Paths · hit | 47.55 / 46.07 / 16.82 | 157.17 / 134.41 / 100.71 | 128.20 / 131.61 / 77.43 |
| Paths · miss | 52.62 / 42.53 / 19.80 | 131.34 / 143.08 / 68.94 | 119.97 / 121.28 / 64.38 |
| Paths · replace | 255.01 / 237.72 / 102.50 | 728.96 / 728.91 / 797.72 | 706.28 / 682.45 / 827.07 |

At 24,576 IDs both ATL indices are 75% full. At 28,672 GroupedMap reaches
87.5% and Map has doubled. A scan times one live value. Replacement removes
a key and inserts a different one, cycling through the set. Go checks
presence before deletion.

Lookups, updates and scans made no heap requests. On Windows and Linux,
reserving space for 24,576 IDs cost 26.7 / 25.3 / 24.1 B/key. Replacement cost
0.0 / 10.0 / 6.0 B/op. GroupedMap rebuilds its index when too many slots
are marked deleted.

## Short-circuit branches

Paired Map ns/op, **v0.0.3 → 8b540f2**. A probe now jumps directly
on an empty slot or a hash mismatch. Linux path hits were close, with
13 of 21 pairs faster.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 24,576 IDs · hit | 24.99 → 20.97 | 70.62 → 56.28 | 65.02 → 57.11 |
| 24,576 IDs · miss | 43.00 → 35.11 | 114.56 → 75.43 | 106.96 → 73.27 |
| Paths · hit | 53.58 → 47.55 | 158.85 → 157.17 | 148.08 → 128.20 |
| Paths · miss | 61.19 → 52.62 | 171.87 → 131.34 | 150.40 → 119.97 |

## Compiler string interning

Median ns/op for **StringTable / Go map** with the same paths. ATL stores a
shared byte buffer with stable IDs and reverse lookup. Go clones each key
and stores its ID. Build totals include growth.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Intern new | 112.58 / 102.59 | 291.46 / 648.53 | 444.35 / 584.46 |
| Hit | 48.83 / 18.33 | 135.74 / 104.90 | 135.50 / 81.46 |
| Miss | 49.15 / 21.46 | 113.97 / 85.79 | 112.50 / 71.29 |

On Windows each build made 44 ATL heap requests and about
12,367 in Go. The respective totals were 234.9 / 119.1 B/key.

```sh
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 21 --out .local-build/perf/maps.json
```
