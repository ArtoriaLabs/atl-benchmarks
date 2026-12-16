# Benchmark loop cost

Median ns/update over 16,777,216 steps.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Add, loop | 0.823 → 0.750 / 1.702 / 0.242 | 2.352 → 2.277 / 2.252 / 2.139 |
| Add, counted | 0.277 → 0.275 / 0.343 / <0.001 | 0.988 → 0.974 / 1.141 / <0.001 |
| Mix, loop | 1.441 → 1.400 / 1.318 / 1.433 | 3.744 → 3.596 / 3.273 / 3.309 |
| Mix, counted | 1.416 → 1.401 / 1.214 / 1.386 | 2.130 → 2.077 / 2.055 / 2.041 |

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
