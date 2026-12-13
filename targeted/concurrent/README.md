# Concurrent maps

AMD64 wall time in **µs per batch**, median ± median absolute deviation.
Nine alternating samples of 32 batches after warmup. ATL `9787d73` → writable snapshots.
Go 1.27.4 on Windows and 1.27.1 on Linux.

| Batch | Windows ATL | Linux ATL | Windows Go | Linux Go | ATL calls / KiB | Go calls / KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Growing TTL | 695 → 710 ± 15 | 1,640 → 1,655 ± 133 | 414 ± 6 | 1,866 ± 24 | 47 / 424.9 | 49 / 426.4 |
| Reserved TTL | 560 → 551 ± 2 | 1,371 → 1,379 ± 122 | 213 ± 2 | 1,139 ± 16 | 5 / 176.1 | 19 / 213.4 |
| Serial insert | 425 → 400 ± 1 | 1,176 → 999 ± 59 | 233 ± 2 | 734 ± 26 | 4 / 112.1 | 19 / 74.4 |
| Concurrent insert | 689 → 666 ± 24 | 4,175 → 3,289 ± 140 | 483 ± 3 | 1,482 ± 99 | 6 / 112.2 | 23 / 74.7 |
| Three readers | 529 → 522 ± 17 | 2,773 → 1,680 ± 72 | 642 ± 14 | 845 ± 7 | 2 / 0.1 | 5 / 0.6 |
| Mixed | 539 → 544 ± 16 | 2,995 → 2,087 ± 72 | 1,837 ± 40 | 2,144 ± 263 | 2 / 0.1 | 4 / 0.2 |
| Snapshots | 525 → 198 ± 6 | 1,266 → 350 ± 25 | 85 ± 2 | 473 ± 12 | 11 / 336.1 | 58 / 223.3 |
| Clock | 135.3 → 134.4 ± 0.6 | 568.4 → 562.9 ± 25.2 | 35.2 ± 0.1 | 516.1 ± 39.2 | 0 / 0.0 | 0 / 0.0 |

- TTL inserts 4,096 keys, then reads them all under one lock per operation.
  Both use monotonic time with a one-minute lifetime. Reserved starts with
  space for every key.
- Insert makes three passes over the same 4,096 keys, serially or with
  two workers plus the caller. Exactly 4,096 inserts must win. The concurrent
  batch includes starting and joining ATL threads or Go goroutines.
- Readers traverse a prefilled table of 4,096 keys. In mixed batches the
  caller updates the generation bit while both workers read. A checksum
  verifies all remaining bits. Snapshots copy the same table three times
  concurrently and sum the values of each copy. Setup is outside the timer.
- Clock isolates 8,192 elapsed-time reads.

Heap columns show Windows medians. ATL counts allocation and resize requests.
Go counts heap allocations. Workers start and join inside each batch.
Go uses `sync.RWMutex` for the read and mixed batches. Snapshot workers use
`maps.Clone` under the same read lock.
ATL uses a single probe for insert. Dense snapshots copy the existing index
and plain columns directly, reserving space up to the index load limit.
Specialized stores use the entry iterator.

On Linux, SafeMap allows shared readers. On Windows, exclusive SRW locks
won on short reads. In a separate paired run sharing slowed three readers
from 552 to 973 µs and mixed access from 550 to 746 µs.

```sh
python -B atl-benchmarks/tools/concurrent_maps.py --atl .local-build/toolchain/atl --out .local-build/perf/concurrent.json
```

Add `--baseline <older-atl>` for the paired comparison.
