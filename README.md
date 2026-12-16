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

ATL v0.0.7, AMD64. Targeted tables use seven Windows samples and five
Linux samples unless specified. Lists and fixed dispatch use 15 on both.
Mutable maps use 15 on Windows and fallible operations use 15 on Linux.
Packet sample counts vary by workload. Earlier numbers are the previous
published medians. Host load varies between runs.

Both hosts use Rust 1.92.0-nightly (`595b9a498`) with the default allocator.
Instrumented builds count allocations. The packet workload pins Serde
and serde_json. Use `--no-rust` on hosts without Rust.

| AMD64 environment | CPU | Go |
| --- | --- | --- |
| Windows 11 | Core i5-11300H | 1.27.4 |
| Linux VM | Xeon Gold 6150, 2 vCPUs | 1.27.1 |
| Darling CLI 0.1.20260608 | Same Linux VM, running Mach-O binaries | 1.27.1 |

Targeted comparisons alternate order, discard warmup and check operation counts and
checksums. Runtime timers exclude process startup and input generation. A
separate pass counts ATL allocation and resize requests and Go heap allocations.
Requested bytes include growth. Go counters include size rounding.

Darling measures compatibility on Linux. It cannot predict native Mac speed.
Run in an initialized, unprivileged prefix with `--darling --atl <macOS-toolchain>/atl`.
The runner builds Go with `GOOS=darwin GOARCH=amd64 CGO_ENABLED=0 -ldflags=-w`
and runs it with `GOMAXPROCS=1 GODEBUG=asyncpreemptoff=1` to avoid loader
and preemption problems. Native results use the usual Go settings.

## Common ATL workloads

Median ns/op over seven samples for allocation and arithmetic. Each allocation
run creates and destroys a million 32-byte objects. The arena resets per
object. Arithmetic uses `-n 4` with 12 million steps per iteration. The stream
rows give ns/record over five batches of 200,000 variable-length records.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Heap | 33.17 | 65.92 |
| Arena (`-D ARENA`) | 4.61 | 25.21 |
| Integer mix | 2.77 | 3.40 |
| Float integration | 3.70 | 6.57 |
| SHA-256 stream | 2,272.66 | 88,037.32 |
| BLAKE3 stream | 3,937.75 | 6,302.61 |

### Hashing

Median ns/digest, **binary / hex**. Five samples per input with `-time 50ms`.
Binary made zero heap requests. Hex (`-D HEX`) requested 64 bytes once per
digest. Windows uses BCrypt for SHA-256. Linux uses ATL's scalar implementation.

| Bytes | SHA-256 Windows | SHA-256 Linux | BLAKE3 Windows | BLAKE3 Linux |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 191 / 292 | 1,752 / 1,967 | 75 / 178 | 140 / 368 |
| 32 | 191 / 298 | 1,689 / 1,841 | 74 / 178 | 146 / 367 |
| 64 | 234 / 329 | 3,331 / 3,346 | 74 / 177 | 135 / 365 |
| 256 | 333 / 434 | 7,904 / 7,921 | 280 / 381 | 474 / 752 |
| 1,024 | 766 / 844 | 26,513 / 32,644 | 1,116 / 1,265 | 1,790 / 2,274 |
| 2,783 | 1,861 / 1,758 | 67,835 / 70,759 | 3,396 / 3,287 | 5,229 / 6,033 |
| 4,096 | 2,502 / 2,445 | 116,035 / 103,654 | 4,716 / 4,761 | 7,745 / 8,494 |
| 8,192 | 4,544 / 4,623 | 211,276 / 213,681 | 9,385 / 9,397 | 15,605 / 16,477 |
| 16,384 | 8,882 / 9,066 | 416,553 / 455,508 | 19,103 / 18,734 | 31,069 / 32,170 |
| 65,536 | 38,107 / 35,334 | 1,626,574 / 1,645,705 | 77,545 / 74,949 | 125,323 / 128,142 |
| 1,048,576 | 596,168 / 581,952 | 26,292,791 / 25,789,762 | 1,267,400 / 1,210,025 | 1,996,932 / 2,102,241 |
| 16,777,216 | 9,231,383 / 9,442,633 | 442,220,988 / 413,356,280 | 20,169,300 / 19,305,700 | 31,879,540 / 32,593,579 |

### Source cache

Run `common/compiler/cache.atl` with an empty output directory. Build
the generated 8,321 sources three times in release mode using the same
cache. Verify the executable after each build. Medians of five runs in ms.

| Host | Empty cache | First hit | Second hit |
| --- | ---: | ---: | ---: |
| Windows | 420.3 | 118.3 | 116.9 |
| Linux | 563.9 | 104.1 | 105.1 |
