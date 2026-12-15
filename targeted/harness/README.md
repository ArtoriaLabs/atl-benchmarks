# Benchmark loop cost

ATL v0.0.6, median ns/update over 16,777,216 steps.
Windows shows **ATL / Go / Rust** and Linux **ATL / Go**.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Add, loop | 0.823 / 1.769 / 0.235 | 2.352 / 2.295 |
| Add, counted | 0.277 / 0.328 / <0.001 | 0.988 / 1.114 |
| Mix, loop | 1.441 / 1.372 / 1.452 | 3.744 / 3.310 |
| Mix, counted | 1.416 / 1.212 / 1.394 | 2.130 / 2.321 |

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
