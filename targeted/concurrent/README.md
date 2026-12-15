# Concurrent maps

ATL v0.0.6, median µs per batch over 32 batches. Windows shows
**ATL / Go / Rust** and Linux **ATL / Go**. Allocation columns are per batch.

| Batch | Windows | Linux | Windows requests | Windows KiB |
| --- | ---: | ---: | ---: | ---: |
| Growing TTL | 549.7 / 467.5 / 615.6 | 1,573.7 / 2,199.8 | 47.0 / 49.0 / 12.0 | 424.9 / 426.4 / 528.1 |
| Reserved TTL | 483.0 / 211.7 / 381.0 | 1,382.2 / 1,327.7 | 5.0 / 19.0 / 1.0 | 176.1 / 213.6 / 264.0 |
| Serial insert | 292.3 / 233.0 / 168.9 | 802.6 / 830.4 | 4.0 / 19.0 / 1.0 | 112.1 / 74.4 / 72.0 |
| Concurrent insert | 533.0 / 481.2 / 829.1 | 2,360.5 / 1,601.1 | 6.0 / 23.0 / 12.1 | 112.1 / 74.7 / 72.5 |
| Clock | 136.1 / 35.2 / 230.3 | 589.2 / 616.1 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| Readers | 415.0 / 607.1 / 893.6 | 1,368.4 / 789.9 | 2.0 / 5.0 / 11.0 | 0.1 / 0.8 / 0.5 |
| Mixed access | 406.8 / 1,883.9 / 915.5 | 1,633.6 / 2,836.6 | 2.0 / 4.0 / 11.0 | 0.1 / 0.2 / 0.5 |
| Snapshots | 199.3 / 89.0 / 134.7 | 421.1 / 608.5 | 11.0 / 58.0 / 14.0 | 336.1 / 223.3 / 216.6 |

- TTL inserts 4,096 keys with a one-minute lifetime and reads them all.
  Each operation takes one lock. Reserved preallocates the table.
- Insert makes three passes over the same 4,096 keys, serially or with two
  workers and the caller. Exactly 4,096 inserts must win.
- Readers traverse a prefilled table. In mixed batches the caller updates
  the generation bit while both workers read. Snapshot workers copy the
  table and sum its values. Setup is outside the timer.
- Clock isolates 8,192 elapsed-time reads.

Concurrent batches include worker startup and join. ATL and Rust use OS
threads. Go uses goroutines. Go and Rust use read/write locks for shared
reads. ATL SafeMap uses shared reads on Linux and exclusive locks on Windows.

```sh
python -B atl-benchmarks/tools/concurrent_maps.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/concurrent.json
```
