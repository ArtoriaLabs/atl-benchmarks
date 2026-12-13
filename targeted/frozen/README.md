# Short string dispatch

Median ns/hit over nine release runs after warmup. The same 15 CLI commands
repeat 32,768 times, in order, against independently copied strings. Setup
is outside the loop. Each lookup strategy allocated zero bytes.

| AMD64 host | ATL FrozenMap | ATL Map | ATL switch before | ATL switch | Go global map | Go local map | Go switch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Windows 11 · i5-11300H | 2.97 | 27.72 | 7.09 | 3.91 | 8.22 | 7.99 | 1.92 |
| Linux VM · Xeon Gold 6150 | 11.69 | 72.81 | 21.30 | 12.43 | 36.15 | 34.16 | 4.27 |

The earlier ATL switch tested each label in order. Both optimized switches
and direct short-string FrozenMap lookups now group labels by byte length.
Go 1.27 uses a mutable package variable for the global table.

```
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/frozen.json
```
