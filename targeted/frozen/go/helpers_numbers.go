// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import "bench/internal/meter"

func cost(op int32) int32 {
	switch op {
	case 0:
		return 1
	case 1:
		return 13
	case 2:
		return 4
	case 3:
		return 0
	case 4:
		return 90
	case 5:
		return 120
	case 6:
		return 18
	case 7:
		return 24
	case 8:
		return 9
	case 9:
		return 80
	case 10:
		return 2
	case 11:
		return 16
	case 12:
		return 10
	case 13:
		return 5
	case 14:
		return 3
	case 15:
		return 7
	}

	return 0
}

func numbers() {
	costs := [...]int32{1, 13, 4, 0, 90, 120, 18, 24, 9, 80, 2, 16, 10, 5, 3, 7}
	state := uint64(125692)
	keys := make([]int32, batch)
	for i := range keys {
		state = state*6364136223846793005 + 1
		keys[i] = int32(state >> 32 & 15)
	}

	count := int64(len(keys) * passes)
	var sum int64
	start := meter.Start()
	for range passes {
		for _, key := range keys {
			sum += int64(cost(key))
		}
	}
	meter.Record("opcode", "switch", count, sum, start)

	expected := sum
	sum = 0
	start = meter.Start()
	for range passes {
		for _, key := range keys {
			sum += int64(costs[key])
		}
	}
	meter.Record("opcode", "static", count, sum, start)
	if sum != expected {
		panic("incorrect opcode cost")
	}
}
