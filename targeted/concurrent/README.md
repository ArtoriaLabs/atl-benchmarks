# Concurrent maps

AMD64 wall time in **µs per batch**, median ± median absolute deviation.
Nine alternating samples of 32 batches after warmup. ATL `b72c02c` → `1298937`.
Go 1.27.4 on Windows and 1.27.1 on Linux.

| Batch | Windows ATL | Linux ATL | Windows Go | Linux Go | ATL calls / KiB | Go calls / KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Growing TTL | 1,059 → 689 ± 25 | 13,601 → 1,861 ± 108 | 395 ± 7 | 2,036 ± 124 | 47 / 424.9 | 49 / 426.4 |
| Reserved TTL | 648 → 565 ± 11 | 13,210 → 1,520 ± 153 | 199 ± 4 | 1,253 ± 84 | 5 / 176.1 | 19 / 213.6 |
| Serial insert | 430 → 422 ± 3 | 1,274 → 1,227 ± 32 | 231 ± 2 | 790 ± 21 | 4 / 112.1 | 19 / 74.4 |
| Concurrent insert | 714 → 681 ± 22 | 4,347 → 4,134 ± 262 | 484 ± 7 | 1,495 ± 56 | 6 / 112.2 | 23 / 74.7 |
| Clock | 224.0 → 134.9 ± 2.8 | 11,345.3 → 619.1 ± 21.2 | 33.9 ± 0.1 | 579.7 ± 17.7 | 0 / 0.0 | 0 / 0.0 |

- TTL inserts 4,096 keys, then reads them all under one lock per operation.
  Both use monotonic time with a one-minute lifetime. Reserved starts with
  space for every key.
- Insert makes three passes over the same 4,096 keys, serially or with
  two workers plus the caller. Exactly 4,096 inserts must win. The concurrent
  batch includes starting and joining ATL threads or Go goroutines.
- Clock isolates 8,192 elapsed-time reads. Linux now uses the vDSO if available.

Heap columns show Windows medians. ATL counts allocation and resize requests.
Go counts heap allocations. Growing the ATL cache dropped from 4,130 requests
for 128.25 MiB to 47 for 425 KiB per batch. Concurrent insert remains the
largest relative gap on the two-vCPU Linux VM.

```sh
python -B atl-benchmarks/tools/concurrent_maps.py --atl .local-build/toolchain/atl --out .local-build/perf/concurrent.json
```

Add `--baseline <older-atl>` for the paired comparison.
