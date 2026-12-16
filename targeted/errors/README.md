# Fallible operations

Median ns/op.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Checked arithmetic, no failures | 2.82 → 2.34 / 1.57 / 0.44 | 5.29 → 3.89 / 2.09 / 0.85 |
| Overflow about 1 in 256 | 2.70 → 2.34 / 1.59 / 0.76 | 4.93 → 3.83 / 2.05 / 1.40 |
| Overflow about 1 in 2 | 2.70 → 2.35 / 4.16 / 0.71 | 4.18 → 3.61 / 6.55 / 1.39 |
| Typed propagation | 3.46 → 2.80 / 1.93 / 1.33 | 16.60 → 15.57 / 4.83 / 2.55 |
| Out of bounds 1 in 128 | 2.07 → 1.88 / 1.71 / 1.05 | 3.98 → 3.11 / 1.87 / 1.93 |
| Scope cleanup | 2.08 → 1.94 / 2.88 / 0.71 | 8.22 → 8.77 / 17.80 / 1.31 |
| Format user key | 85.52 → 71.48 / 41.49 / 121.78 | 190.64 → 172.50 / 141.87 / 283.16 |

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
