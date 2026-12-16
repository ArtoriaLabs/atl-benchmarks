# Fallible operations

Median ns/op.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Checked arithmetic, no failures | 2.34 → 2.54 / 1.57 / 0.45 | 4.11 → 3.97 / 2.12 / 0.82 |
| Overflow about 1 in 256 | 2.34 → 2.54 / 1.63 / 0.80 | 3.77 → 3.82 / 2.05 / 1.38 |
| Overflow about 1 in 2 | 2.35 → 2.56 / 4.25 / 0.72 | 3.89 → 4.12 / 6.57 / 1.38 |
| Typed propagation | 2.80 → 3.33 / 1.97 / 1.41 | 16.33 → 15.84 / 5.15 / 2.53 |
| Out of bounds 1 in 128 | 1.88 → 1.91 / 1.76 / 1.13 | 3.38 → 3.23 / 2.09 / 2.00 |
| Scope cleanup | 1.94 → 1.78 / 3.08 / 0.73 | 8.43 → 8.42 / 20.50 / 1.31 |
| Format user key | 71.48 → 76.16 / 45.77 / 121.50 | 176.57 → 182.32 / 156.90 / 279.89 |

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
