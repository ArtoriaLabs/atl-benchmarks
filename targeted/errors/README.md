# Fallible operations

ATL v0.0.6, median ns/op. Windows shows **ATL / Go / Rust** and Linux **ATL / Go**.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Checked arithmetic, no failures | 2.82 / 1.59 / 0.47 | 5.29 / 2.50 |
| Overflow about 1 in 256 | 2.70 / 1.60 / 0.83 | 4.93 / 2.22 |
| Overflow about 1 in 2 | 2.70 / 4.38 / 0.78 | 4.18 / 6.82 |
| Typed propagation | 3.46 / 2.11 / 1.56 | 16.60 / 5.14 |
| Out of bounds 1 in 128 | 2.07 / 1.77 / 1.15 | 3.98 / 1.94 |
| Scope cleanup | 2.08 / 3.11 / 0.80 | 8.22 / 21.85 |
| Format user key | 85.52 / 42.77 / 145.33 | 190.64 / 185.12 |

All languages run the same seeded input sequence and check the totals.
The scalar cases run 2,097,152 times. Checked arithmetic doubles a masked
32-bit integer and adds a bias. Go widens and tests the result. Rust chains
checked operations. The domain case maps a storage failure to a login failure
and also returns a retry delay. Cleanup counts visits on both exit paths.

The scalar cases made zero heap requests. Formatting builds and discards
131,072 owned `user:<id>` keys. Windows bytes per key were **64.0 / 15.8 / 30.0**.

```sh
python -B atl-benchmarks/tools/collection.py errors --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/errors.json
```
