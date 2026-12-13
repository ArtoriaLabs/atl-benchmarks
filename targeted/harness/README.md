# Benchmark loop cost

Median ns/op for **ATL 9e678f0 → 43c5da4 / Go**. Each program performs
16,777,216 updates per case. Seventeen measured samples on Windows and
Linux, eleven under Darling. Checksums must agree across both loop forms
and both languages.

| uint32 update | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Add · loop | 0.991 → 0.722 / 1.720 | 3.647 → 2.414 / 2.215 | 3.632 → 2.259 / 2.324 |
| Add · counted | 0.926 → 0.277 / 0.326 | 1.634 → 0.973 / 1.068 | 1.578 → 0.960 / 0.594 |
| Mix · loop | 2.298 → 1.395 / 1.335 | 4.715 → 3.611 / 3.253 | 4.811 → 3.268 / 3.220 |
| Mix · counted | 2.305 → 1.396 / 1.222 | 3.039 → 2.089 / 2.012 | 3.078 → 1.989 / 2.008 |

Loop uses `b.loop()` in ATL and `b.Loop()` in Go. Counted uses a fixed batch
in ATL and `b.N` in Go. Add increments by 21. Mix depends on the previous
state through a shift, XOR and multiply. All four ATL cases must make zero
heap requests in a separate `-mem` run. Go reports zero B/op and allocs/op.

Under Darling only, the Go 1.27.1 test binary uses
`GOEXPERIMENT=nogreenteagc`. Its default collector crashed during the forced
collection before measurement. Native runs use Go defaults.

```sh
python -B atl-benchmarks/tools/harness.py --atl .local-build/toolchain/atl --samples 17 --out .local-build/perf/harness.json
```

Add `--baseline <path-to-older-atl>` for a paired comparison.
