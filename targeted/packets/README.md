# Typed packets

Release builds. Arrows compare published ATL v0.0.7 results with v0.0.8.
Medians on Windows 11
(Core i5-11300H) and a Linux x64 VM. Compare within a host. Windows used
Go 1.27.4 and Linux used Go 1.27.1. Both used Rust 1.92.0-nightly (595b9a498).

## One packet

Each of 13 samples processes 50,000 packets with a nested point, UTF-8 text
and 16 integers. Decode creates a fresh value. Encode returns a fresh buffer.
The harness checks field totals and wire sizes.

JSON gives **ATL / Go v1 / Go v2 / Rust**. Other rows give **ATL / Rust**.
Go v2 uses `GOEXPERIMENT=jsonv2`. Rust uses Serde 1.0.218 and serde_json
1.0.139 for JSON and handwritten packet-specific Protobuf and binary codecs.
ATL uses the shared descriptor codecs. Allocation counts are per operation.

| Operation | Windows ns/op | Linux ns/op | Requests | Bytes |
| --- | ---: | ---: | ---: | ---: |
| JSON decode | 855.6 → 767.9 / 1,733.0 / 1,371.0 / 515.3 | 2,596.4 → 2,546.7 / 6,917.0 / 5,752.0 / 1,949.9 | 2 / 5 / 5 / 4 | 73 / 184 / 184 / 121 |
| JSON encode | 451.2 → 447.3 / 588.7 / 601.5 / 184.0 | 1,614.0 → 1,600.0 / 2,888.0 / 2,854.0 / 989.3 | 1 / 1 / 1 / 1 | 128 / 128 / 128 / 128 |
| Protobuf decode | 353.8 → 335.8 / 205.1 | 1,127.0 → 1,143.5 / 731.4 | 2 / 4 | 73 / 121 |
| Protobuf encode | 294.6 → 280.3 / 87.5 | 911.0 → 885.5 / 225.5 | 1 / 1 | 64 / 64 |
| Ordered binary decode | 199.5 → 194.5 / 90.1 | 607.8 → 597.0 / 257.8 | 2 / 2 | 73 / 73 |
| Ordered binary encode | 174.1 → 170.6 / 52.2 | 496.4 → 491.6 / 143.4 | 1 / 1 | 128 / 103 |

## Borrowed input and counted arrays

ATL on Windows AMD64. The same packet before and after switching to
borrowed input, batching adjacent fields and allocating the first scalar
batch at its known size. Median ns/op over 21 paired samples with the same
wire sizes and checksums. Add `--atl-only --baseline <older-atl> --level O2`
to the `--only codecs` command below, or use `--level O1`.

| Operation | `-O1` | `-O2` |
| --- | ---: | ---: |
| JSON decode | 701.1 → 689.0 | 681.8 → 638.6 |
| JSON encode | 543.1 → 551.4 | 533.9 → 551.5 |
| Protobuf decode | 317.0 → 297.1 | 297.3 → 279.4 |
| Protobuf encode | 253.3 → 242.7 | 239.8 → 234.0 |
| Ordered binary decode | 180.5 → 156.7 | 176.0 → 166.8 |
| Ordered binary encode | 165.0 → 143.7 | 154.3 → 141.9 |

`atl bench -O2 -verify-ir -raw -n 500000 atl-benchmarks/common/encoding/binary_bench.atl`
isolates the field layout. Over 23 rotating samples, reading eight adjacent
numbers took 65.2 → 31.0 ns and writing them took 129.2 → 65.2 ns. Reading
fields separated by a boolean and an omitted field took 41.7 → 40.2 ns.

## ATL byte buffers

Windows AMD64, `--only codecs --level O2 --atl-only`, 25 alternating
pairs before and after replacing the raw output writer with `bytes`.
Median ns/packet. Allocation counts and requested sizes stayed the same.

| Format | Encode | Decode | Encode bytes |
| --- | ---: | ---: | ---: |
| JSON | 544.1 → 443.1 | 688.9 → 690.9 | 128 |
| Protobuf | 230.6 → 219.9 | 273.1 → 285.9 | 64 |
| Ordered binary | 148.8 → 127.1 | 165.9 → 164.5 | 128 |

For `--only asset` over 21 pairs, encode took 234.2 → 231.8 ns and
decode took 297.7 → 286.4 ns.

`atl bench -O2 -verify-ir -raw -n 3000 atl-benchmarks/common/encoding/writers_bench.atl`
exercises mixed widths, ten-byte varints and escaped strings. Median
ns/encode over 21 pairs with matching checksums.

| Input | Raw writer | Byte buffer |
| --- | ---: | ---: |
| Empty Protobuf message | 20.2 | 19.3 |
| 384 packed integers | 3,261 | 3,043 |
| Same integers as JSON | 18,474 | 11,566 |
| Escaped JSON string | 9,055 | 6,671 |

## External codec experiment

An external ATL package encodes the same 103 bytes as ordered binary.
It uses public views and no `unsafe` blocks. Each run verifies byte-for-byte
agreement and round trips before timing. The v0.0.8 version visits list
elements individually. The development version uses typed views and
checked little-endian numeric lists. Medians of 13 samples, ns/op.

| Operation | Windows v0.0.8 | Windows development | Linux v0.0.8 | Linux development | Requests | Bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Encode | 525.6 | 282.7 | 2,033.2 | 1,029.5 | 1 | 128 |
| Decode | 831.0 | 337.0 | 2,405.8 | 1,080.6 | 3 → 2 | 105 → 73 |

Run `--only asset` with the development compiler and its matching SDK.

## Reachable Protobuf dispatch

Each build starts with an empty ATL cache. Every message is decoded,
re-encoded and checked. The harness also checks that unused editor labels
stay out of the executable. Shared and varied use one catalog loop. Varied
changes the fourth field number but omits it from the timed bytes.
An untimed check sends each tag, its predecessor and sparse tags across
every wire-width boundary. Python supplies the reference bytes.
Typed uses the same
schemas as Shared with 5,500 explicit pairs of decode and encode calls.

The `-timings` code column excludes the linked runtime. Descriptors include
catalogs and cleanup tables. Sizes and build times give **Windows / Linux**
over seven Windows samples and five Linux samples.
Descriptor bytes were identical on both targets.

| Input | Program code B | Descriptors B | Executable KiB | Build ms |
| --- | ---: | ---: | ---: | ---: |
| One record | 17,716 / 17,770 | 228 | 31.5 / 32.3 | 21.1 → 19.6 / 24.8 → 26.9 |
| 5,500 shared | 17,716 / 17,770 | 88,212 | 117.0 / 116.3 | 143.1 → 112.3 / 479.6 → 323.8 |
| 5,500 varied | 17,716 / 17,770 | 858,072 | 869.0 / 868.3 | 176.5 → 126.4 / 495.5 → 349.1 |
| 5,500 typed | 1,923,172 / 1,923,226 | 212 | 1,895.0 / 1,892.3 | 276.1 → 236.0 / 972.4 → 707.5 |

## Typed calls and metadata scaling

Each row builds and runs 5,500 reachable messages. The counted wrapper
increments a counter before encoding. The catalog uses dynamic dispatch.
The runner rejects growth in generic function or record counts from
10 records to 100 and the requested size. Code at explicit call
sites still occupies space. Times give **Windows / Linux**.

| Workload | Generic functions | Descriptors B | Build ms |
| --- | ---: | ---: | ---: |
| Encode | 0 | 212 | 301.7 / 712.4 |
| Decode | 0 | 212 | 376.2 / 793.1 |
| Decode into | 1 | 212 | 359.7 / 865.0 |
| Count and encode | 1 | 212 | 375.5 / 794.9 |
| Catalog loop | 0 | 88,212 | 172.9 / 343.8 |

The grouped-key fixture varies the number of independent attribute schemas.
Each has two grouped alternatives and a direct field. None of the records
are read at runtime. All six cases emitted zero descriptor bytes.

| Unrelated structs | 1 schema, ms | 16 schemas, ms | 64 schemas, ms |
| ---: | ---: | ---: | ---: |
| 550 | 16.9 / 12.2 | 16.6 / 15.2 | 17.7 / 20.8 |
| 5,500 | 25.7 / 42.0 | 26.6 / 43.2 | 28.8 / 48.8 |

## JSON catalog build

The input declares packets in groups of 100. Each sample changes an ID,
builds twice and runs the result. One reaches only Packet0. All reaches
every group. Timings include startup and linking with warm dependencies.
ATL and Cargo use release builds. Go uses `-ldflags="-s -w"`.

ATL explicitly annotates each participating field.
The 100-record comparison uses three samples. The 5,500-record run uses
five samples with ATL and Go. A previous 5,500-record Rust build hit
a 3.75 GiB job memory limit with only Packet0 reachable. The Linux VM
has 4 GiB of RAM, so it used the smaller Rust workload too.

| Records | Toolchain | Windows changed / cached ms | Linux changed / cached ms | Windows / Linux KiB |
| --- | --- | ---: | ---: | ---: |
| 100 · one | ATL | 29.1 → 28.6 / 26.0 → 24.5 | 28.2 → 28.9 / 3.4 → 3.7 | 39.0 / 40.3 |
| 100 · one | Go | 552.3 / 178.5 | 532.1 / 160.8 | 2,670.5 / 2,492.2 |
| 100 · one | Rust | 1,788.5 / 105.0 | 4,752.5 / 63.0 | 209.5 / 536.9 |
| 100 · all | ATL | 33.1 → 31.4 / 37.9 → 26.8 | 35.8 → 28.9 / 3.1 → 3.6 | 43.5 / 44.3 |
| 100 · all | Go | 569.2 / 179.8 | 571.5 / 153.6 | 2,705.5 / 2,528.2 |
| 100 · all | Rust | 17,201.9 / 104.6 | 26,820.0 / 78.1 | 621.0 / 839.2 |
| 5,500 · one | ATL | 80.8 → 66.8 / 27.9 → 29.7 | 239.5 → 166.3 / 6.7 → 6.2 | 39.0 / 40.3 |
| 5,500 · one | Go | 765.4 / 182.3 | 1,581.6 / 163.9 | 2,670.5 / 2,492.2 |
| 5,500 · all | ATL | 87.4 → 72.6 / 34.5 → 27.1 | 249.4 → 208.6 / 7.3 → 7.8 | 269.5 / 268.3 |
| 5,500 · all | Go | 816.1 / 180.2 | 1,770.8 / 174.6 | 4,259.5 / 3,948.2 |

```sh
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only codecs --samples 13 --out .local-build/perf/codecs.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only dispatch --samples 7 --out .local-build/perf/dispatch.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only scaling --samples 7 --out .local-build/perf/scaling.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only asset --samples 13 --out .local-build/perf/asset.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only catalog --records 100 --samples 3 --out .local-build/perf/catalog-100.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only catalog --records 5500 --samples 5 --no-rust --out .local-build/perf/catalog-5500.json
```
