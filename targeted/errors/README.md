# Fallible operations

Median ns/op.
Both hosts show **ATL / Go / Rust**.
Twenty Windows samples and 15 Linux samples.
Arrows compare ATL v0.0.8 with the development build after v0.0.10.
Go and Rust retain the v0.0.8 comparison measurements.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Checked arithmetic, no failures | 2.40 → 1.42 / 1.49 / 0.43 | 3.97 → 2.32 / 2.12 / 0.82 |
| Overflow about 1 in 256 | 2.39 → 1.40 / 1.51 / 0.74 | 3.82 → 2.27 / 2.05 / 1.38 |
| Overflow about 1 in 2 | 2.49 → 1.40 / 4.15 / 0.70 | 4.12 → 2.26 / 6.57 / 1.38 |
| Typed propagation | 2.87 → 1.47 / 1.83 / 1.39 | 15.84 → 4.47 / 5.15 / 2.53 |
| Out of bounds 1 in 128 | 1.98 → 1.38 / 1.64 / 1.07 | 3.23 → 2.53 / 2.09 / 2.00 |
| Scope cleanup | 1.74 → 1.39 / 2.87 / 0.72 | 8.42 → 4.01 / 20.50 / 1.31 |
| Format user key | 73.08 → 58.90 / 41.17 / 116.69 | 182.32 → 124.30 / 156.90 / 279.89 |

All languages run the same seeded input sequence and check the totals.
The scalar cases run 2,097,152 times. Checked arithmetic doubles a masked
32-bit integer and adds a bias. Go widens and tests the result. Rust chains
checked operations. The domain case maps a storage failure to a login failure
and also returns a retry delay. Cleanup counts visits on both exit paths.

The scalar cases made zero heap requests. Formatting builds and discards
131,072 owned `user:<id>` keys. Windows bytes per key were **14.7 / 15.8 / 30.0**.

```sh
python -B atl-benchmarks/tools/collection.py errors --atl .local-build/toolchain/atl --atl-only --samples 20 --out .local-build/perf/errors.json
```

## Owner cleanup

Each sample acquires two handles 2,097,152 times. One leaves the function on
success. Failure also runs a callback. Checks cover both destruction totals
and the sum of rejected IDs. All cases made zero heap requests.

Median ns/op for explicit defers with ATL `1b0f67a` → `scoped` and `pending`
with the development build. Alternate execution order over 31 Windows and
15 Linux samples. With the new compiler both spellings produced identical
release executables on each host.

| Failure rate | Windows | Linux |
| --- | ---: | ---: |
| Once per sample | 4.84 → 3.47 | 22.99 → 11.64 |
| 1 in 256 | 5.12 → 3.35 | 23.07 → 11.47 |
| 1 in 2 | 5.89 → 3.43 | 25.35 → 14.40 |
| Every call | 5.36 → 3.32 | 27.48 → 17.13 |

```sh
python -B atl-benchmarks/tools/common.py --only cleanup --atl .local-build/toolchain/atl --out .local-build/perf/cleanup.json
```

For a direct run, use `atl bench -count 15 atl-benchmarks/common/runtime/cleanup_bench.atl`.
Add `-mem` for counters or `-D EXPLICIT` to compile the equivalent explicit defers.
