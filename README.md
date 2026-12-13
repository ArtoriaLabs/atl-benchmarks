# ATL benchmarks

Run the commands in each topic from the language repository. Use the host
compiler, adding `.exe` on Windows. Store JSON under `.local-build/perf`.
The topic READMEs keep medians. Raw samples stay local.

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
