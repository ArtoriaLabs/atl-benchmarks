# Benchmark loop cost

Median ns/update over 16,777,216 steps.
Both hosts show **ATL / Go / Rust**.
Seven Windows samples and 14 Linux samples.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Add, loop | 0.750 → 0.761 / 1.717 / 0.250 | 2.277 → 2.405 / 2.256 / 2.172 |
| Add, counted | 0.275 → 0.275 / 0.331 / <0.001 | 0.974 → 1.028 / 1.114 / <0.001 |
| Mix, loop | 1.400 → 1.415 / 1.331 / 1.478 | 3.596 → 3.621 / 3.402 / 3.333 |
| Mix, counted | 1.401 → 1.392 / 1.210 / 1.395 | 2.077 → 2.056 / 2.094 / 2.054 |

ATL uses `b.loop()`, Go uses `b.Loop()` and Rust passes the updated
value through `black_box` each time. Counted loops expose only the final
checksum. LLVM can reduce counted addition to a single calculation, so its
timing cannot measure a Rust loop iteration. The mix depends on the previous
state through a shift, XOR and multiply. All cases check for zero allocations.

```sh
python -B atl-benchmarks/tools/harness.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/harness.json
```

For Darling only, the Go test binary uses `GOEXPERIMENT=nogreenteagc`.
The Go 1.27.1 default collector crashed before measurement there.
