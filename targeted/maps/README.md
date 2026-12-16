# Mutable maps

Median ns/op.
Both hosts show **Map / GroupedMap / FlatMap / Go map / Rust HashMap**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Random IDs, reserved insert | 24.90 → 24.79 / 31.44 → 29.80 / 22.59 → 21.56 / 20.51 / 12.90 | 107.04 → 110.64 / 104.26 → 100.61 / 85.33 → 86.54 / 57.76 / 26.86 |
| Random IDs, grow | 44.83 → 49.30 / 45.74 → 45.58 / 48.81 → 45.20 / 46.40 / 41.22 | 153.63 → 158.44 / 152.74 → 150.47 / 129.99 → 111.67 / 196.37 / 71.50 |
| Random IDs, hit | 15.90 → 16.18 / 11.78 → 11.79 / 10.33 → 9.92 / 8.68 / 8.78 | 38.92 → 39.46 / 30.32 → 29.46 / 32.75 → 28.88 / 31.13 / 25.40 |
| Random IDs, miss | 29.13 → 30.58 / 18.88 → 18.82 / 10.19 → 9.34 / 16.68 / 10.16 | 62.23 → 62.31 / 41.85 → 39.55 / 28.90 → 26.94 / 43.37 / 22.18 |
| Random IDs, update | 17.45 → 17.22 / 15.73 → 15.81 / 11.96 → 11.29 / 10.28 / 9.70 | 49.80 → 45.68 / 50.48 → 45.29 / 42.63 → 36.24 / 35.78 / 37.80 |
| Random IDs, iterate | 0.36 → 0.36 / 0.36 → 0.36 / 2.87 → 2.26 / 6.77 / 1.22 | 1.22 → 0.87 / 1.69 → 0.99 / 4.59 → 5.06 / 24.09 / 2.69 |
| Random IDs, remove and insert | 132.79 → 132.17 / 101.36 → 97.78 / 45.12 → 44.07 / 48.37 / 28.42 | 378.78 → 322.12 / 313.04 → 253.04 / 132.15 → 114.19 / 301.93 / 108.12 |
| Random IDs, sparse scan | 0.36 → 0.37 / 0.36 → 0.36 / 8.87 → 3.21 / 24.82 / 2.51 | 1.01 → 1.26 / 1.37 → 0.77 / 16.41 → 7.87 / 68.93 / 9.87 |
| Shuffled IDs, hit | 6.61 → 6.76 / 10.49 → 10.61 / 9.15 → 8.91 / 8.47 / 9.45 | 22.74 → 20.57 / 27.67 → 25.85 / 29.30 → 25.91 / 33.35 / 28.14 |
| Shuffled IDs, miss | 18.13 → 18.48 / 10.01 → 9.77 / 6.81 → 6.49 / 17.31 / 10.60 | 44.02 → 38.66 / 24.40 → 25.79 / 21.18 → 21.19 / 45.74 / 22.38 |
| Shuffled IDs, remove and insert | 82.31 → 80.92 / 95.23 → 89.69 / 43.72 → 42.91 / 47.13 / 31.68 | 230.44 → 212.38 / 243.56 → 232.35 / 121.43 → 112.56 / 280.68 / 113.58 |
| Near-full IDs, hit | 7.51 → 7.45 / 11.24 → 11.55 / 10.25 → 9.94 / 8.73 / 9.39 | 26.66 → 24.28 / 27.55 → 26.10 / 33.41 → 29.41 / 36.48 / 26.88 |
| Near-full IDs, remove and insert | 46.92 → 46.10 / 60.27 → 60.33 / 80.30 → 79.89 / 48.84 / 30.26 | 191.23 → 161.85 / 223.34 → 170.74 / 229.48 → 188.17 / 281.75 / 113.49 |
| Large IDs, hit | 20.70 → 20.54 / 12.47 → 13.16 / 18.81 → 15.04 / 15.57 / 15.07 | 111.25 → 81.90 / 127.02 → 87.28 / 162.76 → 110.40 / 153.61 / 102.26 |
| Large IDs, remove and insert | 111.66 → 111.91 / 96.63 → 94.90 / 55.29 → 38.87 / 129.05 / 78.33 | 556.13 → 441.53 / 593.18 → 470.43 / 287.29 → 243.44 / 635.42 / 295.12 |
| Paths, reserved insert | 122.89 → 132.43 / 125.16 → 121.51 / 123.36 → 110.02 / 61.20 / 111.03 | 446.68 → 403.87 / 456.04 → 367.53 / 528.45 → 431.01 / 332.17 / 375.51 |
| Paths, hit | 47.62 → 43.28 / 39.84 → 40.56 / 40.92 → 38.40 / 18.11 / 23.17 | 133.56 → 121.67 / 126.81 → 97.19 / 161.63 → 137.37 / 66.52 / 96.87 |
| Paths, miss | 47.82 → 47.78 / 36.01 → 35.64 / 27.80 → 26.82 / 19.94 / 19.49 | 119.02 → 97.64 / 114.54 → 85.20 / 88.76 → 78.55 / 66.89 / 49.78 |
| Paths, update | 47.34 → 45.03 / 48.41 → 46.23 / 42.00 → 38.84 / 17.94 / 24.86 | 149.91 → 140.11 / 152.67 → 119.35 / 173.37 → 157.59 / 65.48 / 91.50 |
| Paths, remove and insert | 281.70 → 252.47 / 234.16 → 260.80 / 146.11 → 134.82 / 105.32 / 119.93 | 735.99 → 665.78 / 733.56 → 584.19 / 548.05 → 459.77 / 690.79 / 432.18 |

Random uses 24,576 full-width 64-bit keys. Shuffled uses 24,576 fixed-stride IDs.
Near-full uses 28,672 IDs, large uses 196,608. The 12,288 paths differ from
absent paths by extension. All implementations copy new string keys.
Churn removes one key and inserts another. Sparse scans follow removal of
seven eighths of the entries. Scans report time per live element.

## Allocation

Four builds per insert case. Churn rotates between two key sets eight times.
Heap requests are totals over those batches, bytes are per operation.

| Windows | Heap requests | Bytes per operation |
| --- | ---: | ---: |
| Random, reserve | 12 / 12 / 12 / 260 / 4 | 26.7 / 25.3 / 23.0 / 24.1 / 22.7 |
| Random, grow | 156 / 156 / 144 / 576 / 56 | 53.3 / 50.7 / 46.0 / 48.1 / 45.3 |
| Random, churn | 0 / 13 / 0 / 129 / 1 | 0.0 / 10.8 / 0.0 / 6.0 / 5.7 |
| Paths, reserve | 49,164 / 49,164 / 49,164 / 49,284 / 49,156 | 74.8 / 74.8 / 73.8 / 83.6 / 84.1 |
| Paths, churn | 98,304 / 98,316 / 98,304 / 98,369 / 98,305 | 40.1 / 50.1 / 40.1 / 56.9 / 51.1 |

FlatMap stores values in hash slots. Per-group displacement counts let
removal free slots without rebuilding the table. Map and GroupedMap store
dense rows for cheaper scans.

## Compiler string interning

Median ns/op for **StringTable / Go map / Rust HashMap**.
ATL uses a shared byte buffer and stable IDs with reverse lookup. Go and Rust copy the keys and store the IDs.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Intern new | 109.98 → 106.44 / 105.79 / 142.93 | 311.41 → 272.59 / 496.56 / 411.82 |
| Hit | 42.23 → 39.67 / 18.77 / 22.87 | 118.82 → 108.71 / 84.15 / 83.36 |
| Miss | 45.73 → 44.09 / 21.04 / 19.75 | 104.20 → 102.60 / 70.29 / 44.33 |

```sh
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/maps.json
```
