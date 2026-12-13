# Mutable maps

Nine release runs after warmup, median ns/op. Windows 11 i5-11300H and
Linux VM Xeon Gold 6150, both AMD64. Go 1.27. Each cell gives
**original Map (286ee9b) / Map / GroupedMap / Go map**.

| Operation | Windows | Linux |
| --- | ---: | ---: |
| 4 IDs, hit | 19.71 / 14.17 / 16.57 / 3.50 | 56.34 / 43.59 / 49.63 / 14.79 |
| 16,384 IDs, miss | 27.82 / 27.54 / 18.67 / 7.87 | 71.50 / 71.97 / 57.45 / 29.23 |
| 24,576 IDs, hit | 28.64 / 24.82 / 17.87 / 8.45 | 92.65 / 70.80 / 59.46 / 40.18 |
| 24,576 IDs, miss | 42.23 / 42.98 / 26.13 / 16.54 | 105.21 / 111.23 / 73.22 / 49.86 |
| 24,576 IDs, update | 26.94 / 28.60 / 22.84 / 9.96 | 90.38 / 111.07 / 81.61 / 38.67 |
| 24,576 IDs, replace | 185.01 / 172.67 / 117.75 / 47.07 | 604.31 / 469.46 / 402.75 / 348.04 |
| 24,576 IDs, scan | 0.71 / 0.87 / 0.89 / 7.16 | 2.89 / 3.05 / 3.11 / 22.64 |
| After removing 7/8, scan | 0.46 / 0.46 / 0.46 / 24.75 | 2.00 / 2.03 / 2.04 / 69.31 |
| 28,672 IDs, miss | 25.88 / 25.94 / 36.76 / 16.90 | 74.10 / 75.87 / 101.30 / 48.78 |
| 196,608 IDs, hit | 32.34 / 28.63 / 20.59 / 14.15 | 212.43 / 177.43 / 194.32 / 209.13 |
| Paths, grow | 275.49 / 146.80 / 157.13 / 114.60 | 728.96 / 460.19 / 520.76 / 616.32 |
| Paths, hit | 118.86 / 55.43 / 51.16 / 18.31 | 266.26 / 150.46 / 148.85 / 84.90 |
| Paths, miss | 122.13 / 62.56 / 43.93 / 22.39 | 238.41 / 144.08 / 143.18 / 68.49 |
| Paths, replace | 492.16 / 298.31 / 273.41 / 108.04 | 1219.56 / 778.08 / 824.06 / 786.19 |

IDs are shuffled int64s. At 24,576 both ATL indices are 75% full. At
28,672 GroupedMap reaches 87.5% and Map has doubled. Scans time one live
value. Replacement removes a key and inserts a different key, cycling
through the entire set. Go checks presence before delete. All implementations
copy new string keys. The 12,288 paths differ from absent paths by extension.

Lookups, updates and scans allocated zero. With capacity reserved, building
24,576 IDs requested 26.7 / 26.7 / 25.3 / 24.1 B/key on Windows and
26.7 / 26.7 / 25.3 / 24.1 on Linux. Replacement requested
0 / 0 / 10.0 / 6.0 B/op on both. GroupedMap occasionally rebuilds its index.

## Compiler string interning

**Original StringTable / StringTable / Go map** on the same paths.
ATL stores copied bytes together with stable IDs and supports reverse
lookup. Go stores a cloned key and its ID. Totals include growth.

| Operation | Windows ns/op | Linux ns/op |
| --- | ---: | ---: |
| Intern new | 161.33 / 127.44 / 108.32 | 418.35 / 318.34 / 611.14 |
| Hit | 119.49 / 57.05 / 20.33 | 286.89 / 157.18 / 103.82 |
| Miss | 130.55 / 59.90 / 21.50 | 310.04 / 152.91 / 92.28 |

Per build, 48 / 44 / 12367.25 heap requests on Windows.
Requested bytes per key were 219.6 / 234.9 / 119.1 on both hosts.
Allocation passes count ATL allocation/resize requests and Go heap statistics
separately from timing. These totals measure traffic, not peak live memory.

```
python -B atl-benchmarks/tools/collection.py maps --atl .local-build/toolchain/atl --samples 9 --out .local-build/perf/maps.json
```

Include the original column with `--baseline <tool> --fixture <old-src>`.
