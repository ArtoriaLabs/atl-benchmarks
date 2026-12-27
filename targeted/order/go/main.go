// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"cmp"
	"slices"

	"bench/internal/meter"
)

func input(label string, count int) []int32 {
	values := make([]int32, count)
	seed := uint32(1729)
	for i := range values {
		seed = 1664525*seed + 1013904223
		switch label {
		case "ordered":
			values[i] = int32(i)
		case "reversed":
			values[i] = -int32(i)
		case "near":
			values[i] = int32(i)
			if i%16 < 2 {
				values[i] ^= 1
			}
		case "repeated":
			values[i] = int32(seed >> 27)
		default:
			values[i] = int32(seed)
		}
	}

	return values
}

func measure(label string, count, rounds int) {
	source := input(label, count)
	data := make([]int32, count)
	for _, kind := range []string{"intro", "stable"} {
		var sum int64
		start := meter.Start()
		for round := range rounds {
			copy(data, source)
			if kind == "stable" {
				slices.SortStableFunc(data, cmp.Compare[int32])
			} else {
				slices.Sort(data)
			}
			sum += int64(data[round%count])
		}
		meter.Record(label, kind, int64(count*rounds), sum, start)
		if !slices.IsSorted(data) {
			panic("sort failed")
		}
	}
}

func main() {
	measure("small", 32, 16384)
	measure("near", 32, 16384)
	measure("shuffled", 32768, 12)
	measure("repeated", 32768, 12)
	measure("ordered", 32768, 32)
	measure("reversed", 32768, 32)
}
