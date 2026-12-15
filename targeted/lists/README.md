# Build and sum int64 lists

ATL v0.0.6, median ns/element. Windows shows **ATL / Go / Rust** and Linux
**ATL / Go**. Bytes include growth, measured in a separate pass.

| Elements and storage | Windows | Linux | Windows B/element |
| --- | ---: | ---: | ---: |
| 8 grow | 7.21 / 10.19 / 11.37 | 20.94 / 59.20 | 8.0 / 15.0 / 12.0 |
| 8 FixedList | 3.78 / 1.08 / 0.89 | 7.79 / 2.81 | 0.0 / 0.0 / 0.0 |
| 8 SmallList | 5.17 / 1.14 / 0.59 | 22.88 / 2.20 | 0.0 / 0.0 / 0.0 |
| 9 SmallList | 9.61 / 4.58 / 4.65 | 36.44 / 19.98 | 14.2 / 14.2 / 14.2 |
| 64 grow | 5.26 / 5.01 / 5.45 | 12.57 / 27.30 | 15.0 / 15.9 / 15.5 |
| 64 reserve | 2.59 / 2.45 / 1.21 | 6.65 / 6.39 | 8.0 / 8.0 / 8.0 |
| 8,192 grow | 1.56 / 4.10 / 1.29 | 5.58 / 17.36 | 25.1 / 31.7 / 16.0 |
| 8,192 reserve | 1.41 / 1.71 / 1.18 | 5.33 / 6.07 | 8.0 / 8.0 / 8.0 |
| 8,192 reuse | 1.39 / 0.99 / 1.17 | 4.49 / 2.00 | 0.0 / 0.0 / 0.0 |
| 1,048,576 grow | 5.98 / 6.66 / 4.07 | 18.59 / 57.14 | 26.0 / 39.7 / 16.0 |
| 1,048,576 reserve | 2.62 / 1.91 / 2.48 | 16.20 / 11.14 | 8.0 / 8.0 / 8.0 |
| 1,048,576 reuse | 1.87 / 1.23 / 1.69 | 9.45 / 6.01 | 0.0 / 0.0 / 0.0 |

Grow starts empty. Reserve starts with exact capacity. Reuse clears an
existing buffer between builds. The inline cases have eight slots.
FixedList uses a fixed array in Go and Rust. SmallList spills to a slice
or Vec on the ninth element.

```sh
python -B atl-benchmarks/tools/collection.py lists --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/lists.json
```
