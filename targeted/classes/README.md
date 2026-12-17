# Class dispatch and ownership

ATL development build after v0.0.9. Median ns per node in release mode.
Compare languages within each host. Windows uses 15 samples with .NET SDK
10.0.103 (runtime 10.0.3). The Linux VM uses 31 with SDK 11.0.101 (runtime
11.0.1). Individual VM timings vary considerably.

| Workload | Windows ATL | Windows C# | Linux ATL | Linux C# |
| --- | ---: | ---: | ---: | ---: |
| Direct call | 0.47 | 0.46 | 1.25 | 2.37 |
| Virtual call | 0.94 | 1.54 | 12.66 | 13.80 |
| Interface call | 1.40 | 1.85 | 14.96 | 21.84 |
| Checked downcast | 0.57 | 0.70 | 1.77 | 3.05 |
| Root then child | 1.42 | 1.53 | 15.19 | 14.13 |
| Construct, call and clear | 10.35 | 13.41 | 84.48 | 148.17 |

Each pass visits 1,024 objects split equally between two concrete classes.
The first five workloads make 4,096 passes and allocate zero bytes. The
traversal runs a base update followed by a child update. ATL uses
`@traversal` and C# overrides call `base.Notify`.

Construction makes 256 passes with preallocated containers. ATL requests
24 bytes per node, including reused storage, and destroys each owner on
clear. C# allocates 32 managed bytes per node and clears the references.
The GC decides when to reclaim the objects. Neither row counts peak memory.

The runner checks operation counts and checksums, discards a warmup and
collects ATL heap counters in a separate build. C# warms up in each process
with tiered compilation disabled. Matching C# samples are cached.

```sh
python -B atl-benchmarks/tools/classes.py --atl .local-build/toolchain/atl --samples 15 --out .local-build/perf/classes.json
```

Use `--samples 31` on Linux. Use `--atl-only` to skip C# and
`--baseline <older-atl>` to compare two compilers that support the workload.
`--force` refreshes C# results.
