# Typed packets

Release builds. Arrows compare published ATL v0.0.6 results with v0.0.7.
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
| JSON decode | 1,281.0 → 855.6 / 1,851.0 / 1,654.0 / 633.3 | 3,980.4 → 2,596.4 / 6,911.0 / 5,801.0 / 1,841.7 | 3 → 2 / 5 / 5 / 4 | 105 → 73 / 184 / 184 / 121 |
| JSON encode | 782.9 → 451.2 / 606.7 / 687.6 / 207.6 | 2,123.7 → 1,614.0 / 2,854.0 / 2,847.0 / 1,013.4 | 1 / 1 / 1 / 1 | 128 / 128 / 128 / 128 |
| Protobuf decode | 649.3 → 353.8 / 238.3 | 1,984.1 → 1,127.0 / 657.7 | 3 → 2 / 4 | 105 → 73 / 121 |
| Protobuf encode | 490.1 → 294.6 / 95.5 | 1,534.7 → 911.0 / 214.2 | 1 / 1 | 64 / 64 |
| Ordered binary decode | 290.3 → 199.5 / 102.1 | 821.0 → 607.8 / 250.9 | 2 / 2 | 73 / 73 |
| Ordered binary encode | 224.8 → 174.1 / 56.5 | 575.5 → 496.4 / 146.7 | 1 / 1 | 128 / 103 |

## Reachable Protobuf dispatch

Each build starts with an empty ATL cache. Every message is decoded,
re-encoded and checked. The harness also checks that unused editor labels
stay out of the executable. Shared and varied use one catalog loop. Varied
changes the fourth field number of each schema. Typed uses the same
schemas as Shared with 5,500 explicit pairs of decode and encode calls.

The `-timings` code column excludes the linked runtime. Descriptors include
catalogs and cleanup tables. Sizes and build times give **Windows / Linux**
over 7 samples. Descriptor bytes were identical on both targets.

| Input | Program code B | Descriptors B | Executable KiB | Build ms |
| --- | ---: | ---: | ---: | ---: |
| One record | 17,508 / 17,562 | 228 | 31.5 / 32.3 | 21.1 / 24.8 |
| 5,500 shared | 17,508 / 17,562 | 88,212 | 117.0 / 116.3 | 143.1 / 479.6 |
| 5,500 varied | 17,508 / 17,562 | 858,072 | 869.0 / 868.3 | 176.5 / 495.5 |
| 5,500 typed | 1,922,964 / 1,923,018 | 212 | 1,895.0 / 1,892.3 | 276.1 / 972.4 |

## JSON catalog build

The input declares packets in groups of 100. Each sample changes an ID,
builds twice and runs the result. One reaches only Packet0. All reaches
every group. Timings include startup and linking with warm dependencies.
ATL and Cargo use release builds. Go uses `-ldflags="-s -w"`.

The v0.0.7 ATL input explicitly annotates each participating field.
The 100-record comparison uses three samples. The 5,500-record run uses
five samples with ATL and Go. On Windows the 5,500-record Rust build hit
a 3.75 GiB job memory limit with only Packet0 reachable. The Linux VM
has 4 GiB of RAM, so it used the smaller Rust workload too.

| Records | Toolchain | Windows changed / cached ms | Linux changed / cached ms | Windows / Linux KiB |
| --- | --- | ---: | ---: | ---: |
| 100 · one | ATL | 29.1 / 26.0 | 28.2 / 3.4 | 39.5 / 40.3 |
| 100 · one | Go | 568.2 / 190.3 | 587.9 / 188.8 | 2,670.5 / 2,492.2 |
| 100 · one | Rust | 1,803.5 / 102.6 | 4,746.3 / 66.7 | 209.5 / 536.9 |
| 100 · all | ATL | 33.1 / 37.9 | 35.8 / 3.1 | 43.5 / 44.3 |
| 100 · all | Go | 757.4 / 189.3 | 573.1 / 178.5 | 2,705.5 / 2,528.2 |
| 100 · all | Rust | 20,492.2 / 116.0 | 27,889.4 / 79.6 | 621.0 / 839.2 |
| 5,500 · one | ATL | 59.6 → 80.8 / 26.9 → 27.9 | 114.7 → 239.5 / 5.4 → 6.7 | 39.0 → 39.5 / 40.3 |
| 5,500 · one | Go | 849.6 / 200.7 | 1,591.2 / 166.3 | 2,670.5 / 2,492.2 |
| 5,500 · all | ATL | 66.9 → 87.4 / 33.3 → 34.5 | 126.3 → 249.4 / 8.0 → 7.3 | 802.5 → 269.5 / 268.3 |
| 5,500 · all | Go | 847.4 / 183.5 | 1,653.5 / 158.0 | 4,259.5 / 3,948.2 |

```sh
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only codecs --samples 13 --out .local-build/perf/codecs.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only dispatch --samples 7 --out .local-build/perf/dispatch.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only catalog --records 100 --samples 3 --out .local-build/perf/catalog-100.json
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --only catalog --records 5500 --samples 5 --no-rust --out .local-build/perf/catalog-5500.json
```
