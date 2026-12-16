# Build and sum int64 lists

Median ns/element. Bytes include growth, measured separately.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

| Elements and storage | Windows | Linux | Windows B/element |
| --- | ---: | ---: | ---: |
| 8 grow | 7.21 → 8.26 / 10.88 / 13.02 | 20.94 → 18.85 / 49.75 / 29.55 | 8.0 / 15.0 / 12.0 |
| 8 FixedList | 3.78 → 4.17 / 1.07 / 0.98 | 7.79 → 7.65 / 2.38 / 1.60 | 0.0 / 0.0 / 0.0 |
| 8 SmallList | 5.17 → 5.73 / 1.19 / 0.69 | 22.88 → 20.26 / 2.17 / 2.15 | 0.0 / 0.0 / 0.0 |
| 9 SmallList | 9.61 → 10.82 / 5.01 / 5.77 | 36.44 → 31.66 / 15.09 / 11.85 | 14.2 / 14.2 / 14.2 |
| 64 grow | 5.26 → 6.11 / 4.96 / 6.45 | 12.57 → 11.36 / 20.00 / 8.98 | 15.0 / 15.9 / 15.5 |
| 64 reserve | 2.59 → 2.79 / 2.48 / 1.32 | 6.65 → 5.76 / 5.70 / 2.89 | 8.0 / 8.0 / 8.0 |
| 8,192 grow | 1.56 → 1.75 / 4.64 / 1.48 | 5.58 → 5.08 / 16.08 / 1.87 | 25.1 / 31.7 / 16.0 |
| 8,192 reserve | 1.41 → 1.57 / 1.87 / 1.37 | 5.33 → 4.26 / 4.73 / 1.66 | 8.0 / 8.0 / 8.0 |
| 8,192 reuse | 1.39 → 1.61 / 1.00 / 1.29 | 4.49 → 4.61 / 2.06 / 1.76 | 0.0 / 0.0 / 0.0 |
| 1,048,576 grow | 5.98 → 9.29 / 8.28 / 5.74 | 18.59 → 15.33 / 53.20 / 8.88 | 26.0 / 39.7 / 16.0 |
| 1,048,576 reserve | 2.62 → 3.58 / 2.59 / 3.49 | 16.20 → 14.66 / 7.73 / 3.27 | 8.0 / 8.0 / 8.0 |
| 1,048,576 reuse | 1.87 → 2.30 / 1.34 / 2.13 | 9.45 → 8.54 / 3.37 / 3.47 | 0.0 / 0.0 / 0.0 |

Grow starts empty. Reserve starts with exact capacity. Reuse clears an
existing buffer between builds. The inline cases have eight slots.
FixedList uses a fixed array in Go and Rust. SmallList spills to a slice
or Vec on the ninth element.

```sh
python -B atl-benchmarks/tools/collection.py lists --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/lists.json
```
