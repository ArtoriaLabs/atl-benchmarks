# Short string dispatch

Median ns/hit, seven release runs after warmup. The same 15 CLI commands repeat
32,768 times, in order, against independently copied strings. All measured
lookups allocated zero bytes. Setup is outside the loop.

| AMD64 host | ATL FrozenMap | ATL Map | ATL switch | Go global map | Go local map | Go switch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Windows 11 · i5-11300H | 2.91 | 43.69 | 7.01 | 8.87 | 8.53 | 2.01 |
| Linux VM · Xeon Gold 6150 | 11.13 | 90.54 | 21.80 | 34.90 | 33.37 | 4.44 |

ATL shares one length-dispatched matcher across direct lookups. Forcing the
general index path measured 30.31 / 68.37 ns in a five-run pilot. The matcher
added 436 bytes to the Windows object. Both executables were 23,040 bytes.
Go uses a mutable package variable for the global table.

From the language repository, with Go 1.27 and a native toolchain built from `src`

```
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --out .local-build/perf/frozen.json
```
