# FrozenMap and switch dispatch

Timing cells give median ns/lookup for **ATL / Go** using ATL `43c5da4`.
Darling runs both Mach-O binaries on Linux. Each pair uses the same input
order and verifies checksums.

## Fixed workloads

Thirteen native samples and nine under Darling. The first four rows repeat
15 commands in order. The other rows use 8,192 generated inputs and 32
passes. Weighted hits favor build, run, test and check. All timed loops made
zero heap allocations. Go uses a map for string membership and a fixed
array for dense integer indexing.

| Workload | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Commands · FrozenMap / global map | 2.02 / 7.89 | 9.20 / 37.08 | 8.44 / 40.22 |
| Commands · mutable map | 20.99 / 7.91 | 63.17 / 35.43 | 63.55 / 34.16 |
| Commands · switch | 1.79 / 1.97 | 7.15 / 4.47 | 7.49 / 4.59 |
| Commands · contains | 1.64 / 7.88 | 6.46 / 33.59 | 7.23 / 35.08 |
| Uniform hits · switch | 3.27 / 8.06 | 8.98 / 19.00 | 9.42 / 18.90 |
| Uniform hits · contains | 3.28 / 8.36 | 10.69 / 36.17 | 11.75 / 35.80 |
| Weighted hits · switch | 3.16 / 4.07 | 8.54 / 11.83 | 8.52 / 10.80 |
| Impossible length · switch | 0.72 / 3.74 | 3.01 / 8.46 | 2.98 / 7.89 |
| Unrelated miss · switch | 1.23 / 6.72 | 3.99 / 15.24 | 3.56 / 14.78 |
| One byte off · switch | 2.86 / 7.83 | 8.71 / 19.42 | 8.08 / 19.06 |
| One byte off · contains | 3.88 / 6.32 | 10.72 / 28.02 | 11.82 / 27.08 |
| Shared prefix · switch | 1.48 / 10.39 | 4.17 / 22.96 | 4.21 / 21.81 |
| Shared prefix · contains | 1.36 / 8.05 | 3.60 / 36.08 | 4.00 / 32.72 |
| 16 opcodes · switch | 0.68 / 7.91 | 1.93 / 16.00 | 1.95 / 15.93 |
| 16 opcodes · FrozenMap / array | 0.80 / 0.54 | 2.79 / 1.56 | 2.87 / 1.63 |

## Generated switches and tables

Each sample uses 131,072 hits. Eleven native samples and seven
under Darling for each row.
Short strings have the form `render.1000`. The long prefix is
`engine.scene.materials.renderer.`. Most arms return integer constants.
The assignment case writes a local and returns it after the switch.
The last two rows use long common-prefix keys and a Go global map.
The lookup checks presence in both languages.

| Labels | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| 2 short strings | 1.69 / 4.01 | 5.24 / 8.49 | 4.68 / 13.05 |
| 4 short strings | 1.70 / 6.25 | 6.73 / 15.37 | 5.62 / 19.37 |
| 8 short strings | 1.81 / 8.43 | 5.79 / 19.86 | 5.58 / 24.01 |
| 15 short strings | 1.72 / 10.96 | 7.13 / 27.40 | 6.80 / 27.76 |
| 16 short strings | 1.68 / 11.20 | 6.01 / 25.08 | 6.16 / 33.95 |
| 32 short strings | 2.01 / 15.48 | 10.61 / 38.71 | 9.15 / 40.91 |
| 64 short strings | 2.01 / 18.32 | 9.30 / 44.54 | 10.17 / 47.89 |
| 128 short strings | 4.33 / 21.01 | 15.38 / 48.82 | 14.77 / 72.43 |
| 256 short strings | 3.59 / 25.95 | 13.50 / 53.00 | 13.00 / 69.56 |
| 1,024 short strings | 3.10 / 33.58 | 11.34 / 67.48 | 11.61 / 74.19 |
| 32 · differing middle | 1.85 / 15.21 | 9.18 / 34.70 | 8.57 / 38.16 |
| 128 · long common prefix | 4.79 / 29.26 | 15.67 / 64.30 | 15.83 / 84.49 |
| 32 · one long outlier | 2.23 / 14.85 | 9.52 / 36.41 | 10.87 / 46.73 |
| 64 · assignment per arm | 13.08 / 18.35 | 29.33 / 43.39 | 28.83 / 55.85 |
| 128 · clusters of 8 integers | 2.56 / 17.79 | 8.00 / 38.39 | 8.32 / 48.46 |
| 128 · sparse integers | 1.53 / 17.85 | 7.93 / 40.99 | 7.16 / 51.87 |
| 1,024 · FrozenMap membership | 3.57 / 13.76 | 13.24 / 44.37 | 12.63 / 59.08 |
| 1,024 · FrozenMap lookup | 3.66 / 13.88 | 12.85 / 48.62 | 12.62 / 54.66 |

## Compiler cost

Median build time through encoding and release object bytes, including the
benchmark driver. Each cell shows **Windows / Linux / Darling**. The linked
runtime is excluded.

| Labels | Compile µs | Object bytes |
| --- | ---: | ---: |
| 16 short strings | 1,411 / 3,494 / 3,224 | 12,307 / 15,120 / 11,432 |
| 1,024 short strings | 2,287 / 6,534 / 8,462 | 24,663 / 27,408 / 23,696 |
| 128 long strings | 1,670 / 3,465 / 3,989 | 13,949 / 16,752 / 13,024 |
| 64 assignments | 1,547 / 3,427 / 4,119 | 13,751 / 16,568 / 12,856 |
| 128 sparse integers | 1,484 / 3,601 / 3,602 | 14,087 / 16,768 / 13,168 |
| 1,024 membership | 2,286 / 6,592 / 7,283 | 22,668 / 25,432 / 21,704 |
| 1,024 lookup | 2,295 / 6,468 / 7,104 | 27,024 / 29,888 / 26,064 |

The earlier **v0.0.3 → 8b540f2** comparison compiled identical expanded
inputs with the previous harness. Median µs through encoding over 31
native runs and nine under Darling. Object sizes stayed the same.

| 1,024 keys | Windows | Linux | Darling |
| --- | ---: | ---: | ---: |
| Membership | 1,708 → 1,648 | 5,139 → 4,842 | 4,855 → 4,488 |
| Checked lookup | 1,669 → 1,574 | 4,487 → 4,192 | 5,063 → 4,207 |

```sh
python -B atl-benchmarks/tools/collection.py frozen --atl .local-build/toolchain/atl --samples 13 --out .local-build/perf/frozen.json
python -B atl-benchmarks/tools/dispatch.py --atl .local-build/toolchain/atl --samples 11 --out .local-build/perf/dispatch.json
```

Add `--baseline <path-to-older-atl>` for a paired run. Both tools must
support `bench`. Use `--only tables` to isolate the constant-map cases.
