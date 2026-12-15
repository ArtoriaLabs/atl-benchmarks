# ATL benchmarks

Run the commands in each topic from the language repository. Use the host
compiler, adding `.exe` on Windows. Store JSON under `.local-build/perf`.
The topic READMEs keep medians. Raw samples stay local.

Run `atl bench -count 5 atl-benchmarks/common/runtime` or select a function
with `-filter`. Each `*_bench.atl` file runs independently. For example,

```atl
import std.testing

@bench @no_heap
func mix(@borrow_mut b testing.B) {
    var x uint32 = 42
    for b.loop() {
        x = (x ^ (x >> 13)).wrap_mul(16777619)
    }
    b.checksum = int64(x)
}
```

Setup and teardown stay outside `b.loop()`. Use `-time 100ms` or `-n N` to
control it. For a fixed workload, use `b.start()?` and
`b.report(name, operations, checksum)?`. Read `b.result()?` after the loop or
report to assert a limit on total `ns`. With `-mem`, it also exposes `requests`
and `bytes` under `#ifdef HEAP_STATS`. Use the normal runtime for timings.
`-raw` writes tab-separated name, operations, checksum, elapsed ns and optional
heap totals. Only binaries are cached.

## Release measurements

The v0.0.6 checkpoint uses seven Windows samples and five Linux samples.
Windows uses Rust 1.92.0-nightly (`595b9a498`, nightly-2025-10-04).
Rust programs use the default allocator with an instrumented build for
allocation counts. The JSON workload pins both Serde crates. Use
`--no-rust` to omit the Rust runner on hosts without the toolchain.

| AMD64 environment | CPU | Go |
| --- | --- | --- |
| Windows 11 | Core i5-11300H | 1.27.4 |
| Linux VM | Xeon Gold 6150, 2 vCPUs | 1.27.1 |
| Darling CLI 0.1.20260608 | Same Linux VM, running Mach-O binaries | 1.27.1 |

The runners alternate order, discard warmup and check operation counts and
checksums. Runtime timers exclude process startup and input generation. A
separate pass counts ATL allocation and resize requests and Go heap allocations.
Requested bytes include growth. Go counters include size rounding.

Darling measures compatibility on Linux. It cannot predict native Mac speed.
Run in an initialized, unprivileged prefix with `--darling --atl <macOS-toolchain>/atl`.
The runner builds Go with `GOOS=darwin GOARCH=amd64 CGO_ENABLED=0 -ldflags=-w`
and runs it with `GOMAXPROCS=1 GODEBUG=asyncpreemptoff=1` to avoid loader
and preemption problems. Native results use the usual Go settings.
