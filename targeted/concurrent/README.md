# Concurrent maps

Median µs per batch over 32 batches. Allocation columns are per batch.
Both hosts show **ATL / Go / Rust**.
Arrows compare published ATL v0.0.6 timings with v0.0.7.

| Batch | Windows | Linux | Windows requests | Windows KiB |
| --- | ---: | ---: | ---: | ---: |
| Growing TTL | 549.7 → 541.3 / 427.3 / 610.0 | 1,573.7 → 1,361.3 / 2,070.7 / 1,700.4 | 47.0 / 49.0 / 12.0 | 424.9 / 426.5 / 528.1 |
| Reserved TTL | 483.0 → 469.7 / 218.0 / 354.9 | 1,382.2 → 1,180.9 / 1,252.5 / 1,042.6 | 5.0 / 19.0 / 1.0 | 176.1 / 213.6 / 264.0 |
| Serial insert | 292.3 → 304.4 / 233.5 / 157.0 | 802.6 → 731.4 / 799.9 / 479.2 | 4.0 / 19.0 / 1.0 | 112.1 / 74.4 / 72.0 |
| Concurrent insert | 533.0 → 540.3 / 494.1 / 797.2 | 2,360.5 → 2,390.2 / 1,436.6 / 1,719.6 | 6.0 / 23.0 / 12.1 | 112.1 / 74.7 / 72.5 |
| Clock | 136.1 → 135.0 / 35.2 / 217.6 | 589.2 → 590.8 / 589.3 / 711.8 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| Readers | 415.0 → 417.4 / 600.9 / 765.2 | 1,368.4 → 1,361.0 / 757.3 / 1,079.4 | 2.0 / 5.0 / 11.0 | 0.1 / 0.8 / 0.5 |
| Mixed access | 406.8 → 419.6 / 1,855.7 / 875.1 | 1,633.6 → 1,668.0 / 2,350.3 / 1,442.9 | 2.0 / 4.0 / 11.0 | 0.1 / 0.2 / 0.5 |
| Snapshots | 199.3 → 211.2 / 96.8 / 146.5 | 421.1 → 395.6 / 508.8 / 328.0 | 11.0 / 58.0 / 14.0 | 336.1 / 223.3 / 216.6 |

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
