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
and `bytes` under `#ifdef HEAP_STATS`. Leave default heap counters off for timings.
`-raw` writes tab-separated name, operations, checksum, elapsed ns and optional
heap totals. ATL always runs, including a requested baseline.

## Reusing comparisons

The Python runners cache Go, Rust and C# samples separately under
`atl-benchmarks/.local-build/comparisons`. Reuse requires matching benchmark
sources, shared helpers, runner, toolchain, host, target and workload options
(including sample count). Changing the ATL build or output path keeps those
entries usable. The JSON `comparisons` section records cache hits and original
measurement times. A checksum mismatch fails the run.

Use `--force` when fresh comparisons are necessary.
Use `--atl-only` to skip external tools, `--no-rust` to skip Rust where supported, or
`--cache-dir PATH` to choose a different cache directory.

## Ordered batches

Run `atl bench -verify-ir -O3 -raw -count 7 -time 95ms atl-benchmarks/common/concurrent/batches_bench.atl`.

Windows AMD64, i5-11300H, median per batch. Includes helper creation,
result consumption and cleanup. The caller counts toward the worker limit.

| Work | Direct loop | 1 worker | 8 workers |
| --- | ---: | ---: | ---: |
| 1,000 identity calls | 1.24 µs | 7.70 µs | 167.37 µs |
| 100 jobs decoding 16 four-row JSON arrays each | 2.15 ms | 2.11 ms | 0.79 ms |
| 30 independent waits | 454 ms | 458 ms | 63 ms |

Each wait requests 2 ms. Actual sleep length depends on the OS timer.
The identity case isolates the overhead of scheduling and result storage.

## ASCII identifier prefixes

Run `atl bench -verify-ir -O3 -count 7 -time 200ms -mem atl-benchmarks/common/text/ascii_bench.atl`.
Each iteration checks eight prefixes with a combined length of 42 bytes.
Windows AMD64, CPU 4, median ns per prefix after warmup, no allocations.

| Scan | Indirect callback | Specialized callback and direct branches |
| --- | ---: | ---: |
| `AsciiString.take_while` | 18.58 | 9.17 |
| Handwritten loop | 9.62 | 7.79 |

## Bounded text

Run `atl bench -verify-ir -O3 -count 7 -time 165ms -mem atl-benchmarks/common/text/fixed_bench.atl`.
Each iteration constructs and compares one request line in three appends.
Windows AMD64, CPU 4, medians after warmup.

| Destination | ns/line | Heap bytes/line | Allocations/line |
| --- | ---: | ---: | ---: |
| `StringBuffer<64>` | 20.22 | 0 | 0 |
| Reused `StringBuilder` | 28.45 | 0 | 0 |
| New `StringBuilder` | 79.85 | 64 | 1 |

## Text cursors

Windows AMD64, median ns per pass through 96 rows or UTF-8 groups.
Run `atl bench -verify-ir -O2 -count 9 -raw -time 75ms atl-benchmarks/common/text/iteration_bench.atl`.

| Workload | Compiler loop | ATL cursor |
| --- | ---: | ---: |
| LF and CRLF | 5,176 | 4,124 |
| ASCII fields | 8,001 | 6,203 |
| Comma separator | 4,770 | 4,283 |
| UTF-8 scalars | 4,845 | 4,309 |

With the same inputs on Windows AMD64, before and after cursor and
inlining changes, 15 alternating `-O2` pairs of 13,000 passes gave
6,059 → 4,012 ns for lines, 7,330 → 3,504 ns for fields, 5,792 → 3,783 ns
for comma splits and 3,772 → 1,523 ns for scalars.

`atl bench -verify-ir -O3 -mem -raw -time 160ms atl-benchmarks/common/text/parts_bench.atl`
uses a 352-byte row with 64 nonempty fields and a trailing empty field.
Windows AMD64, CPU 4, median ns over nine alternating pairs. The indexed
lookup reuses an array built outside the timed loop. Both indexes allocate
one 1,040-byte block. Saving views checks scalar boundaries once per field.

| Operation | Byte offsets | Borrowed views |
| --- | ---: | ---: |
| Read the second field lazily | 46.0 | 46.0 |
| Read 64 fields in shuffled order, lazy | 37,670 | 38,574 |
| Same reads with a saved index | 792 | 114 |
| Build and destroy the index | 1,224 | 1,502 |
| Clone all fields into independent strings | 4,964 | 5,089 |
| Join with a new separator | 2,133 | 2,249 |

`utf8_bench.atl` in the same folder uses the same flags and validates
4,096 bytes per pass. Median ns on the same host.

| Input | Before | Safe word reads | With bounds proofs |
| --- | ---: | ---: | ---: |
| ASCII | 680 | 516 | 307 |
| Mixed scripts | 8,464 | 8,447 | 6,855 |
| Truncated final scalar | 8,185 | 7,270 | 5,975 |

`atl bench -O3 -verify-ir -raw -time 140ms atl-benchmarks/common/text/utf16_bench.atl`
counts UTF-16 units in 4,096 bytes of valid UTF-8. Windows AMD64,
CPU 4, median ns over nine alternating runs of the same counting loop.

| Input | Scalar | Vectorized |
| --- | ---: | ---: |
| ASCII | 3,850 | 363 |
| Mixed scripts | 4,679 | 387 |
| Supplementary scalars | 3,872 | 353 |

## String interpolation

Windows AMD64, median ns per string over 23 alternating pairs, including
destruction. Compare compiler-dispatched formatting with ATL formatting
and proven reserved copies. The same checksums passed on both builds.
Run `atl bench -O2 -verify-ir -raw -n 131072 atl-benchmarks/common/text/interpolation_bench.atl`.
Measure heap requests separately with `-mem`.

| Substitutions | Before | After | Heap requests per string, before → after |
| --- | ---: | ---: | ---: |
| One unsigned integer | 71.7 | 64.0 | 1 → 1 |
| One signed integer | 75.0 | 66.4 | 1 → 1 |
| One string | 134.8 | 44.3 | 2.5 → 1 |
| Mixed | 188.9 | 89.2 | 3 → 1 |

## String repetition

Windows AMD64, median ns per string including destruction, 17 alternating
pairs. Both builds reserve once. The second doubles the initialized prefix
and copies any remaining tail. Checksums matched throughout.
Run `atl bench -O2 -verify-ir -raw -n 2048 atl-benchmarks/common/text/repeat_bench.atl`.

| Input and repetitions | Append in a loop | Copy from within |
| --- | ---: | ---: |
| 2 bytes × 8 | 112.9 | 98.7 |
| Space × 1,024 | 4,329.5 | 168.2 |
| 3 bytes × 4,097 | 17,082.8 | 257.0 |
| 4 KiB × 33 | 2,356.7 | 2,415.9 |

## Safe byte access

Windows AMD64, median ns/op over nine samples. Run `atl bench -O2 -count 9 -raw`
with the flags and files below. The scan compares the same ATL loops before
and after vectorization. The table hash compares its former unchecked reads
with `get_le` and range proofs. All table checksums matched.

```text
-time 75ms atl-benchmarks/common/text/scan_bench.atl
-n 4000 atl-benchmarks/common/hash/table_bench.atl
```

| Workload | Before | After |
| --- | ---: | ---: |
| String byte search, 4096 B | 4165 | 285 |
| Slice loop, 4096 B | 4058 | 275 |
| Slice loop, 17 B | 12.54 | 4.28 |
| Table hash, 0–15 B | 5.61 | 5.39 |
| Table hash, 16–31 B | 7.41 | 7.05 |
| Table hash, 128–143 B | 21.09 | 19.76 |
| Table hash, 4096–4111 B | 501 | 488 |

## Integer bit operations

Run `atl bench -O2 -count 21 -raw -n 104000 atl-benchmarks/common/numeric/bits_bench.atl`.
Windows AMD64, median ns per 64-bit word over 21 alternating pairs,
26,624,000 words per sample. All checksums matched.

| Work per word | -O1 built-in | -O1 ATL | -O2 built-in | -O2 ATL |
| --- | ---: | ---: | ---: | ---: |
| Fixed rotation | 0.976 | 0.976 | 0.974 | 0.978 |
| Variable rotation | 1.041 | 1.042 | 1.053 | 1.046 |
| Byte reversal | 1.170 | 1.157 | 1.161 | 1.161 |
| Leading and trailing zero counts | 1.693 | 1.671 | 1.543 | 1.536 |

## Unsigned products

Run `atl bench -O2 -count 21 -raw -n 52000 atl-benchmarks/common/numeric/products_bench.atl`.
Windows AMD64, median ns/op over 21 alternating pairs after warmup.
Each sample contains 13,312,000 inputs. The two builds returned identical
checksums. The 64-bit modulus varies across both high-word reduction paths.

| Work per input | -O1 built-in | -O1 ATL | -O2 built-in | -O2 ATL |
| --- | ---: | ---: | ---: | ---: |
| High 64 bits | 1.795 | 1.480 | 1.480 | 1.477 |
| XOR both halves | 1.784 | 1.467 | 1.470 | 1.471 |
| 64-bit modular product | 3.551 | 3.829 | 3.562 | 3.633 |
| 32-bit modular product | 2.384 | 2.375 | 2.376 | 2.362 |

## Integer formatting

Run `atl bench -O2 -count 9 -raw -n 14000 atl-benchmarks/common/numeric/decimal_bench.atl`.
Windows AMD64, median ns/number over 3,584,000 pseudorandom unsigned integers
per sample. Both checksums matched with and without quotient reuse.

| Workload | Before | After |
| --- | ---: | ---: |
| Sum base-100 groups | 32.60 | 28.81 |
| Format into a fixed buffer | 46.33 | 40.38 |

### Scaled decimal values

Run `atl bench -O3 -count 7 -time 55ms -mem common/numeric/scaled_bench.atl`
from this repository. Windows AMD64 medians over five alternating pairs
of seven samples on one core. Both versions made zero allocations.

| Operation | Exact-only API | With optional rounding |
| --- | ---: | ---: |
| Parse eight mixed-scale prices, ns/value | 82 | 53 |
| Exact product and quotient, ns/pair | 43 | 39 |

## Release measurements

The tables below cover ATL v0.0.8 on AMD64. Arrows start at v0.0.7.
[Classes](targeted/classes/README.md) and [compiler](targeted/compiler/README.md)
track the development build after v0.0.9.
Targeted tables use seven Windows samples and five Linux samples unless
specified. Lists use 15 on each. Repeat runs are pooled before taking
the median. Host load varies between runs.

Windows and Linux use Rust 1.92.0-nightly (`595b9a498`) with the default allocator.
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

## SQLite and rolling statistics

Windows AMD64, CPU 4, median of seven runs. Run each file with
`atl bench -verify-ir -O3 -count 7 -mem -time 115ms`. Setup is outside
the measured region. Allocation totals include temporary storage.

`atl-benchmarks/common/database/sqlite_bench.atl` uses an in-memory
database. Times are per affected row for inserts, per statement for
point operations and per output row for the window, correlated lookup
and recursive queries.
The baseline used full secondary scans and rebuilt modified trees.
The correlated baseline predates reuse of table layouts and row storage.

| Work | Baseline ns | Current ns | Current B |
| --- | ---: | ---: | ---: |
| 256 prepared inserts in one transaction | 101661 | 20261 | 46160 |
| 256 inserts in a batch | 1738 | 736 | 928 |
| Primary lookup, 2048 rows | 3870 | 2725 | 1557 |
| Secondary lookup, 128 rows | 38719 | 4756 | 3039 |
| Secondary lookup, 2048 rows | 652156 | 5061 | 3039 |
| Update, 128 rows | 103019 | 6106 | 7415 |
| Update, 2048 rows | 1925613 | 6456 | 7415 |
| Max and median over 63 rows, 2048 rows | — | 566 | 569 |
| Indexed MAX, 2048 rows | — | 3719 | 2037 |
| Scanned MAX, 2048 rows | — | 457781 | 523293 |
| Correlated primary lookup, 2048 rows | 3656 | 2191 | 509 |
| Recursive sequence, 2048 rows | — | 111 | 86 |
| Recursive equality join, 128 rows | — | 659 | 437 |
| Recursive equality join, 2048 rows | — | 579 | 428 |

`atl-benchmarks/common/database/transfer_bench.atl` copies 8,192 rows
into an empty table using `INSERT INTO destination SELECT * FROM source`.
Each row has an integer primary key, a text label and an 80-byte blob.
Medians per row from five alternating pairs of `-count 5` runs.

| Destination | Row inserts ns | Encoded copy ns | Row inserts B | Encoded copy B |
| --- | ---: | ---: | ---: | ---: |
| Table only | 4696 | 151 | 16687 | 109 |
| With label index | 15484 | 262 | 42529 | 132 |

`atl-benchmarks/common/database/catalog_bench.atl` joins the catalog to
`pragma_table_info` or `pragma_index_list` for every table in a schema.
Each table has a primary key and a secondary index. Costs are per table.

| Tables | Columns ns | Columns B | Indexes ns | Indexes B |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 6000 | 4076 | 4700 | 2694 |
| 128 | 3909 | 4725 | 2993 | 3515 |
| 1024 | 3784 | 4745 | 3020 | 3659 |

`atl-benchmarks/common/statistics/rolling_bench.atl` processes 16,384
observations into a reusable output. Median includes building the rank
index. Each column gives ns per observation.

| Trailing rows | Mean | Variance | Maximum | Median |
| ---: | ---: | ---: | ---: | ---: |
| 32 | 17.85 | 47.34 | 24.49 | 229.52 |
| 4096 | 16.42 | 41.50 | 23.58 | 172.01 |

Run `atl bench -O3 -count 7 -time 55ms -mem atl-benchmarks/common/statistics/median_bench.atl`.
Median ns per observation for 16,384 values on Windows AMD64, five pairs
of seven samples each. Sorted input now uses zero temporary bytes.
Other columns use eight bytes per observation in both versions.

| Input | Sort copy | Select rank |
| --- | ---: | ---: |
| Ascending | 3.84 | 1.93 |
| Permutation | 68.71 | 5.36 |
| Seven distinct values | 11.79 | 8.43 |

## Common ATL workloads

Median ns/op over seven samples for allocation and arithmetic. Each allocation
run creates and destroys a million 32-byte objects. The arena resets per
object. Arithmetic uses `-n 4` with 12 million steps per iteration. The stream
rows give ns/record over five batches of 200,000 variable-length records.

| Workload | Windows | Linux |
| --- | ---: | ---: |
| Heap | 33.17 → 32.42 | 65.92 → 74.96 |
| Arena (`-D ARENA`) | 4.61 → 4.62 | 25.21 → 25.33 |
| Integer mix | 2.77 → 2.77 | 3.40 → 3.43 |
| Float integration | 3.70 → 3.66 | 6.57 → 6.59 |
| SHA-256 stream | 2,272.66 → 1,871.07 | 88,037.32 → 88,871.11 |
| BLAKE3 stream | 3,937.75 → 3,600.99 | 6,302.61 → 6,117.14 |

Object allocation after the typed heap changes. Median ns/op over 35
alternating pairs after warmup, one CPU, `-O3`, one million objects per
sample in `common/runtime/allocation_bench.atl`.

| Path | Windows AMD64 | Linux AMD64 VM |
| --- | ---: | ---: |
| Heap | 7.46 → 7.12 | 57.01 → 50.92 |
| Arena control | 2.21 → 2.15 | 6.83 → 6.70 |

### Particle storage

`atl bench -O3 -count 21 -raw common/collections/layout_bench.atl`

Windows AMD64, median ns per particle over 21 runs at 262,144 rows.
Each representation holds the same six 32-bit fields. Setup is untimed.
Each phase checks its result against ordinary rows.

| Work | Level | Rows | Handwritten columns | `SoAList` |
| --- | --- | ---: | ---: | ---: |
| Update lifetime | -O2 | 1.334 | 0.937 | 0.945 |
| Integrate horizontal motion | -O2 | 1.356 | 1.173 | 1.153 |
| Read all fields in scattered order | -O2 | 6.630 | 12.618 | 14.822 |
| Update lifetime | -O3 | 1.219 | 0.117 | 0.128 |
| Integrate horizontal motion | -O3 | 1.210 | 0.212 | 0.213 |
| Read all fields in scattered order | -O3 | 6.563 | 13.244 | 15.364 |

`-O3` vectorized both updates through `SoASlice` and handwritten columns.
Ordinary rows won the scattered traversal, which reads every index once
per round and needs all six fields at each index.

### Set iteration

`atl bench -O3 -count 21 -raw common/collections/bitset_bench.atl`

Windows AMD64, median µs per complete scan of 262,144 possible IDs over
21 runs. Construction is untimed. The three loops visit the same IDs in
ascending order and check matching sums.

| Active IDs | Boolean flags | Packed words | `BitSet` |
| ---: | ---: | ---: | ---: |
| 262,144 | 286.74 | 360.85 | 393.10 |
| 4,096 | 260.39 | 7.24 | 8.22 |
| 64 | 234.51 | 4.12 | 4.00 |

Boolean flags won the full scan. `BitSet` skips empty words and stores
these flags in 32 KiB instead of 256 KiB.

### Diagnostic context

`atl bench -O2 -verify-ir -raw -n 262144 atl-benchmarks/common/runtime/diagnostics_bench.atl`
adds a static label to a common error, recovers the code and drops the
chain. Windows AMD64, 19 alternating pairs. Storing the label directly in
the node took 47.19 → 44.06 ns/op. A separate `-mem` run at 65,536
iterations reported one request per operation, 32 → 16 bytes.

### TLS record protection

`atl bench -O3 -verify-ir -raw -time 140ms -filter secure_records atl-benchmarks/common/crypto/records_bench.atl`

Windows AMD64, CPU 4, 15 alternating pairs. Median µs to seal a TLS 1.3
record with 16 KiB of content and one type byte. Both builds use ATL.
The second includes CPU dispatch, lane packing and register propagation.

| Cipher | Portable four-block AES | AES and carry-less multiply available |
| --- | ---: | ---: |
| AES-128-GCM | 647.28 | 38.37 |
| AES-256-GCM | 648.56 | 39.85 |
| ChaCha20-Poly1305 | 99.43 | 101.85 |

### AES-IGE

`atl bench -O3 -verify-ir -raw -time 140ms atl-benchmarks/common/crypto/chained_bench.atl`

Windows AMD64, CPU 4, seven samples. Median µs per buffer including
the chaining state update. The expanded encryption key is reused.

| Size | Encrypt | Decrypt |
| ---: | ---: | ---: |
| 64 B | 0.055 | 0.088 |
| 1 KiB | 0.830 | 0.935 |
| 16 KiB | 12.91 | 14.43 |

Seven alternating TLS runs before and after the inverse rounds measured
36.96 → 36.68 µs for AES-128-GCM and 37.92 → 38.08 µs for AES-256-GCM.

### HTTP header compression

Run `atl bench -verify-ir -O3 -raw -count 11 -time 66ms atl-benchmarks/common/net/headers_bench.atl`.
Windows AMD64, CPU 4, median ns per QPACK section including the peer's
acknowledgment. Eleven paired runs alternated build order. Each section
has two static fields, four repeated fields and a never-indexed credential.
Encoded byte counts matched for each workload.

| Live entries | Scan, recent | Indexed, recent | Scan, spread | Indexed, spread |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 776 | 771 | 788 | 750 |
| 16 | 701 | 571 | 1,599 | 804 |
| 64 | 687 | 634 | 4,203 | 695 |
| 1,024 | 727 | 666 | 59,599 | 697 |

The index is allocated on the eighth live entry. Recent reads use the
latest four values. Spread reads start at each quarter of the table.

### QUIC stream reassembly

Run `atl bench -verify-ir -O3 -raw -count 9 -time 85ms atl-benchmarks/common/net/quic_bench.atl`.
Windows AMD64, CPU 4, median µs for a complete transfer of 1 KiB fragments.
Ordered delivery appends directly. Reordered delivery uses stride 347 modulo
the fragment count. Each transfer verifies the final length and consumes a byte.

| Size | Order | Grow | Exact reservation | Reuse |
| --- | --- | ---: | ---: | ---: |
| 16 KiB | Ordered | 1.69 | 0.62 | 0.54 |
| 16 KiB | Reordered | 2.24 | 1.87 | 1.54 |
| 128 KiB | Ordered | 7.84 | 4.73 | 4.49 |
| 128 KiB | Reordered | 17.38 | 15.23 | 14.24 |
| 1 MiB | Ordered | 324.50 | 324.94 | 30.69 |
| 1 MiB | Reordered | 557.00 | 430.23 | 211.12 |

The first two columns include a fresh stream and its destruction. Reuse
resets the stream, retaining capacity between transfers.

### Hashing

Median ns/digest, **binary / hex**. Five samples per input with `-time 50ms`.
Binary made zero heap requests. Hex (`-D HEX`) requested 64 bytes once per
digest. Windows uses BCrypt for SHA-256. Linux uses ATL's scalar implementation.

| Bytes | SHA-256 Windows | SHA-256 Linux | BLAKE3 Windows | BLAKE3 Linux |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 185 / 288 | 1,697 / 2,379 | 74 / 173 | 142 / 394 |
| 32 | 193 / 293 | 1,816 / 1,899 | 74 / 172 | 147 / 345 |
| 64 | 227 / 329 | 3,196 / 3,427 | 74 / 173 | 140 / 332 |
| 256 | 334 / 432 | 7,877 / 8,526 | 278 / 376 | 474 / 690 |
| 1,024 | 734 / 831 | 24,811 / 27,828 | 1,087 / 1,192 | 1,800 / 2,033 |
| 2,783 | 1,646 / 1,735 | 66,337 / 72,064 | 3,195 / 3,259 | 5,185 / 5,626 |
| 4,096 | 2,409 / 2,438 | 97,887 / 110,733 | 4,720 / 4,672 | 7,678 / 7,999 |
| 8,192 | 4,607 / 4,601 | 195,415 / 225,175 | 9,509 / 9,343 | 15,547 / 15,421 |
| 16,384 | 9,201 / 8,878 | 413,362 / 400,590 | 19,144 / 18,617 | 31,514 / 35,143 |
| 65,536 | 34,871 / 34,718 | 1,605,514 / 1,965,354 | 76,480 / 74,525 | 124,587 / 127,574 |
| 1,048,576 | 552,138 / 550,327 | 26,481,264 / 29,036,709 | 1,215,450 / 1,188,511 | 2,065,413 / 2,150,065 |
| 16,777,216 | 8,934,117 / 8,903,717 | 413,913,566 / 442,461,614 | 19,234,300 / 19,054,733 | 32,995,464 / 35,428,262 |

#### Portable binary digests

`-D PORTABLE` selects the ATL SHA-256 implementation on Windows. Medians
in ns per 1 KiB digest on the i5-11300H, 11 runs rotating compiler order
and optimization level. All 12 input sizes produced matching checksums.

| Algorithm | Level | `c546e070` | `77a98c58` | `abc3ab91` baseline | `abc3ab91` amd64-v2 |
| --- | --- | ---: | ---: | ---: | ---: |
| SHA-256 | O1 | 8,303 | 7,907 | 7,299 | 7,328 |
| SHA-256 | O2 | 7,741 | 7,859 | 6,424 | 6,448 |
| SHA-256 | O3 | 7,516 | 8,258 | 6,699 | 6,703 |
| BLAKE3 | O1 | 1,025 | 1,084 | 1,078 | 986 |
| BLAKE3 | O2 | 1,028 | 1,099 | 1,077 | 984 |
| BLAKE3 | O3 | 1,077 | 1,119 | 1,088 | 964 |

At 64 KiB, O2 BLAKE3 took 69.0 µs on `c546e070` and 73.5 / 66.9 µs
on baseline / v2. At 16 MiB the v2 result ranged from 4.8% slower at O1
to 14.0% faster at O3. Use `-cpu amd64-v2` only for compatible targets.

```sh
atl bench -verify-ir -O2 -cpu baseline -raw -count 11 -time 65ms -D PORTABLE atl-benchmarks/common/hash/hashing_bench.atl
```

### Source cache

Run `common/compiler/cache.atl` with an empty output directory. Build
the generated 8,321 sources three times in release mode using the same
cache. Verify the executable after each build. Medians of five runs in ms.

| Host | Empty cache | First hit | Second hit |
| --- | ---: | ---: | ---: |
| Windows | 420.3 → 365.9 | 118.3 → 112.5 | 116.9 → 109.3 |
| Linux | 563.9 → 487.7 | 104.1 → 94.8 | 105.1 → 91.0 |
