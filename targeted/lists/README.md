# Build and sum int64 lists

Median ns/element. Bytes include growth, measured separately.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

| Elements and storage | Windows | Linux | Windows B/element |
| --- | ---: | ---: | ---: |
| 8 grow | 7.21 → 8.26 / 10.88 / 13.02 | 20.94 → 17.90 / 52.49 / 29.59 | 8.0 / 15.0 / 12.0 |
| 8 FixedList | 3.78 → 4.17 / 1.07 / 0.98 | 7.79 → 7.72 / 2.27 / 1.47 | 0.0 / 0.0 / 0.0 |
| 8 SmallList | 5.17 → 5.73 / 1.19 / 0.69 | 22.88 → 21.18 / 2.53 / 1.98 | 0.0 / 0.0 / 0.0 |
| 9 SmallList | 9.61 → 10.82 / 5.01 / 5.77 | 36.44 → 28.43 / 14.97 / 14.03 | 14.2 / 14.2 / 14.2 |
| 64 grow | 5.26 → 6.11 / 4.96 / 6.45 | 12.57 → 10.46 / 20.51 / 8.73 | 15.0 / 15.9 / 15.5 |
| 64 reserve | 2.59 → 2.79 / 2.48 / 1.32 | 6.65 → 5.34 / 5.34 / 2.68 | 8.0 / 8.0 / 8.0 |
| 8,192 grow | 1.56 → 1.75 / 4.64 / 1.48 | 5.58 → 5.33 / 13.03 / 1.95 | 25.1 / 31.7 / 16.0 |
| 8,192 reserve | 1.41 → 1.57 / 1.87 / 1.37 | 5.33 → 4.06 / 4.62 / 1.66 | 8.0 / 8.0 / 8.0 |
| 8,192 reuse | 1.39 → 1.61 / 1.00 / 1.29 | 4.49 → 4.37 / 1.70 / 1.70 | 0.0 / 0.0 / 0.0 |
| 1,048,576 grow | 5.98 → 9.29 / 8.28 / 5.74 | 18.59 → 15.39 / 51.04 / 8.56 | 26.0 / 39.7 / 16.0 |
| 1,048,576 reserve | 2.62 → 3.58 / 2.59 / 3.49 | 16.20 → 13.90 / 9.21 / 3.55 | 8.0 / 8.0 / 8.0 |
| 1,048,576 reuse | 1.87 → 2.30 / 1.34 / 2.13 | 9.45 → 8.16 / 4.13 / 2.93 | 0.0 / 0.0 / 0.0 |

Grow starts empty. Reserve starts with exact capacity. Reuse clears an
existing buffer between builds. The inline cases have eight slots.
FixedList uses a fixed array in Go and Rust. SmallList spills to a slice
or Vec on the ninth element.

```sh
python -B atl-benchmarks/tools/collection.py lists --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/lists.json
```
