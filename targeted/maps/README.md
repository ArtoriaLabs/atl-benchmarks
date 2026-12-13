# Mutable maps

Median ns/op for **Map / GroupedMap / Go map** using ATL `43c5da4`.
Thirteen native release samples and seven under Darling. IDs are shuffled
int64s. The 12,288 paths differ from absent paths by extension. All three
maps copy new string keys.

| Operation | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 4 IDs · hit | 12.66 / 14.98 / 3.56 | 36.72 / 47.57 / 13.14 | 35.66 / 51.30 / 17.91 |
| 16,384 IDs · miss | 23.75 / 17.82 / 7.82 | 62.18 / 51.73 / 27.96 | 58.38 / 54.58 / 27.92 |
| 24,576 IDs · hit | 20.72 / 17.04 / 8.45 | 58.12 / 53.93 / 33.15 | 57.61 / 54.54 / 30.22 |
| 24,576 IDs · miss | 33.71 / 24.96 / 16.72 | 86.20 / 65.41 / 42.82 | 84.47 / 68.99 / 41.77 |
| 24,576 IDs · update | 24.30 / 22.09 / 9.74 | 75.13 / 74.85 / 42.02 | 70.32 / 78.30 / 37.44 |
| 24,576 IDs · replace | 140.48 / 108.06 / 45.61 | 444.37 / 338.31 / 284.58 | 383.42 / 349.34 / 272.34 |
| 24,576 IDs · scan | 0.71 / 0.71 / 6.69 | 2.75 / 2.84 / 21.63 | 2.78 / 2.67 / 20.64 |
| 24,576 IDs · scan after deleting 7/8 | 0.39 / 0.35 / 24.64 | 2.32 / 2.18 / 63.50 | 2.18 / 2.27 / 66.60 |
| 28,672 IDs · miss | 22.28 / 35.08 / 18.29 | 63.02 / 85.54 / 46.54 | 62.05 / 87.67 / 47.60 |
| 196,608 IDs · hit | 24.28 / 19.75 / 12.85 | 122.25 / 152.25 / 166.52 | 111.52 / 164.61 / 148.01 |
| Paths · grow | 134.97 / 148.28 / 108.91 | 416.42 / 476.96 / 491.69 | 426.55 / 455.72 / 563.14 |
| Paths · hit | 47.91 / 45.47 / 16.81 | 141.77 / 130.50 / 78.61 | 141.32 / 120.56 / 83.14 |
| Paths · miss | 53.32 / 42.82 / 19.98 | 131.31 / 108.28 / 62.09 | 120.08 / 114.45 / 77.09 |
| Paths · replace | 258.95 / 238.79 / 103.38 | 631.36 / 616.03 / 656.57 | 639.95 / 663.54 / 727.00 |

At 24,576 IDs both ATL indices are 75% full. At 28,672 GroupedMap reaches
87.5% and Map has doubled. A scan times one live value. Replacement removes
a key and inserts a different one, cycling through the set. Go checks
presence before deletion.

Lookups, updates and scans made no heap requests. Reserving
24,576 IDs cost 26.7 / 25.3 / 24.1 B/key. Replacement cost
0.0 / 10.0 / 6.0 B/op. GroupedMap rebuilds its index when too many slots
are marked deleted.

## GroupedMap reads

Median ns/op over 13 alternating samples, `9787d73` → `e513252`.
The old lookup searched for an insertion slot on misses and returned the group, lane and
row. Reads now return just the row ID and skip tracking deleted slots.
Both paths made zero heap requests.

| Lookup | Windows ATL | Linux ATL | Windows Go | Linux Go |
| --- | ---: | ---: | ---: | ---: |
| 4 IDs · hit | 15.16 → 11.24 | 47.84 → 33.94 | 3.71 | 12.73 |
| 16,384 IDs · miss | 17.69 → 12.36 | 50.14 → 36.86 | 8.35 | 27.62 |
| 24,576 IDs · hit | 17.31 → 14.61 | 58.16 → 43.38 | 10.33 | 33.41 |
| 24,576 IDs · miss | 25.94 → 21.72 | 66.78 → 55.64 | 17.42 | 42.97 |
| 28,672 IDs · miss | 36.40 → 34.85 | 90.04 → 82.16 | 17.42 | 46.48 |
| 196,608 IDs · hit | 21.26 → 16.07 | 188.75 → 150.53 | 13.47 | 187.29 |
| Paths · hit | 46.51 → 43.23 | 127.17 → 130.48 | 18.78 | 85.02 |
| Paths · miss | 43.46 → 37.85 | 107.81 → 104.58 | 21.28 | 65.14 |

String hit times on Linux differed by less than the median absolute
deviation (10–13 ns). A separate linear map experiment slowed 196,608-ID
hits on Linux from 136 to 164 ns, so Map keeps its original probe.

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
| Intern new | 111.37 / 106.95 | 287.15 / 576.08 | 402.35 / 534.18 |
| Hit | 49.18 / 17.30 | 141.59 / 80.63 | 136.08 / 79.20 |
| Miss | 49.94 / 21.12 | 124.64 / 67.57 | 115.94 / 69.26 |

On Windows each build made 44 ATL heap requests and about
12,367 in Go. The respective totals were 234.9 / 119.1 B/key.

```sh
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 13 --out .local-build/perf/maps.json
```
