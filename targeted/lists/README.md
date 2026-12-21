# Build and sum int64 lists

Median ns/element. Bytes include growth, measured separately.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

| Elements and storage | Windows | Linux | Windows B/element |
| --- | ---: | ---: | ---: |
| 8 grow | 8.26 → 6.90 / 10.30 / 11.62 | 18.85 → 17.50 / 50.23 / 31.03 | 8.0 / 15.0 / 12.0 |
| 8 FixedList | 4.17 → 2.52 / 1.06 / 0.91 | 7.65 → 6.06 / 2.25 / 1.61 | 0.0 / 0.0 / 0.0 |
| 8 SmallList | 5.73 → 4.64 / 1.19 / 0.63 | 20.26 → 19.87 / 2.09 / 1.57 | 0.0 / 0.0 / 0.0 |
| 9 SmallList | 10.82 → 9.38 / 4.76 / 4.82 | 31.66 → 28.57 / 15.33 / 13.98 | 14.2 / 14.2 / 14.2 |
| 64 grow | 6.11 → 5.00 / 4.97 / 5.51 | 11.36 → 9.26 / 18.89 / 9.46 | 15.0 / 15.9 / 15.5 |
| 64 reserve | 2.79 → 2.44 / 2.37 / 1.21 | 5.76 → 4.19 / 5.71 / 2.85 | 8.0 / 8.0 / 8.0 |
| 8,192 grow | 1.75 → 1.54 / 3.92 / 1.30 | 5.08 → 4.07 / 14.78 / 1.84 | 25.1 / 31.7 / 16.0 |
| 8,192 reserve | 1.57 → 1.44 / 1.73 / 1.19 | 4.26 → 3.01 / 4.99 / 1.69 | 8.0 / 8.0 / 8.0 |
| 8,192 reuse | 1.61 → 1.41 / 1.00 / 1.17 | 4.61 → 3.58 / 1.81 / 1.79 | 0.0 / 0.0 / 0.0 |
| 1,048,576 grow | 9.29 → 6.25 / 6.49 / 4.21 | 15.33 → 13.64 / 53.14 / 9.24 | 26.0 / 39.7 / 16.0 |
| 1,048,576 reserve | 3.58 → 2.71 / 1.91 / 2.64 | 14.66 → 13.54 / 8.69 / 3.38 | 8.0 / 8.0 / 8.0 |
| 1,048,576 reuse | 2.30 → 1.95 / 1.26 / 1.77 | 8.54 → 7.56 / 3.73 / 3.64 | 0.0 / 0.0 / 0.0 |

Grow starts empty. Reserve starts with exact capacity. Reuse clears an
existing buffer between builds. The inline cases have eight slots.
FixedList uses a fixed array in Go and Rust. SmallList spills to a slice
or Vec on the ninth element.

```sh
python -B atl-benchmarks/tools/collection.py lists --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/lists.json
```

## ATL list iteration

Windows AMD64, `75242f6f` → v0.0.16. Median ns/element over 11 paired
samples after warmup. Allocation counts and requested bytes were identical
across the two builds. Reserve allocates the full capacity once. Reuse
allocates nothing in the measured loop.

| Elements | Grow | Reserve | Reuse | SmallList | FixedList |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 13.07 → 12.91 | 11.59 → 11.65 | 1.74 → 1.90 | 6.55 → 6.53 | 3.91 → 2.96 |
| 8 | 7.39 → 7.19 | 6.42 → 6.35 | 1.63 → 1.59 | 4.53 → 4.57 | 2.69 → 2.94 |
| 9 | 13.20 → 13.05 | 5.92 → 5.89 | 1.62 → 1.59 | 9.51 → 9.63 | — |
| 64 | 6.14 → 6.07 | 2.83 → 2.80 | 2.17 → 2.18 | 5.90 → 5.96 | — |
| 8,192 | 2.21 → 2.27 | 2.03 → 2.03 | 1.98 → 2.03 | 3.51 → 3.50 | — |
| 1,048,576 | 6.51 → 6.47 | 3.08 → 3.08 | 2.30 → 2.34 | 7.72 → 7.62 | — |

## Contiguous byte operations

Windows AMD64, 13 paired samples after warmup, median ns per buffer.
Both ATL builds use the same library and preallocated buffers. The scalar
control disables recognition of copy and zero loops. Checksums matched
and all four timed operations allocated zero bytes.

| Operation | 65 B scalar → bulk | 8 KiB scalar → bulk | 1 MiB scalar → bulk |
| --- | ---: | ---: | ---: |
| `zip_equal` copy | 85.8 → 6.1 | 10,038 → 74 | 1,266,325 → 47,238 |
| `List.extend` | 89.6 → 6.4 | 10,506 → 75 | 1,346,200 → 44,163 |
| Zero loop | 72.0 → 3.2 | 7,821 → 39 | 997,038 → 14,756 |
| `List.resize` | 65.5 → 6.2 | 6,337 → 41 | 826,850 → 13,769 |

`atl bench -count 13 -raw atl-benchmarks/common/collections/bulk_bench.atl`
runs the timing pass. Use `-mem` separately for allocations.
