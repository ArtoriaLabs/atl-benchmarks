# Concurrent maps

Median µs per batch over 32 batches. Allocation columns are per batch.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.7 timings with v0.0.8.

| Batch | Windows | Linux | Windows requests | Windows KiB |
| --- | ---: | ---: | ---: | ---: |
| Growing TTL | 541.3 → 535.8 / 417.1 / 594.9 | 1,361.3 → 1,402.6 / 2,073.4 / 1,763.1 | 47.0 / 49.0 / 12.0 | 424.9 / 426.5 / 528.1 |
| Reserved TTL | 469.7 → 493.3 / 215.1 / 363.4 | 1,180.9 → 1,158.2 / 1,278.1 / 1,067.6 | 5.0 / 19.0 / 1.0 | 176.1 / 213.6 / 264.0 |
| Serial insert | 304.4 → 282.5 / 233.4 / 153.9 | 731.4 → 756.3 / 817.8 / 405.2 | 4.0 / 19.0 / 1.0 | 112.1 / 74.4 / 72.0 |
| Concurrent insert | 540.3 → 536.7 / 481.9 / 773.3 | 2,390.2 → 2,272.8 / 1,486.4 / 1,673.4 | 6.0 / 23.0 / 12.1 | 112.1 / 74.7 / 72.5 |
| Clock | 135.0 → 135.8 / 35.2 / 227.3 | 590.8 → 597.6 / 595.3 / 771.7 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| Readers | 417.4 → 407.4 / 608.0 / 795.8 | 1,361.0 → 1,357.6 / 816.1 / 1,195.7 | 2.0 / 5.0 / 11.0 | 0.1 / 0.7 / 0.5 |
| Mixed access | 419.6 → 424.6 / 1,856.7 / 898.4 | 1,668.0 → 1,651.7 / 2,632.0 / 1,631.4 | 2.0 / 4.0 / 11.0 | 0.1 / 0.2 / 0.5 |
| Snapshots | 211.2 → 206.1 / 89.2 / 153.3 | 395.6 → 355.5 / 602.6 / 288.3 | 11.0 / 58.0 / 14.0 | 336.1 / 223.3 / 216.6 |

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
