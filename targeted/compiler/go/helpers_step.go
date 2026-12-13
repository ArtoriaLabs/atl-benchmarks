// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

func mix(input uint64) uint64 {
	x := input ^ 12345
	if x&1 != 0 {
		return x*1664525 + 1013904223
	}

	return x>>3 ^ (x << 9)
}
