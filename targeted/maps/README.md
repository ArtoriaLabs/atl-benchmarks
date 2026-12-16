# Mutable maps

Median ns/op.
Both hosts show **Map / GroupedMap / FlatMap / Go map / Rust HashMap**.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Random IDs, reserved insert | 24.79 → 25.96 / 29.80 → 31.47 / 21.56 → 22.29 / 18.48 / 14.00 | 110.64 → 99.54 / 100.61 → 110.84 / 86.54 → 84.97 / 64.50 / 27.66 |
| Random IDs, grow | 49.30 → 46.09 / 45.58 → 49.83 / 45.20 → 45.91 / 51.91 / 40.08 | 158.44 → 161.02 / 150.47 → 143.86 / 111.67 → 107.79 / 220.81 / 73.94 |
| Random IDs, hit | 16.18 → 16.44 / 11.79 → 12.20 / 9.92 → 9.48 / 8.44 / 9.44 | 39.46 → 38.06 / 29.46 → 33.49 / 28.88 → 30.56 / 30.53 / 26.44 |
| Random IDs, miss | 30.58 → 30.46 / 18.82 → 19.52 / 9.34 → 9.50 / 17.06 / 10.26 | 62.31 → 67.02 / 39.55 → 45.88 / 26.94 → 25.50 / 44.07 / 24.41 |
| Random IDs, update | 17.22 → 17.79 / 15.81 → 16.04 / 11.29 → 11.36 / 9.93 / 10.00 | 45.68 → 48.02 / 45.29 → 51.17 / 36.24 → 48.02 / 38.61 / 31.69 |
| Random IDs, iterate | 0.36 → 0.36 / 0.36 → 0.36 / 2.26 → 2.30 / 7.05 / 1.25 | 0.87 → 0.62 / 0.99 → 1.01 / 5.06 → 3.87 / 22.11 / 2.33 |
| Random IDs, remove and insert | 132.17 → 131.83 / 97.78 → 102.53 / 44.07 → 44.92 / 48.67 / 28.39 | 322.12 → 338.29 / 253.04 → 271.17 / 114.19 → 126.90 / 289.47 / 109.24 |
| Random IDs, sparse scan | 0.37 → 0.36 / 0.36 → 0.36 / 3.21 → 3.64 / 25.33 / 2.56 | 1.26 → 0.93 / 0.77 → 0.77 / 7.87 → 9.26 / 62.01 / 9.80 |
| Shuffled IDs, hit | 6.76 → 7.11 / 10.61 → 10.78 / 8.91 → 8.80 / 8.77 / 8.90 | 20.57 → 21.64 / 25.85 → 32.30 / 25.91 → 33.83 / 35.90 / 27.19 |
| Shuffled IDs, miss | 18.48 → 18.71 / 9.77 → 10.32 / 6.49 → 6.56 / 17.06 / 10.52 | 38.66 → 41.07 / 25.79 → 29.37 / 21.19 → 22.43 / 47.57 / 24.26 |
| Shuffled IDs, remove and insert | 80.92 → 83.94 / 89.69 → 93.00 / 42.91 → 43.05 / 48.36 / 29.27 | 212.38 → 227.42 / 232.35 → 261.38 / 112.56 → 123.60 / 310.45 / 143.12 |
| Near-full IDs, hit | 7.45 → 7.65 / 11.55 → 12.31 / 9.94 → 9.78 / 9.07 / 9.41 | 24.28 → 24.36 / 26.10 → 32.39 / 29.41 → 30.21 / 43.41 / 32.24 |
| Near-full IDs, remove and insert | 46.10 → 49.64 / 60.33 → 63.01 / 79.89 → 81.71 / 48.83 / 31.14 | 161.85 → 166.16 / 170.74 → 195.41 / 188.17 → 205.63 / 350.03 / 119.28 |
| Large IDs, hit | 20.54 → 21.61 / 13.16 → 13.60 / 15.04 → 20.10 / 18.26 / 19.31 | 81.90 → 93.74 / 87.28 → 84.02 / 110.40 → 140.92 / 163.38 / 118.77 |
| Large IDs, remove and insert | 111.91 → 113.94 / 94.90 → 103.33 / 38.87 → 46.92 / 137.31 / 68.88 | 441.53 → 481.25 / 470.43 → 447.92 / 243.44 → 248.16 / 675.43 / 346.93 |
| Paths, reserved insert | 132.43 → 117.09 / 121.51 → 125.52 / 110.02 → 127.06 / 64.86 / 123.95 | 403.87 → 361.89 / 367.53 → 364.99 / 431.01 → 466.23 / 295.92 / 404.48 |
| Paths, hit | 43.28 → 50.59 / 40.56 → 42.70 / 38.40 → 41.57 / 18.02 / 25.00 | 121.67 → 136.00 / 97.19 → 100.99 / 137.37 → 147.69 / 94.71 / 100.51 |
| Paths, miss | 47.78 → 50.35 / 35.64 → 37.27 / 26.82 → 27.93 / 21.02 / 19.64 | 97.64 → 107.39 / 85.20 → 93.98 / 78.55 → 77.64 / 69.61 / 46.88 |
| Paths, update | 45.03 → 49.21 / 46.23 → 50.60 / 38.84 → 42.38 / 17.62 / 25.45 | 140.11 → 109.88 / 119.35 → 124.40 / 157.59 → 157.31 / 83.13 / 88.81 |
| Paths, remove and insert | 252.47 → 288.97 / 260.80 → 251.20 / 134.82 → 148.08 / 106.88 / 132.17 | 665.78 → 600.92 / 584.19 → 622.28 / 459.77 → 500.00 / 675.42 / 478.92 |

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
| Paths, churn | 98,304 / 98,316 / 98,304 / 98,370 / 98,305 | 40.1 / 50.1 / 40.1 / 56.9 / 51.1 |

FlatMap stores values in hash slots. Per-group displacement counts let
removal free slots without rebuilding the table. Map and GroupedMap store
dense rows for cheaper scans.

## Compiler string interning

Median ns/op for **StringTable / Go map / Rust HashMap**.
ATL uses a shared byte buffer and stable IDs with reverse lookup. Go and Rust copy the keys and store the IDs.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Intern new | 106.44 → 123.23 / 110.08 / 144.87 | 272.59 → 275.67 / 562.99 / 435.79 |
| Hit | 39.67 → 47.26 / 18.80 / 24.46 | 108.71 → 102.29 / 96.62 / 93.70 |
| Miss | 44.09 → 48.88 / 20.73 / 19.46 | 102.60 → 100.33 / 73.74 / 51.47 |

```sh
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/maps.json
```
