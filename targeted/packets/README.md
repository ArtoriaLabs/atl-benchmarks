# Typed packets

ATL v0.0.6. Each sample encodes or decodes 50,000 packets with a nested
point, a UTF-8 name and 16 integers. Decode creates a fresh value. Encode
returns a fresh buffer. The checksums cover decoded fields and wire lengths.

## One packet

JSON columns give **ATL / Go v1 / Go v2 / Rust**. Protobuf and binary give
**ATL / Rust**. Linux omits Rust. Allocation totals are per operation.
Rust uses Serde 1.0.218 and serde_json 1.0.139 for JSON and handwritten
packet-specific codecs for the other two formats. Go v2 uses
`GOEXPERIMENT=jsonv2`.

| Operation | Windows ns/op | Linux ns/op | Windows requests | Windows bytes |
| --- | ---: | ---: | ---: | ---: |
| JSON decode | 1,281.0 / 2,153.0 / 1,742.0 / 703.6 | 3,980.4 / 6,833.0 / 5,872.0 | 3 / 5 / 5 / 4 | 105 / 184 / 184 / 121 |
| JSON encode | 782.9 / 783.5 / 715.3 / 218.5 | 2,123.7 / 2,963.0 / 2,782.0 | 1 / 1 / 1 / 1 | 128 / 128 / 128 / 128 |
| Protobuf decode | 649.3 / 248.3 | 1,984.1 | 3 / 4 | 105 / 121 |
| Protobuf encode | 490.1 / 108.5 | 1,534.7 | 1 / 1 | 64 / 64 |
| Ordered binary decode | 290.3 / 105.1 | 821.0 | 2 / 2 | 73 / 73 |
| Ordered binary encode | 224.8 / 60.5 | 575.5 | 1 / 1 | 128 / 103 |

## Catalog build

Each program declares 5,500 packet structs, 55 groups and a root.
One reaches just Packet0. All reaches the whole tree. Each sample changes
an input ID, builds twice and verifies the executable's output.
ATL uses release mode and Go uses `-ldflags="-s -w"`.
Times include startup and linking with warm dependencies.

| Reachable types | Windows changed / cached ms | Linux changed / cached ms | Windows KiB |
| --- | ---: | ---: | ---: |
| One ATL | 59.6 / 26.9 | 114.7 / 5.4 | 39.0 |
| One Go | 803.3 / 196.3 | 1,842.1 / 174.9 | 2,670.5 |
| All ATL | 66.9 / 33.3 | 126.3 / 8.0 | 802.5 |
| All Go | 1,062.4 / 242.4 | 1,824.0 / 172.7 | 4,259.5 |

```sh
python -B atl-benchmarks/tools/packets.py --atl .local-build/toolchain/atl --samples 7 --out .local-build/perf/packets.json
```
