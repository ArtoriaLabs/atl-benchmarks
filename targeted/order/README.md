# Ordering integer keys

Windows AMD64, CPU 4. Median ns per int32 over seven samples after warmup.
Each round copies the same input into preallocated storage, sorts, and samples
a result. The runner checks operation counts and checksums across languages.
ATL and Rust use `-O3` and Go uses its standard build. Go and Rust use their
library unstable and stable sorts. ATL stable integer sort chooses insertion
for small runs and radix for large mixed inputs.

| Input | ATL | Go | Rust | ATL stable | Go stable | Rust stable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 shuffled | 8.30 | 4.69 | 2.82 | 10.94 | 18.84 | 3.41 |
| 32 near sorted | 4.92 | 2.65 | 2.36 | 1.68 | 3.59 | 2.57 |
| 32,768 shuffled | 31.67 | 52.06 | 10.30 | 18.10 | 182.27 | 14.11 |
| 32,768 with 32 distinct keys | 12.88 | 16.07 | 3.26 | 4.94 | 115.04 | 3.52 |
| 32,768 sorted | 1.46 | 0.69 | 0.42 | 1.48 | 3.61 | 0.44 |
| 32,768 reversed | 2.10 | 1.08 | 0.49 | 2.07 | 27.43 | 0.50 |

ATL's default sort allocated nothing. Stable sort allocated 4 B per key
on the two large mixed inputs and nothing on the other four.
A separate run compared the explicit algorithms under the same settings.
The quadratic insertion variants only run on short inputs.

| Input | Default | Heap | Radix | Insertion | Binary insertion |
| --- | ---: | ---: | ---: | ---: | ---: |
| 32 shuffled | 9.08 | 14.60 | 71.28 | 13.54 | 13.91 |
| 32 near sorted | 9.03 | 17.77 | 20.80 | 2.45 | 2.02 |
| 32,768 shuffled | 41.00 | 117.96 | 21.06 | | |
| 32,768 repeated | 14.01 | 94.89 | 5.61 | | |
| 32,768 sorted | 1.65 | 101.12 | 1.38 | | |
| 32,768 reversed | 2.40 | 77.69 | 25.28 | | |

Run from the benchmark repository. Add `--atl-only` for ATL iterations.

```sh
python -B tools/collection.py order --atl /path/to/atl --opt O3 --out .local-tmp/order.json
atl bench -O3 -D ALL_ORDERS targeted/order/atl/order_bench.atl
```
