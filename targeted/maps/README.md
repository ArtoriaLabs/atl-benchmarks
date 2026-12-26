# Mutable maps

## Owned values and fast-build inlining

Windows AMD64, `-O1`, 17 alternating ATL pairs with random integer keys.
Median ns/op before and after adding `set_owned`, separating growth from
updates and allowing large leaf expressions in loops. The copy path is
measured in both builds.

| Operation | Map | GroupedMap |
| --- | ---: | ---: |
| Reserved insert | 25.47 → 27.73 | 26.96 → 25.20 |
| Grow | 44.94 → 44.59 | 41.60 → 42.48 |
| Hit | 15.09 → 13.02 | 9.87 → 10.09 |
| Miss | 27.83 → 21.55 | 14.92 → 15.10 |
| Update | 15.80 → 15.60 | 15.96 → 15.29 |
| Churn | 123.99 → 125.00 | 93.88 → 95.04 |

## Index growth and probing

Windows AMD64, `-O1`, 17 alternating ATL pairs. Before map growth changes
→ checked power-of-two sizing, returned probe bounds and single-pass
displacement counting. Median ns/op for random integer keys.

| Operation | Map | GroupedMap | FlatMap |
| --- | ---: | ---: | ---: |
| Grow | 46.31 → 42.34 | 42.97 → 39.27 | 44.99 → 42.24 |
| Hit | 15.54 → 14.72 | 10.86 → 9.99 | 13.75 → 13.89 |
| Miss | 29.05 → 27.70 | 16.19 → 14.73 | 8.49 → 8.47 |
| Update | 16.32 → 15.71 | 17.01 → 15.85 | 14.45 → 14.31 |
| Churn | 126.07 → 124.50 | 99.51 → 91.72 | 46.49 → 44.74 |

StringTable dropped the redundant hash in each entry. In the Map run,
interning requested 234.94 → 218.95 bytes/key and took 91.05 → 83.19 ns.
Hits took 43.43 → 44.13 ns and misses 39.36 → 38.95 ns, both allocation-free.

## Source-defined byte masks

Windows AMD64, 15 paired ATL runs at `-O1`. From the compiler's fixed
16-byte methods to ordinary array methods and proven indexing in
`FlatMap`. Median ns/op, checksums matched, no allocations on lookups
or updates.

| Keys | Hit | Miss | Update | Grow | Churn |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random | 13.76 → 14.06 | 8.93 → 8.71 | 16.99 → 15.13 | 48.60 → 46.15 | 50.24 → 47.56 |
| Shuffled | 13.49 → 13.62 | 5.25 → 5.55 | 15.83 → 14.16 | 47.77 → 45.01 | 48.68 → 46.91 |
| Text | 43.73 → 42.12 | 23.11 → 22.82 | 45.79 → 44.04 | 148.68 → 154.47 | 151.69 → 145.97 |

## Cross-language comparison

Median ns/op.
Both hosts show **Map / GroupedMap / FlatMap / Go map / Rust HashMap**.
Thirty Windows samples and 20 Linux samples.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Random IDs, reserved insert | 24.79 → 24.31 / 29.80 → 30.03 / 21.56 → 21.67 / 19.88 / 13.52 | 110.64 → 101.48 / 100.61 → 100.18 / 86.54 → 84.94 / 77.20 / 29.09 |
| Random IDs, grow | 49.30 → 44.00 / 45.58 → 45.61 / 45.20 → 45.34 / 50.02 / 39.75 | 158.44 → 153.96 / 150.47 → 150.24 / 111.67 → 113.97 / 206.32 / 77.81 |
| Random IDs, hit | 16.18 → 16.22 / 11.79 → 11.88 / 9.92 → 9.53 / 8.45 / 8.96 | 39.46 → 37.85 / 29.46 → 30.39 / 28.88 → 30.44 / 32.67 / 27.36 |
| Random IDs, miss | 30.58 → 29.82 / 18.82 → 19.11 / 9.34 → 9.22 / 16.74 / 10.23 | 62.31 → 64.90 / 39.55 → 41.32 / 26.94 → 27.88 / 44.12 / 23.33 |
| Random IDs, update | 17.22 → 17.12 / 15.81 → 15.82 / 11.29 → 11.24 / 10.07 / 9.52 | 45.68 → 46.43 / 45.29 → 50.03 / 36.24 → 42.32 / 38.47 / 35.32 |
| Random IDs, iterate | 0.36 → 0.36 / 0.36 → 0.36 / 2.26 → 2.27 / 6.91 / 1.19 | 0.87 → 0.77 / 0.99 → 1.08 / 5.06 → 3.82 / 22.07 / 2.31 |
| Random IDs, remove and insert | 132.17 → 130.42 / 97.78 → 100.65 / 44.07 → 44.10 / 48.51 / 28.41 | 322.12 → 336.69 / 253.04 → 271.49 / 114.19 → 123.75 / 308.54 / 125.72 |
| Random IDs, sparse scan | 0.37 → 0.36 / 0.36 → 0.36 / 3.21 → 3.44 / 25.24 / 2.55 | 1.26 → 0.97 / 0.77 → 0.85 / 7.87 → 9.00 / 67.19 / 9.56 |
| Shuffled IDs, hit | 6.76 → 6.96 / 10.61 → 10.52 / 8.91 → 8.79 / 8.70 / 8.96 | 20.57 → 21.35 / 25.85 → 27.45 / 25.91 → 27.75 / 35.13 / 26.69 |
| Shuffled IDs, miss | 18.48 → 18.28 / 9.77 → 9.51 / 6.49 → 6.25 / 17.05 / 10.27 | 38.66 → 41.70 / 25.79 → 26.25 / 21.19 → 21.75 / 44.31 / 23.97 |
| Shuffled IDs, remove and insert | 80.92 → 82.42 / 89.69 → 90.34 / 42.91 → 42.66 / 47.53 / 29.15 | 212.38 → 226.18 / 232.35 → 260.74 / 112.56 → 120.66 / 309.49 / 134.26 |
| Near-full IDs, hit | 7.45 → 7.58 / 11.55 → 11.48 / 9.94 → 9.48 / 9.04 / 9.25 | 24.28 → 25.43 / 26.10 → 29.50 / 29.41 → 30.20 / 43.36 / 29.63 |
| Near-full IDs, remove and insert | 46.10 → 45.14 / 60.33 → 60.97 / 79.89 → 80.46 / 49.44 / 30.28 | 161.85 → 164.30 / 170.74 → 186.71 / 188.17 → 206.37 / 311.94 / 128.16 |
| Large IDs, hit | 20.54 → 20.56 / 13.16 → 12.75 / 15.04 → 15.98 / 15.91 / 15.39 | 81.90 → 94.57 / 87.28 → 83.80 / 110.40 → 136.88 / 166.33 / 125.09 |
| Large IDs, remove and insert | 111.91 → 108.26 / 94.90 → 93.89 / 38.87 → 46.91 / 131.21 / 70.94 | 441.53 → 482.97 / 470.43 → 454.63 / 243.44 → 261.55 / 656.45 / 335.72 |
| Paths, reserved insert | 132.43 → 113.93 / 121.51 → 120.89 / 110.02 → 117.51 / 63.21 / 115.75 | 403.87 → 377.38 / 367.53 → 394.06 / 431.01 → 467.77 / 330.86 / 406.26 |
| Paths, hit | 43.28 → 44.02 / 40.56 → 42.64 / 38.40 → 39.41 / 18.15 / 23.68 | 121.67 → 123.87 / 97.19 → 108.09 / 137.37 → 146.31 / 81.43 / 104.35 |
| Paths, miss | 47.78 → 46.71 / 35.64 → 36.48 / 26.82 → 26.77 / 20.29 / 19.61 | 97.64 → 108.37 / 85.20 → 96.62 / 78.55 → 77.37 / 68.53 / 48.21 |
| Paths, update | 45.03 → 43.40 / 46.23 → 45.46 / 38.84 → 40.98 / 17.54 / 24.44 | 140.11 → 118.91 / 119.35 → 131.45 / 157.59 → 149.86 / 73.42 / 109.08 |
| Paths, remove and insert | 252.47 → 247.14 / 260.80 → 243.75 / 134.82 → 144.96 / 104.57 / 115.85 | 665.78 → 613.96 / 584.19 → 635.79 / 459.77 → 523.51 / 664.96 / 495.14 |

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
| Intern new | 106.44 → 104.58 / 106.00 / 144.98 | 272.59 → 270.35 / 545.68 / 457.90 |
| Hit | 39.67 → 40.92 / 18.51 / 22.99 | 108.71 → 102.91 / 83.39 / 104.06 |
| Miss | 44.09 → 44.66 / 20.81 / 19.36 | 102.60 → 94.60 / 79.20 / 49.89 |

```sh
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/maps.json
```
