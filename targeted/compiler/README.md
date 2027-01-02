# Compiler performance

Native AMD64 medians on Windows and the Linux VM. The cross-language tables
use the post-v0.0.14 ATL build with affine loop optimization and historical
Go and Rust measurements from v0.0.8.

## Fresh standard library and compiler builds

From the ATL root run
`atl run -O2 atl-benchmarks/common/compiler/rebuild.atl -- path/to/atl . 7 -timings`.
Each sample launches a fresh process for `check -all src/stdlib` and another
for `obj -O2 src/compiler`. The check analyzes all target sources without
linking unused code. The object build includes native code generation.
Pass an optimization flag after the sample count to change the object build level.
Append a second compiler path to alternate two builds. An optional repository
path after that compiler compares two source trees.

Windows AMD64, CPU 4, seven samples after warmup, median wall time.

| Source | Library check | Compiler object |
| --- | ---: | ---: |
| Exhaustive switch statements and SHA-384 traffic keys | 154.59 ms | 1360.37 ms |
| P-256 and P-384 key agreement | 157.86 ms | 1373.44 ms |
| TLS 1.2 and 1.3 negotiation | 154.95 ms | 1328.76 ms |
| Four-block portable AES | 156.54 ms | 1318.42 ms |
| CPU guards and vector instructions | 156.71 ms | 1318.21 ms |
| Local vector packing and register copy propagation | 158.57 ms | 1324.70 ms |
| Mutable payload patterns, HTTP/2 and HPACK | 182.91 ms | 1419.80 ms |
| QPACK, parameter fields and disjoint slice arguments | 205.97 ms | 1508.24 ms |
| QUIC packet protection and stream reassembly | 197.74 ms | 1394.99 ms |
| QUIC sessions, HTTP/3 and streaming QPACK | 239.20 ms | 1397.85 ms |
| UTF-8 text, byte views and indexed scalar cursors | 358.39 ms | 1467.94 ms |
| Bounded ASCII characters and typed identifier scans | 364.22 ms | 1505.58 ms |
| Generic borrowed storage and typed split indexes | 385.00 ms | 1537.37 ms |
| Fixed text, literal operators and constant records | 408.49 ms | 1625.10 ms |
| Optional collection metadata | 368.35 ms | 1474.09 ms |
| Ordering, callback specialization and counted updates | 389.26 ms | 1659.27 ms |
| Generic attribute evaluation and static value reuse | 403.40 ms | 1667.62 ms |
| Inverse AES rounds and IGE (11 runs) | 370.58 ms | 1486.21 ms |
| UTF-16 and conditional vector reductions (11 runs) | 400.79 ms | 1529.63 ms |
| Attribute queries, borrowed cursor copies and SQLite record codec (9 runs) | 424.57 ms | 1565.46 ms |
| SQLite queries, WAL and command batches (9 runs) | 526.85 ms | 1703.28 ms |
| Incremental B-tree changes (9 runs) | 496.83 ms | 1533.56 ms |
| Foreign keys and moving window statistics (9 runs) | 526.51 ms | 1545.20 ms |
| Reusable insert mapping for statement batches (9 runs) | 553.17 ms | 1617.56 ms |
| Shared owner references, subqueries and recursive joins (9 runs) | 553.50 ms | 1545.72 ms |
| JSONB, SQL formatting and update joins (11 paired runs) | 542.83 ms | 1512.18 ms |
| Streaming B-tree builder and vacuum (9 runs) | 550.66 ms | 1502.39 ms |
| SQLite schema changes and trigger binding (9 runs) | 575.46 ms | 1524.72 ms |
| Before SQLite statistics and query plans (9 paired runs) | 589.20 ms | 1485.61 ms |
| With SQLite statistics and query plans (9 paired runs) | 553.99 ms | 1452.40 ms |
| Before row comparisons and partial index planning (24 pairs) | 609.09 ms | 1613.84 ms |
| With row comparisons and partial index planning (24 pairs) | 607.70 ms | 1613.72 ms |
| Before TEMP and ATTACH (24 pairs) | 567.50 ms | 1500.98 ms |
| With TEMP and ATTACH (24 pairs) | 565.67 ms | 1499.78 ms |
| Before decimal statistics and rank selection (9 pairs) | 673.60 ms | 1643.56 ms |
| With decimal statistics and rank selection (9 pairs) | 672.75 ms | 1700.08 ms |
| Previous driver on identical sources (7 pairs) | 749.68 ms | 1790.72 ms |
| Conditional manifests and Git dependencies (7 pairs) | 688.22 ms | 1747.63 ms |
| Recursive callback types (7 paired runs) | 621.67 ms | 1608.32 ms |
| Module arguments, indexed attribute catalogs and streaming checksums (7 paired runs) | 610.39 ms | 1558.23 ms |
| Generic virtual methods and borrowed owner variants (11 identical-source pairs) | 595.69 ms | 1529.94 ms |
| Optional callbacks and borrowed fixed arrays (24 identical-source pairs) | 669.04 ms | 1721.78 ms |
| Independent file handles and mapped WAL writes (9 paired runs) | 651.77 ms | 1679.91 ms |
| Before optional field narrowing (9 identical-source pairs) | 591.94 ms | 1497.11 ms |
| With optional field narrowing (9 identical-source pairs) | 591.88 ms | 1498.25 ms |
| Before indexed queue insertion (9 pairs) | 625.56 ms | 1556.47 ms |
| With indexed queue insertion (9 pairs) | 598.55 ms | 1516.19 ms |
| Before oneof defaults and optional patterns (9 identical-source pairs) | 632.73 ms | 1555.81 ms |
| With oneof defaults and optional patterns (9 identical-source pairs) | 633.68 ms | 1558.95 ms |
| Before view contracts and assertion proofs (9 identical-source pairs) | 611.37 ms | 1557.46 ms |
| With view contracts and assertion proofs (9 identical-source pairs) | 603.20 ms | 1511.24 ms |
| Before implicit calls and optional slice borrows (15 identical-source pairs) | 660.15 ms | 1736.97 ms |
| With implicit calls and optional slice borrows (15 identical-source pairs) | 683.37 ms | 1672.21 ms |
| Before tracking stored optional views (13 identical-source pairs) | 616.62 ms | 1583.99 ms |
| With backing loans for stored optional views (13 identical-source pairs) | 625.49 ms | 1570.42 ms |
| Before retaining virtual effect declarations (11 identical-source pairs) | 594.81 ms | 1509.23 ms |
| With virtual effect declarations (11 identical-source pairs) | 595.03 ms | 1505.90 ms |
| Before method contract scopes (11 identical-source pairs) | 599.85 ms | 1545.05 ms |
| With method and receiver bindings in contracts (11 identical-source pairs) | 595.23 ms | 1541.17 ms |
| Before constant type tests and generic metadata (15 identical-source pairs) | 599.41 ms | 1530.92 ms |
| With constant type tests and generic metadata (15 identical-source pairs) | 600.36 ms | 1516.29 ms |
| Before managed field swaps (15 alternating pairs) | 702.33 ms | 1727.43 ms |
| With managed field swaps (same sources, 15 alternating pairs) | 690.53 ms | 1714.30 ms |
| Before optional owner projection (15 alternating pairs) | 625.31 ms | 1577.59 ms |
| With optional owner projection (same sources, 15 alternating pairs) | 624.82 ms | 1555.75 ms |
| Before import path collision checks (11 alternating pairs) | 596.93 ms | 1560.94 ms |
| With on-demand file and folder checks (same sources) | 603.52 ms | 1565.75 ms |
| Before general partition bounds (11 alternating pairs) | 627.24 ms | 1624.56 ms |
| With division and pivot bounds (same sources) | 632.01 ms | 1617.89 ms |
| Before dead loop deletion (7 identical-source pairs) | 963.31 ms | 1918.22 ms |
| With dead loop deletion (same sources) | 990.79 ms | 1940.39 ms |
| Before field and scaling proofs for recursion (6 pairs on `d1c7f759`) | 973.18 ms | 2038.88 ms |
| With those proofs and raw pointer invalidation (same sources) | 956.37 ms | 1926.16 ms |

At `-O1`, seven separate pairs measured 1309.88 → 1291.63 ms for the
compiler object. The fast path spent 8.50 ms building SSA for 191 functions.

The baseline for the file handle and WAL measurements was 666.95 ms
and 1685.12 ms on the same compiler sources.

Pass another compiler path after `-timings` to alternate the order of two
builds on identical sources. On `1ebe794f`, 11 paired samples before and
after local vector packing and NEON shuffle selection measured 178.86 →
171.81 ms for the library and 1458.99 → 1412.57 ms for the compiler.
On the same source snapshot, 11 pairs before and after the pattern and
constant borrow changes measured 165.96 → 163.74 ms and 1396.45 → 1381.41 ms.
Nine pairs around disjoint slice arguments measured 162.90 → 161.97 ms
and 1417.05 → 1390.31 ms. Analysis and lowering stayed near 977 ms.
Seven pairs before and after fixed text on identical input measured
361.04 → 361.51 ms and 1457.82 → 1458.47 ms.
For the ordering changes, seven pairs on identical sources measured
357.65 → 356.54 ms and 1484.31 → 1459.47 ms.
For generic attribute evaluation, 25 alternating library checks on the same
sources measured 353.09 → 350.35 ms and 1082 → 1073 million CPU cycles.
The first seven runs with IGE measured 567.29 and 1822.92 ms. With the
same compiler binary, 19 alternating library checks showed a median
paired change of +0.35% in CPU cycles and −0.03% in analysis time.

### Storage in compiler builds

Run `atl bench -O2 -verify-ir -raw -count 3 atl-benchmarks/common/compiler/storage_bench.atl`.
Windows AMD64, CPU 4, six interleaved batches per compiler. Medians in ms.

| Workload | Before | Bulk record clears | Also coalesce private record copies |
|---|---:|---:|---:|
| Reset and refill 10,000 tables | 149.99 | 16.19 | 16.27 |
| Enqueue and read 1,048,576 records | 33.60 | 32.44 | 11.05 |

All three returned checksums 49995000 and 4428136448. On identical
compiler sources the second change eliminated 1,825 record copies.
In nine alternating pairs, the median paired difference was −8.10% for
the compiler object build (7 of 9 faster) and −0.76% for the library
check (6 of 9 faster). The latter was within run-to-run variation.

### Conditional flow

Generate the inputs once, then compile individual files. `-timings` reports
analysis and lowering together. Both commands use fresh compiler processes.

```powershell
atl run -O2 atl-benchmarks/common/compiler/flow.atl -- .local-tmp/flow
atl check -timings .local-tmp/flow/left_128.atl
atl obj -O2 -timings -o .local-tmp/flow.o .local-tmp/flow/locals_4096_1.atl
```

Windows AMD64, CPU 4, medians in ms. Each condition file has 4,096 dynamic
operands, alternating conjunctions and disjunctions. Seven alternating
pairs before and after incremental refinement and first-write snapshots.

| Grouping, width 128 | Leaf visits | Check | Object |
|---|---:|---:|---:|
| Left | 264,224 → 8,192 | 12.65 → 5.15 | 21.04 → 12.81 |
| Balanced | 18,464 → 8,192 | 5.33 → 5.21 | 12.99 → 12.91 |
| Right | 8,192 → 8,192 | 5.26 → 5.12 | 14.20 → 13.54 |

All shapes now visit 8,192 leaves at each width from 8 to 128. At
width 8, check times were 6.7–7.2 ms with either implementation.

A separate three-pair comparison isolates first-write snapshots. Each
case has 128 branches. The 4,096-local cases also have a parameter
narrowed by every condition. Each saved record occupies 288 bytes.

| Locals, assignments per arm | Saved records | Check | Object |
|---|---:|---:|---:|
| 16, 16 | 4,352 → 4,352 | 6.43 → 6.46 | 11.26 → 10.58 |
| 4,096, 0 | 1,048,832 → 256 | 63.60 → 25.50 | 74.82 → 36.04 |
| 4,096, 1 | 1,048,832 → 512 | 58.68 → 24.37 | 71.56 → 43.81 |
| 4,096, 16 | 1,048,832 → 4,352 | 182.39 → 114.13 | 180.08 → 110.64 |

Six alternating rebuild pairs on the same inputs measured a median
paired change of −3.35% for the library check and +0.28% for the
compiler object build. The latter was within run-to-run variation.

Retiring temporary operands before invalidating a write reduced the
4,096-local, 16-write case further. In seven new alternating pairs on
identical sources, analysis took 81.28 → 25.55 ms for check and
96.20 → 40.00 ms for object. With no writes the medians changed by
less than 1 ms.

### Control flow and ARM64 output

```powershell
atl bench -O2 -verify-ir -raw -count 3 atl-benchmarks/common/compiler/graph_bench.atl
```

Median of nine Windows AMD64 samples in ms for 20,000 graph builds.
The same 32 labels and 61 edges are placed early or late in a program.

| First label | Global indexing | Function-local indexing |
|---|---:|---:|
| 1 | 18.16 | 16.92 |
| 400,001 | 25.08 | 16.84 |

Separate Linux ARM64 compiler builds at `-O2 -verify-ir`, identical
sources within each comparison. Fixed-width transfers reduced generic
move calls from 3,252 to 186 and generic zero calls from 1,033 to
108. Code size fell by 12,636 bytes. Folding zero branches added
35,245 `CBZ`/`CBNZ` instructions and saved 145,440 bytes.

| ARM64 selection | Code bytes | Change |
|---|---:|---:|
| Across argument and result transfers | 3,524,220 → 3,374,276 | −4.25% |
| Across simple loads and stores | 3,376,292 → 3,101,736 | −8.13% |
| Fused multiply and unused flags | 3,103,864 → 3,064,108 | −1.28% |

The first comparison eliminated 37,445 full-width moves. The second
preserved memory order and reduced adjacent load and unsigned extension
pairs from 1,359 to 45. The third added 4,098 fused operations and reduced
flag-setting adds and subtracts from 19,018 to 1,811. Each row measures
its own compiler revision.

### Computed type aliases

Windows AMD64, CPU 4, thirteen alternating pairs on identical sources.
With constant expressions enabled in `smallest_typeof`, the median
library check moved from 965.03 to 975.93 ms and the compiler object
build from 1912.53 to 1901.20 ms. Parsing took 153.49 → 151.41 ms and
217.01 → 214.96 ms respectively. A shorter run showed larger differences
in the opposite direction. These results show no consistent speed change.

### Native stack analysis

Add `-stack` after `-timings` in the rebuild command to measure
`stack-report -O2 -all src/stdlib` and `stack-report -O2 src/compiler`.
Both emit machine code and write the report. The stack timer measures
graph collection, solving and verification. Collecting argument facts
is part of lowering.

Windows AMD64, CPU 4, seven alternating pairs after warmup. Median
report time and stack phase in milliseconds on identical sources.

| Proof | Stdlib report | Stack phase | Compiler report | Stack phase |
| --- | ---: | ---: | ---: | ---: |
| Halves | 1309.16 | 4.73 | 1695.35 | 7.61 |
| General division and pivots | 1365.98 | 5.44 | 1786.41 | 7.38 |
| Before combining independent recursion bounds | 1393.57 | 8.74 | 1986.61 | 12.31 |
| With independent bounds | 1372.45 | 9.08 | 1998.15 | 12.43 |

For the last pair the normal library check and compiler object build
measured 1027.08 → 1001.62 ms and 1849.37 → 1879.54 ms. The object
build spent 12.19 → 12.14 ms in stack analysis. The largest shift was
in lowering, including 19 ms in the middle end.

Use `-check` in place of `-stack` to run `check -all src/stdlib` and
`check src/compiler`. Both default to `-O1`. Windows AMD64, CPU 4, seven
alternating pairs on identical sources after warmup. Both compilers
enforce native stack bounds. Times include process startup.

| Source checking | Stdlib | Compiler |
| --- | ---: | ---: |
| Separate semantic and physical passes | 1423.83 ms | 1754.60 ms |
| Reuse verified bodies and check remaining declarations | 955.77 ms | 1259.84 ms |

### Windows stack probes

Run `atl run -O3 common/stack/windows.atl` from the benchmark root.
Each column uses a fresh worker. Numbers are committed bytes at 4 KiB
resolution, including native and ATL frames. The main thread includes
argument parsing, temp files and command setup. These observations inform
trusted FFI contracts and cannot prove a vendor-wide maximum.

Windows AMD64, 16 fresh processes per mode. Debug and O3 had the same
peaks. An idle worker used 8 KiB and a 128 KiB calibration frame reached
132 KiB. Resolver and certificate workloads reached 24 KiB, process
creation 20 KiB, file mapping, random and sockets 12 KiB. Replacing the
fixed UTF-16 program path buffer with a short buffer and retries reduced
the main peak from 72 to 16 KiB.

## Global initializer order

Windows AMD64, 11 samples of `atl check -timings`. Sum of median resolve
and analysis/lowering times in ms. The reverse chain is also used to
compute a fixed array length before ordinary global checking.

| Constants | Forward | Reverse | Shared dependency | Array layout |
| ---: | ---: | ---: | ---: | ---: |
| 1,024 | 1.07 | 1.07 | 1.18 | 1.63 |
| 4,096 | 4.24 | 4.36 | 4.79 | 7.15 |
| 16,384 | 21.49 | 26.64 | 28.14 | 36.27 |

With identical sources, 11 alternating rebuild pairs before and after
dependency ordering gave 244 → 256 ms for stdlib and 1,490 → 1,458 ms for
the compiler object. Stdlib wall times varied from 222 to 342 ms. Its
median resolve and lowering times each increased by less than 1 ms.

## Dependent method requirements

Windows AMD64, 12 alternating pairs after warmup, `1da9ff94` → indexed
parser scopes, iterative dependency ordering and direct proof argument slots.
Each chain has one source plus N dependent clauses. Both source orders
express the same constraint. Times are medians for `atl check -timings`.

| N | Clause order | Parse ms | Resolve ms | Analyze + lower ms | Wall ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 256 | forward | 4.56 → 4.24 | 0.69 → 1.07 | 8.40 → 8.86 | 20.91 → 21.59 |
| 256 | reverse | 4.72 → 3.92 | 1.13 → 0.94 | 9.32 → 8.59 | 23.22 → 21.20 |
| 1,024 | forward | 20.59 → 5.52 | 1.76 → 2.50 | 25.00 → 18.47 | 54.80 → 33.85 |
| 1,024 | reverse | 20.59 → 5.43 | 7.58 → 2.52 | 24.84 → 18.71 | 60.34 → 34.25 |
| 4,096 | forward | 257.05 → 11.43 | 6.70 → 7.49 | 167.38 → 56.69 | 439.79 → 83.70 |
| 4,096 | reverse | 253.15 → 11.49 | 115.24 → 7.55 | 167.60 → 57.35 | 544.42 → 84.43 |

At 4,096 terms, nine runs of `--only bounds` gave median wall times of
69.23 ms for reverse parameter bounds, 42.61 ms for repeated dependent
clauses, 17.77 ms for a flat intersection and 17.92 ms for a flat union.
These cases previously hit a depth limit.

`--only aliases` shares the previous alias between two alternatives at
each level and reads a method with an associated return type. With shared
lookup and substitution, median analysis and lowering times for depths
8, 12 and 15 went from 4.17, 16.46 and 125.09 ms to 3.57, 3.49 and 3.54 ms
respectively (12 alternating pairs on the same machine).

## Source loading and proofs

Windows AMD64, `atl obj -O2 -timings`, alternating pairs after warmup.
For `--only sdk`, `ac7a9ffe` → demand-loaded methods, 17 pairs. Counts
include the application file. Each method uses its ATL definition.

| Expression | Source files | Generic instances | Wall ms |
| --- | ---: | ---: | ---: |
| `unchecked(a + b)` | 1 → 1 | 0 → 0 | 8.61 → 8.69 |
| User method | 29 → 2 | 41 → 0 | 15.20 → 9.02 |
| `a.wrap_add(b)` | 29 → 3 | 41 → 0 | 15.03 → 9.66 |
| `float32(1.5).bits()` | 36 → 5 | 41 → 1 | 15.69 → 9.44 |
| `"abc".len` | 29 → 3 | 41 → 0 | 14.91 → 9.11 |

Moving integer bit operations from built-ins to ATL loads one additional
source file (2 → 3). In 21 `--only sdk` pairs, median ms for rotate, scan
and reverse went from 9.71 → 10.48, 9.56 → 10.79 and 9.13 → 10.38.
Program code stayed at 54, 54 and 38 bytes. Compiling the same compiler
source against each SDK at `-O1` took 749.22 → 758.01 ms over 15 pairs,
including 377.19 → 384.58 ms for analysis and lowering.

`--only receivers` repeats a static call through a 64-link alias alongside
one unrelated declaration per call. Load and parse medians in ms over
11 pairs. The control spells `int32` directly in the same workload.

| Calls | Alias before indexing | Alias with cached paths | Direct with indexing |
| ---: | ---: | ---: | ---: |
| 64 | 5.78 | 1.41 | 1.37 |
| 256 | 50.41 | 1.85 | 1.65 |
| 1,024 | 697.26 | 2.94 | 2.61 |

`--only scopes` checks nested type lookup across siblings of one owner
and across separate owners declaring the same child name. Medians over
17 pairs, comparing a file scan per lookup with indexed enclosing scopes.

| Nested types | Siblings, load + parse ms | Separate owners, load + parse ms |
| ---: | ---: | ---: |
| 64 | 0.95 → 0.76 | 0.83 → 0.77 |
| 256 | 4.54 → 1.29 | 1.90 → 1.37 |
| 1,024 | 53.89 → 3.82 | 12.85 → 4.12 |

The `fields` case pairs N fields with N methods, each taking one argument.
Over 17 alternating pairs, enforcing parameter and field name conflicts
changed resolution from 0.22 → 0.23 ms at 64, 0.62 → 0.65 ms at 256,
and 2.21 → 2.31 ms at 1,024. Wall time at 1,024 was 14.34 → 14.27 ms.

`--only arrays` varies the number of distinct fixed extents at a constant
number of uses. Median type resolution over 16 pairs, comparing per-element
chains with a hash index. On the same pinned compiler sources, median O2
self-compilation took 970 → 953 ms, within run-to-run variation.

| Type uses | One extent, ms | Distinct extents, ms |
| ---: | ---: | ---: |
| 256 | 0.47 → 0.46 | 0.73 → 0.49 |
| 1,024 | 1.56 → 1.66 | 5.68 → 1.85 |
| 4,096 | 6.66 → 6.61 | 76.42 → 6.85 |

`--only switches` compares linear checking and text comparisons with
indexed checking and shared dispatch. Medians over 23 pairs at 1,024 arms.
Object size includes the lookup data.

| Switch key | Analyze + lower, ms | Wall ms | Object bytes |
| --- | ---: | ---: | ---: |
| `int32` | 1.28 → 0.82 | 11.08 → 10.75 | 16,120 → 16,136 |
| `string` | 9.23 → 0.99 | 21.79 → 11.21 | 43,728 → 12,158 |

`--only relations` proves the final subtraction through a chain of field
comparisons. The join uses opposite orders on two branches. Medians for
analysis and lowering in ms, before and after indexing relations and
deduplicating joins, 13 pairs.

| Chain | 64 | 256 | 1,024 |
| --- | ---: | ---: | ---: |
| `@always` | 0.27 → 0.24 | 0.85 → 0.27 | 9.85 → 0.35 |
| Branches | 0.69 → 0.64 | 2.90 → 1.74 | 23.94 → 5.21 |
| Join | 1.19 → 1.00 | 5.53 → 3.08 | 53.45 → 11.84 |

`--only returns` keeps all indices live until the last lookup, then reads
each element with brackets. Windows AMD64, 12 alternating pairs, `4230a711`
→ staged postconditions, indexed write checks and grouped liveness.
Times are median wall ms including process startup. Both builds produced
the same object sizes and SSA value counts.

| Live indices | 64 | 256 | 1,024 | 3,072 |
| --- | ---: | ---: | ---: | ---: |
| Direct | 12.79 → 13.38 | 19.39 → 16.92 | 57.71 → 32.83 | 299.05 → 78.73 |
| Fallible | 13.62 → 13.87 | 24.08 → 20.37 | 111.95 → 48.20 | 731.59 → 133.48 |

At 3,072 fallible calls, analysis and lowering took 645.82 → 100.38 ms
and register allocation took 54.44 → 2.88 ms. Compiling the compiler
itself at `d96b1963`, `-O1`, took 702 → 711 ms over 13 pairs.

`--only index_joins` tests a final bracket read after choosing a forward or
reverse index. Analysis and lowering in ms before and after reusing shared
proofs, 10 alternating pairs on Windows AMD64. All cases emitted the same
number of code bytes. At 1,024 distinct indices sharing a single length,
total compilation time fell from 106 to 40 ms.

| Arms | Shared length | Switch | Chained choices |
| ---: | ---: | ---: | ---: |
| 64 | 1.77 → 1.46 | 1.77 → 1.74 | 2.38 → 2.20 |
| 256 | 9.56 → 4.31 | 3.22 → 2.97 | 5.98 → 5.71 |
| 1,024 | 87.19 → 19.83 | 8.38 → 7.89 | 20.90 → 20.17 |

`--only guards` compares against `9d84e447` over 15 pairs. At 1,024 guarded
eight-byte reads, eliminated checks rose from 1,024 to 2,048 and wall time
fell from 75.31 to 64.27 ms. Sibling branches each one byte short kept
all checks (51.46 → 45.60 ms). At 64 reads both took about 0.4 ms longer.

`--only offsets` keeps every bound on a shared length live. Medians for
analysis and lowering over 13 pairs, one cached result per place → reuse
at shared comparison paths. At 256 and 1,024 direct offsets, profiling
counted 70,398 → 3,704 and 1,068,931 → 15,225 comparison visits.

| Offsets | Direct ms | Saved difference ms | Three-byte slice ms |
| ---: | ---: | ---: | ---: |
| 64 | 1.98 → 1.85 | 2.04 → 2.15 | 2.49 → 2.43 |
| 256 | 8.97 → 6.49 | 8.28 → 8.44 | 10.07 → 10.11 |
| 1,024 | 66.66 → 27.45 | 45.26 → 46.71 | 50.83 → 50.42 |

`--only reservations` appends to a borrowed buffer of unknown length.
Median analysis and lowering time over 15 alternating pairs, before
and after indexing affected facts and separating equality edges. At
1,024 extensions, profiling counted 1,047,594 → 30 visits while looking
up equivalent operands. Emitted code size stayed the same.

| Calls | Append a byte, ms | Extend with a slice, ms |
| ---: | ---: | ---: |
| 64 | 3.01 → 2.92 | 2.07 → 1.98 |
| 256 | 6.28 → 4.89 | 5.43 → 3.44 |
| 1,024 | 32.45 → 14.22 | 47.46 → 11.57 |

`--only output` compares compiler-dispatched printing with source-defined
`@each` calls and static case names. Windows AMD64, 21 alternating pairs.
The single literal loaded 28 → 45 source files, including unused formatters.

| Output | Wall ms | Program code bytes |
| --- | ---: | ---: |
| One literal | 15.31 → 17.14 | 2,204 → 2,204 |
| Mixed values | 21.96 → 19.36 | 3,004 → 3,020 |
| 257-case tagged union | 24.27 → 18.59 | 13,532 → 2,316 |

`--only payloads` compares a combined formatter and destructor with
independently reachable callbacks. Windows AMD64, 17 alternating pairs,
1,024 distinct types of identical layout. Each custom `repr` contains
a different literal. The custom drop case instantiated 1,028 → 2 generic
functions. The final row prints boxes whose types have no formatter.

| Operation | Wall ms | Code bytes | Constant bytes |
| --- | ---: | ---: | ---: |
| Typed results | 29.33 → 29.66 | 42,038 → 42,038 | 0 → 0 |
| Inspect with `get<T>()` | 83.57 → 66.82 | 201,673 → 135,670 | 49,146 → 0 |
| Box and drop | 77.78 → 62.09 | 184,729 → 119,116 | 49,146 → 0 |
| Box and drop with custom `repr` | 136.98 → 73.66 | 283,069 → 119,116 | 41,016 → 0 |
| Box and print | 98.44 → 84.15 | 237,833 → 172,268 | 50,184 → 1,024 |

Separating payload storage from rendering reduced SDK inputs for
`get<T>()` and drop from 44 to 16 files. At 64 types median wall time
was 20.90 → 16.53 ms for inspection and 20.71 → 16.59 ms for drop.
At 1,024 types the respective times were 65.89 → 66.73 and
63.23 → 53.95 ms. Windows AMD64, `-O2`, 17 alternating pairs.

### Callback grouping and aggregate literals

Windows AMD64, `-O2`, 13 alternating pairs per comparison. `callbacks`
groups handlers by signature in two passes. `initializers` supplies
required fields in reverse order and leaves one scalar default. It
compares a linear search per field with a shared initializer index
and direct stores for small numbers of missing fields.

| Phase, median ms | 256 | 1,024 | 4,096 | 4,096 whole build |
| --- | ---: | ---: | ---: | ---: |
| Effects, distinct signatures | 0.209 → 0.126 | 1.722 → 0.601 | 21.756 → 4.227 | 161.83 → 145.74 |
| Effects, shared signature | 0.101 → 0.094 | 0.407 → 0.399 | 3.103 → 2.767 | 133.88 → 132.51 |
| Analyze and lower, partial literal | 1.16 → 0.61 | 13.68 → 2.12 | 150.94 → 6.67 | 173.80 → 26.68 |
| Analyze and lower, complete literal | 0.72 → 0.54 | 1.74 → 1.68 | 6.85 → 6.62 | 28.42 → 26.52 |

At 4,096 fields the partial literal produces 37,420 → 41,035 code
bytes and 16,405 → 0 constant bytes. Both callback cases still emit
294,966 bytes of code at 4,096 handlers.

### Ownership through forward references

`--only lifetimes` builds a chain of lists ending in a thread-bound
owner. Windows AMD64, `-O2`, 11 alternating pairs on the same sources.
Median type resolution in ms, full rescans → worklist.

| Containers | Parent declared first | Child declared first |
| ---: | ---: | ---: |
| 64 | 1.74 → 1.57 | 1.47 → 1.57 |
| 256 | 9.97 → 6.04 | 6.14 → 5.98 |
| 1,024 | 86.57 → 22.40 | 21.78 → 22.00 |

At 1,024 containers, whole builds took 108.20 → 43.63 ms with the
parent first and 43.54 → 43.35 ms in reverse order.

## Compiler building itself

Windows AMD64, `-O1`, separate paired comparisons on the same compiler
source. Classifying modifiers once reduced median wall time from 835 to
780 ms (11 pairs). Indexing file boundaries by token reduced it from 849
to 790 ms (15 pairs). Each comparison produced byte-identical objects.

Windows AMD64, `-O1`, 17 alternating pairs compiling the same 534 files
before and after compile-time type names and demand-driven boxed payload
operations. Median wall time was 726.9 → 729.7 ms, analysis and lowering
364.8 → 365.8 ms, and object size 3,872,219 → 3,872,791 bytes.

Windows AMD64, `-O1`, 17 alternating pairs compiling 526 files before
and after entry snapshots, sum contracts and indexed proofs. Median wall
time was 721.6 → 736.7 ms, analysis and lowering 364.4 → 375.0 ms, and
object size 3,789,991 → 3,785,431 bytes.

Windows AMD64, `-O2`, the same 526 ATL source files in every pair.
Rows are independent alternating runs. Medians include process startup
for wall time. The first two rows use 15 and 11 pairs respectively,
the third uses 13.

| Change | Wall ms | Analyze + lower ms | Object bytes |
| --- | ---: | ---: | ---: |
| ATL flag methods and bit tests | 1,170 → 1,160 | 818 → 816 | 3,423,039 → 3,422,463 |
| Byte writers, bounded loops and small transfers | 1,271 → 1,186 | 879 → 832 | 3,422,463 → 3,421,295 |
| Constant offsets and saved differences | 1,129 → 1,100 | 797 → 772 | 3,421,295 → 3,421,295 |

Windows AMD64, `-O1`, 12 alternating pairs before and after the bitwise
range and copy forwarding changes, compiling the same `d96b1963` sources.
Median wall time was 681.3 → 679.9 ms and analysis and lowering took
329.3 → 325.0 ms. Object size was 3,736,445 → 3,708,901 bytes.

Windows AMD64, `-O1`, 12 alternating pairs from `db653390` through the
array mask and index proof changes. Both compiled the `db653390` sources
with the unused `raw.compare_mask` declaration removed. Median wall time
was 670.3 → 669.4 ms, analysis and lowering 321.8 → 320.5 ms, object
size 3,739,155 → 3,740,403 bytes.

Windows AMD64, ATL-only `-O1`, 12 alternating pairs building `dd39995e`.
From `56f918ee` to the optional payload and range proof changes, median
wall time was 666.8 → 652.6 ms, analysis and lowering 313.2 → 307.3 ms,
and object size 3,753,633 → 3,738,273 bytes.

Windows AMD64, `75242f6f` → v0.0.16, both compiling the `75242f6f` tree.
24 paired samples after warmup, alternating which compiler ran first.

| Self-build | Wall ms | Analyze + lower ms | Object bytes |
| --- | ---: | ---: | ---: |
| Release | 487.2 → 483.3 | 211.5 → 207.9 | 3,048,722 → 3,045,370 |
| Debug | 433.1 → 440.2 | 185.5 → 182.8 | 4,067,190 → 4,067,190 |

At `-O2` on the `2e973c8b` source fixture, `2e973c8b` → indexed receiver
lookup and aggregate return forwarding took 744.1 → 733.0 ms over 17 pairs.
The object grew from 3,049,750 to 3,059,140 bytes.

### Post-v0.0.14 comparison

Uncached source to object including startup and output, 31 samples on
Windows and 15 on Linux. The allocation pass runs separately. Release
defaults to `-O1` and debug to `-O0`.

| Self-build | Windows | Linux |
| --- | ---: | ---: |
| Release wall, ms | 153.61 → 264.86 | 466.96 → 830.56 |
| Debug wall, ms | 166.18 → 276.69 | 521.39 → 852.09 |
| Load + parse, ms | 47.34 → 72.21 | 122.43 → 196.47 |
| Resolve, ms | 4.95 → 8.03 | 20.99 → 33.45 |
| Analyze + lower, ms | 100.68 | 379.33 |
| Storage rewrite, ms | 13.56 | 33.58 |
| Allocate, ms | 14.24 | 37.34 |
| Select, ms | 11.13 | 37.88 |
| Peephole, ms | 7.60 | 22.87 |
| Encode, ms | 8.04 → 12.91 | 33.40 → 52.46 |
| Serialize object, ms | 0.49 → 0.85 | 4.10 → 5.73 |
| Heap requests | 4,836 → 7,890 | 4,781 → 7,996 |
| Requested MiB | 112.55 → 200.57 | 108.33 → 200.86 |
| Release object, bytes | 1,476,425 → 2,149,879 | 1,703,952 → 2,433,928 |

### Optimization levels

Fixed compiler and sources, release ABI, one warmup and rotating order
across all five levels. Separate run with 13 Windows and seven Linux samples.

| Level | Windows ms | Linux ms | Windows object bytes | Linux object bytes |
| --- | ---: | ---: | ---: | ---: |
| `-O0` | 243.12 | 708.95 | 2,373,269 | 2,696,840 |
| `-O1` | 266.87 | 825.53 | 2,149,879 | 2,433,928 |
| `-O2` | 407.60 | 1253.29 | 2,084,187 | 2,367,776 |
| `-O3` | 417.46 | 1248.66 | 2,091,125 | 2,374,168 |
| `-Os` | 406.58 | 1180.00 | 2,041,895 | 2,328,432 |

## Build an application

Change one seed in a 32-file application with 2,048 functions. Check the
executable after each build. Wall ms for **changed / unchanged / repeat**,
including startup and linking. 16 Windows and five Linux samples.

| Build | Windows | Linux | Windows / Linux KiB |
| --- | ---: | ---: | ---: |
| ATL release | 54.2 → 64.0 / 13.1 → 13.4 / 12.1 → 13.0 | 115.3 → 132.3 / 5.3 → 5.4 / 5.4 → 4.7 | 186.5 / 188.3 |
| Go release | 1,247.0 / 250.6 / 181.6 | 2,331.2 / 124.9 / 117.5 | 2,047.0 / 2,076.2 |
| Rust release | 1,222.7 / 96.3 / 97.5 | 2,664.9 / 45.9 / 47.5 | 250.0 / 561.4 |
| ATL debug | 52.1 → 65.9 / 14.7 → 15.4 / 14.8 → 15.5 | 129.3 → 145.0 / 5.7 → 6.3 / 5.5 → 6.2 | 627.3 / 516.5 |
| Go debug | 1,163.0 / 301.2 / 182.2 | 1,565.8 / 113.3 / 109.2 | 2,364.5 / 2,382.1 |
| Rust debug | 783.5 / 106.5 / 100.6 | 811.2 / 41.9 / 42.5 | 461.0 / 5,070.5 |

## Game iteration and the module cache

Windows AMD64, i5-11300H. Each edit changes the application seed or the
compiler's version output. Every build writes a new executable path. Run the
edited binary and require byte-identical unchanged and empty-cache builds.

`75242f6f` → v0.0.16, pinned `75242f6f` sources, 16 alternating pairs
after warmup. The first builder after each edit can spend longer reading
sources, so give each compiler the first turn equally often.

| Workload | Edited ms | Unchanged ms | Empty cache ms |
| --- | ---: | ---: | ---: |
| Application `-O1` | 67.1 → 65.8 | 13.6 → 13.6 | 100.9 → 101.1 |
| Compiler `-O1` | 392.5 → 398.4 | 37.5 → 37.7 | 613.5 → 594.1 |
| Application `-O2` | 76.9 → 76.0 | 13.7 → 13.8 | 135.8 → 133.1 |
| Compiler `-O2` | 449.3 → 438.3 | 37.2 → 37.3 | 935.9 → 930.5 |

Both builds reused 2,095 native bodies on the application edit and 2,941
on the compiler edit. The latter also reused 490 parsed files and, at
`-O2`, 3,204 optimized functions. Analysis and lowering still took
247 ms of the v0.0.16 compiler edit at `-O2`.

### Syntax reuse across SDK imports and directives

Windows AMD64, `-O2`, pinned `2e973c8b` inputs, 16 alternating pairs.
The baseline reparsed primitive declarations and every file containing
`#`. Both builds checked module options and regenerated identical outputs
after changing the destination path. Times are medians in ms.

| Edit | Parsed files reused | Load + parse | Edit total | Unchanged | Empty cache |
| --- | ---: | ---: | ---: | ---: | ---: |
| Application | 61 → 72 | 15.8 → 14.6 | 84.1 → 80.8 | 13.4 → 13.7 | 158.4 → 159.2 |
| Compiler | 482 → 602 | 84.0 → 78.4 | 445.6 → 439.3 | 37.1 → 37.2 | 942.4 → 958.3 |

The compiler edit reused 3,425 optimized functions and 3,134 native bodies
in both builds. Analysis and lowering took 249 ms with the extra syntax hits.

### Whole-build cache → module cache

Seven samples after warmup on one pinned source tree.

| Workload | Edited ms | Unchanged ms | Empty cache ms |
| --- | ---: | ---: | ---: |
| Application `-O1` | 64.4 → 65.9 | 14.5 → 15.0 | 67.5 → 100.8 |
| Compiler `-O1` | 333.4 → 259.8 | 31.2 → 32.8 | 335.4 → 423.4 |
| Application `-O2` | 80.6 → 72.4 | 13.9 → 13.4 | 81.3 → 129.2 |
| Compiler `-O2` | 510.8 → 295.0 | 31.2 → 33.3 | 497.2 → 681.3 |

The `-O2` compiler edit reused 444 parsed files, 2,437 optimized functions
and 2,424 native bodies. Writing the first cache cost 103 ms. Keep the
shared cache across game launches. Small `-O1` edits still pay for program
analysis, so the number of cache hits alone can overstate the benefit.

A second comparison uses the same AMD64 host and pins the compiler workload to
`ddd8db0e`. Medians of 15 runs at `-O1` before and after adding compile-time
field relations and successful arithmetic bounds. Both versions reused
460 parsed files and 2,491 native bodies on the compiler edit.

| Workload | Edited ms | Unchanged ms | Empty cache ms |
| --- | ---: | ---: | ---: |
| Application | 64.4 → 66.2 | 14.1 → 13.5 | 93.1 → 93.8 |
| Compiler | 280.3 → 280.8 | 34.6 → 33.2 | 435.6 → 443.1 |

## Optimized code

Identical operation counts and checksums required across all five
optimization levels. One warmup, 21 Windows and 15 Linux samples.
Nanoseconds per element, channel or source iteration, except `fixed`,
which reports one complete 256-step call. A known trip count lets the
compiler evaluate the repeated transformation at compile time.

| Kernel | Windows O1 | O2 | O3 | Os | Linux O1 | O2 | O3 | Os |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| invariant | 1.182 | 0.933 | 0.953 | 0.952 | 1.874 | 1.739 | 1.712 | 1.819 |
| small | 1.125 | 1.067 | 1.111 | 1.074 | 2.440 | 2.092 | 1.731 | 2.581 |
| array | 0.926 | 0.927 | 0.094 | 0.922 | 1.454 | 1.424 | 0.329 | 1.373 |
| adjacent | 1.863 | 1.871 | 0.113 | 1.880 | 3.223 | 3.197 | 0.281 | 3.931 |
| slice | 0.932 | 0.927 | 0.095 | 0.906 | 1.536 | 1.411 | 0.305 | 1.367 |
| channels | 0.272 | 0.273 | 0.225 | 0.285 | 1.617 | 1.659 | 0.276 | 1.769 |
| scale | 0.952 | 0.963 | 0.088 | 0.973 | 1.773 | 1.758 | 0.251 | 1.872 |
| motion | 1.578 | 1.572 | 0.131 | 1.572 | 4.305 | 4.086 | 0.401 | 4.091 |
| dot | 1.305 | 1.392 | 0.924 | 1.322 | 3.974 | 3.881 | 1.701 | 3.632 |
| reduce | 1.030 | 1.031 | 0.111 | 1.027 | 1.600 | 1.642 | 0.270 | 1.596 |
| bytes | 0.974 | 0.976 | 0.027 | 0.972 | 1.706 | 1.820 | 0.061 | 1.642 |
| composition | 1.346 | 1.055 | 0.960 | 1.054 | 3.613 | 3.151 | 2.426 | 3.017 |
| stride | 1.391 | 0.925 | 1.092 | 0.923 | 2.223 | 1.681 | 1.718 | 1.812 |
| fixed | 354.253 | 236.328 | 2.054 | 236.098 | 531.590 | 430.668 | 6.290 | 423.918 |
| variable | 1.389 | 0.922 | 0.412 | 0.920 | 2.031 | 1.690 | 0.593 | 1.653 |
| conditional | 0.949 | 0.944 | 0.960 | 0.943 | 2.458 | 1.359 | 1.448 | 1.552 |

## Scaling

Seven Windows and five Linux samples. SSA construction time in ms at
`-O2 -verify-ir` for 1,024 values or incoming edges. The independent
case assigns each value under a different condition and delays all reads.

| SSA pattern | Windows | Linux | Candidate phis | Retained phis |
| --- | ---: | ---: | ---: | ---: |
| early | 4.21 | 14.62 | 7 | 6 |
| late | 3.68 | 15.92 | 7 | 6 |
| branch | 5.44 | 17.17 | 1,033 | 1,030 |
| independent | 8.45 | 23.16 | 1,031 | 1,030 |
| fanin | 1.61 | 4.36 | 3 | 2 |

A paired Windows run on the independent case before and after sparse
join placement produced 1,050,631 → 1,031 candidates, 1,030 retained
joins and 275.13 → 6.25 ms of SSA construction time (seven pairs).

### Range proofs

Windows AMD64, `-O2`, 18 paired builds with the same inputs and SDK.
The demand pass starts at guards and comparisons, follows their inputs
and records visited IDs in a `BitSet`. Warm-up objects matched byte for
byte. Medians in ms, full inference → demand inference.

| Input | Range proofs | Whole build |
| --- | ---: | ---: |
| Independent × 1,024 | 1.320 → 0.824 | 94.30 → 93.40 |
| Branch × 1,024 | 1.138 → 0.426 | 44.50 → 42.12 |
| Fan-in × 1,024 | 0.233 → 0.254 | 16.00 → 16.12 |
| Compiler | 33.433 → 20.814 | 1,205.53 → 1,195.70 |

A separate 18-round comparison held demand inference fixed and varied
the storage of range facts. The compiler spent 18.59 ms in proofs with
rows, 18.67 ms with `SoAList` and 19.14 ms with borrowed columns.
Scattered accesses to several fields favored keeping rows here.

### Constructor cleanup

Constructor cleanup wall ms at `-O1`. Each initializer can fail. `middle`
consumes the earlier pending local while another remains live.

| Cleanup pattern | Windows 800 | Windows 1,600 | Linux 800 | Linux 1,600 |
| --- | ---: | ---: | ---: | ---: |
| fields | 19.38 | 32.23 | 37.48 | 70.08 |
| scoped | 28.66 | 62.15 | 61.18 | 121.19 |
| outer | 26.76 | 33.04 | 47.15 | 81.79 |
| consume | 17.40 | 28.76 | 26.86 | 44.86 |
| middle | 30.20 | 49.17 | 49.02 | 90.35 |

## Macro cost

Windows AMD64, 13 alternating pairs from `db653390` through indexed
parameter binding. Each of 2,048 calls in `wide` has its own 32-parameter
definition and reads parameters 31, 15 and 0. Median load and parse time
fell from 47.50 to 34.66 ms and wall time from 96.90 to 83.41 ms. The
single-parameter case took 23.03 → 23.45 ms to parse. All variants
produced byte-identical objects within each compiler.

Expand a constant or multiply-add expression 2,048 times. Each variant
must emit identical release objects. Times cover loading and parsing.
Heap totals cover the full build including resizes.

| Expansion | Windows ms | Linux ms | Windows requests | Windows MiB |
| --- | ---: | ---: | ---: | ---: |
| Plain | 12.63 → 14.28 | 35.80 → 40.65 | 2,377 | 41.79 |
| File constant | 12.94 → 15.59 | 36.52 → 42.20 | 2,395 | 42.27 |
| Entry constant | 12.79 → 15.50 | 38.67 → 42.42 | 2,395 | 42.27 |
| Function-like | 12.71 → 15.32 | 36.10 → 41.93 | 2,397 | 41.89 |

## Reproduce

From the ATL repository root. Use `--only project` without `--atl-only`
for cached external comparisons. For self-build comparisons, pass
`--fixture <pinned-src> --baseline <older-atl>`.

```sh
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only constraints --atl-only --samples 12 --out .local-build/perf/constraints.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only initializers --atl-only --samples 11 --out .local-build/perf/initializers.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only bounds --atl-only --samples 9 --out .local-build/perf/bounds.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only aliases --atl-only --samples 12 --out .local-build/perf/aliases.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only sdk --atl-only --samples 17 --out .local-build/perf/sdk.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only receivers --atl-only --samples 11 --out .local-build/perf/receivers.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only scopes --atl-only --samples 17 --out .local-build/perf/scopes.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only payloads --atl-only --samples 17 --out .local-build/perf/payloads.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only callbacks --atl-only --samples 13 --out .local-build/perf/callbacks.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only lifetimes --atl-only --samples 11 --out .local-build/perf/lifetimes.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only initializers --atl-only --samples 13 --out .local-build/perf/initializers.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only arrays --atl-only --samples 16 --out .local-build/perf/arrays.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only switches --atl-only --samples 23 --out .local-build/perf/switches.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only relations --atl-only --samples 13 --out .local-build/perf/relations.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only returns --atl-only --samples 12 --out .local-build/perf/returns.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only guards --atl-only --samples 15 --out .local-build/perf/guards.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only offsets --atl-only --samples 13 --out .local-build/perf/offsets.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only reservations --atl-only --samples 15 --out .local-build/perf/reservations.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only output --atl-only --samples 21 --out .local-build/perf/output.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only incremental --level O2 --atl-only --samples 7 --out .local-build/perf/incremental.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only self --atl-only --samples 31 --out .local-build/perf/compiler.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only project --atl-only --samples 16 --out .local-build/perf/project.json
python -B atl-benchmarks/tools/compiler.py --atl .local-build/toolchain/atl --only macros --atl-only --samples 7 --out .local-build/perf/macros.json
python -B atl-benchmarks/tools/optimizer.py --atl .local-build/toolchain/atl --build-src src --samples 13 --out .local-build/perf/levels.json
python -B atl-benchmarks/tools/optimizer.py --atl .local-build/toolchain/atl --samples 21 --out .local-build/perf/optimizer.json
python -B atl-benchmarks/tools/ssa.py --atl .local-build/toolchain/atl --cases late early independent branch fanin --sizes 128 256 512 1024 --samples 7 --out .local-build/perf/ssa.json
python -B atl-benchmarks/tools/pending.py --atl .local-build/toolchain/atl --sizes 200 400 800 1600 --samples 7 --out .local-build/perf/pending.json
```
