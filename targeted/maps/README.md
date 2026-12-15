# Mutable maps

ATL v0.0.6, median ns/op. Windows shows **Map / GroupedMap / FlatMap /
Go map / Rust HashMap**. Linux uses the first four in the same order.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Random IDs, reserved insert | 24.90 / 31.44 / 22.59 / 19.08 / 14.04 | 107.04 / 104.26 / 85.33 / 83.06 |
| Random IDs, grow | 44.83 / 45.74 / 48.81 / 47.89 / 38.40 | 153.63 / 152.74 / 129.99 / 215.51 |
| Random IDs, hit | 15.90 / 11.78 / 10.33 / 8.47 / 8.82 | 38.92 / 30.32 / 32.75 / 40.32 |
| Random IDs, miss | 29.13 / 18.88 / 10.19 / 16.41 / 10.39 | 62.23 / 41.85 / 28.90 / 41.68 |
| Random IDs, update | 17.45 / 15.73 / 11.96 / 10.28 / 9.46 | 49.80 / 50.48 / 42.63 / 34.98 |
| Random IDs, iterate | 0.36 / 0.36 / 2.87 / 7.06 / 1.19 | 1.22 / 1.69 / 4.59 / 24.22 |
| Random IDs, remove and insert | 132.79 / 101.36 / 45.12 / 48.64 / 28.27 | 378.78 / 313.04 / 132.15 / 334.56 |
| Random IDs, sparse scan | 0.36 / 0.36 / 8.87 / 25.12 / 2.44 | 1.01 / 1.37 / 16.41 / 68.63 |
| Shuffled IDs, hit | 6.61 / 10.49 / 9.15 / 9.07 / 8.79 | 22.74 / 27.67 / 29.30 / 40.76 |
| Shuffled IDs, miss | 18.13 / 10.01 / 6.81 / 17.67 / 10.29 | 44.02 / 24.40 / 21.18 / 42.72 |
| Shuffled IDs, remove and insert | 82.31 / 95.23 / 43.72 / 48.66 / 29.76 | 230.44 / 243.56 / 121.43 / 388.17 |
| Near-full IDs, hit | 7.51 / 11.24 / 10.25 / 8.79 / 9.40 | 26.66 / 27.55 / 33.41 / 44.05 |
| Near-full IDs, remove and insert | 46.92 / 60.27 / 80.30 / 47.35 / 29.61 | 191.23 / 223.34 / 229.48 / 366.82 |
| Large IDs, hit | 20.70 / 12.47 / 18.81 / 16.17 / 12.15 | 111.25 / 127.02 / 162.76 / 216.51 |
| Large IDs, remove and insert | 111.66 / 96.63 / 55.29 / 126.10 / 80.59 | 556.13 / 593.18 / 287.29 / 710.32 |
| Paths, reserved insert | 122.89 / 125.16 / 123.36 / 69.78 / 126.58 | 446.68 / 456.04 / 528.45 / 296.77 |
| Paths, hit | 47.62 / 39.84 / 40.92 / 17.87 / 23.76 | 133.56 / 126.81 / 161.63 / 80.88 |
| Paths, miss | 47.82 / 36.01 / 27.80 / 20.34 / 19.35 | 119.02 / 114.54 / 88.76 / 68.92 |
| Paths, update | 47.34 / 48.41 / 42.00 / 17.42 / 23.73 | 149.91 / 152.67 / 173.37 / 71.53 |
| Paths, remove and insert | 281.70 / 234.16 / 146.11 / 102.11 / 109.44 | 735.99 / 733.56 / 548.05 / 664.45 |

Random uses 24,576 full-width 64-bit keys. Shuffled IDs have a fixed stride.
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
| Paths, reserve | 49,164 / 49,164 / 49,164 / 49,285 / 49,156 | 74.8 / 74.8 / 73.8 / 83.6 / 84.1 |
| Paths, churn | 98,304 / 98,316 / 98,304 / 98,369 / 98,305 | 40.1 / 50.1 / 40.1 / 56.9 / 51.1 |

FlatMap stores values in hash slots. Per-group displacement counts let
removal free slots without rebuilding the table. Map and GroupedMap store
dense rows for cheaper scans.

## Compiler string interning

Median ns/op for **StringTable / Go map / Rust HashMap** on Windows and
**StringTable / Go map** on Linux. ATL uses a shared byte buffer and stable
IDs with reverse lookup. Go and Rust copy the keys and store the IDs.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Intern new | 109.98 / 115.23 / 150.12 | 311.41 / 551.34 |
| Hit | 42.23 / 17.21 / 22.78 | 118.82 / 72.14 |
| Miss | 45.73 / 21.30 / 19.93 | 104.20 / 74.72 |

```sh
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/maps.json
```
