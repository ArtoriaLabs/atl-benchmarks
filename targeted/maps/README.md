# Mutable maps

Median ns/op for **Map / GroupedMap / Go map**. Nine native release samples
and seven under Darling. IDs are shuffled int64s. The 12,288 paths differ
from absent paths by extension. All three maps copy new string keys.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 4 IDs · hit | 13.75 / 14.63 / 3.59 | 43.05 / 50.87 / 13.18 | 42.62 / 50.74 / 15.07 |
| 16,384 IDs · miss | 27.21 / 18.21 / 7.86 | 66.89 / 59.98 / 28.31 | 70.90 / 54.39 / 31.46 |
| 24,576 IDs · hit | 24.38 / 17.12 / 8.51 | 66.06 / 59.56 / 35.70 | 67.70 / 58.45 / 42.28 |
| 24,576 IDs · miss | 41.05 / 25.28 / 16.81 | 111.32 / 75.18 / 44.86 | 113.42 / 75.05 / 43.43 |
| 24,576 IDs · update | 28.38 / 21.66 / 9.91 | 105.98 / 81.91 / 45.65 | 107.90 / 87.22 / 44.44 |
| 24,576 IDs · replace | 180.62 / 114.79 / 46.08 | 519.00 / 429.68 / 445.24 | 565.84 / 432.80 / 378.27 |
| 24,576 IDs · scan | 0.79 / 0.71 / 6.79 | 2.81 / 2.98 / 22.31 | 2.92 / 3.51 / 24.15 |
| 24,576 IDs · scan after deleting 7/8 | 0.39 / 0.35 / 24.65 | 2.14 / 2.16 / 76.15 | 2.17 / 2.15 / 70.44 |
| 28,672 IDs · miss | 25.62 / 35.42 / 16.77 | 79.57 / 107.51 / 46.16 | 71.28 / 104.92 / 56.48 |
| 196,608 IDs · hit | 28.48 / 19.72 / 12.94 | 182.62 / 211.34 / 225.75 | 189.88 / 201.21 / 220.65 |
| Paths · grow | 141.18 / 150.82 / 104.26 | 480.05 / 549.94 / 637.13 | 457.15 / 543.53 / 758.50 |
| Paths · hit | 52.71 / 48.24 / 16.38 | 181.85 / 148.66 / 89.49 | 179.88 / 146.28 / 112.81 |
| Paths · miss | 60.33 / 43.54 / 19.42 | 145.30 / 138.82 / 69.20 | 144.35 / 143.10 / 90.51 |
| Paths · replace | 282.39 / 243.45 / 98.86 | 737.92 / 755.66 / 742.50 | 766.78 / 820.46 / 797.90 |

At 24,576 IDs both ATL indices are 75% full. At 28,672 GroupedMap reaches
87.5% and Map has doubled. A scan times one live value. Replacement removes
a key and inserts a different one, cycling through the set. Go checks
presence before deletion.

Lookups, updates and scans allocated zero. Reserving 24,576 IDs cost
26.7 / 25.3 / 24.1 B/key on Windows and 26.7 / 25.3 / 24.1 on Linux. Replacement cost
0.0 / 10.0 / 6.0 B/op on Windows and 0.0 / 10.0 / 6.0 on Linux. GroupedMap rebuilds
its index when too many slots are marked deleted.

## Compiler string interning

Median ns/op for **StringTable / Go map** with the same paths. ATL stores a
shared byte buffer with stable IDs and reverse lookup. Go clones each key
and stores its ID. Build totals include growth.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Intern new | 119.84 / 104.52 | 334.92 / 658.08 | 412.76 / 543.46 |
| Hit | 54.96 / 17.32 | 148.77 / 99.95 | 164.77 / 104.93 |
| Miss | 57.52 / 20.08 | 163.67 / 81.34 | 162.66 / 93.60 |

On Windows each build made 44 ATL heap requests and about
12,367 in Go. The respective totals were 234.9 / 119.1 B/key. Compared
with ATL 286ee9b, path hits in Map went from 116.75 to 52.71 ns on Windows
and 263.15 to 181.85 ns on Linux.

```sh
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/maps.json
```
