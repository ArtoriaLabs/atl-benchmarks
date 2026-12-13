// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"strconv"

	"bench/internal/meter"
)

func build(keys []int64, seed int64) int64 {
	table := make(map[int64]int64)
	for i, key := range keys {
		table[key] = int64(i) ^ seed
	}
	return int64(len(table))
}

func measure(n, rounds int64) {
	label := "n" + strconv.FormatInt(n, 10)
	keys := make([]int64, n)
	for i := range keys {
		keys[i] = int64(i) * 32771
	}
	count := n * rounds
	var sum int64
	start := meter.Start()
	for pass := range rounds {
		sum += build(keys, pass)
	}
	meter.Record(label, "build", count, sum, start)

	table := make(map[int64]int64)
	for i, key := range keys {
		table[key] = int64(i)
	}
	sum = 0
	start = meter.Start()
	for range rounds {
		for _, key := range keys {
			value, ok := table[key]
			if !ok {
				panic("missing key")
			}
			sum += value
		}
	}
	meter.Record(label, "hit", count, sum, start)

	sum = 0
	start = meter.Start()
	for range rounds {
		for _, key := range keys {
			if _, ok := table[key+1]; !ok {
				sum++
			}
		}
	}
	meter.Record(label, "miss", count, sum, start)

	start = meter.Start()
	for pass := range rounds {
		for i, key := range keys {
			table[key] = int64(i) ^ pass
		}
	}
	meter.Record(label, "update", count, int64(len(table)), start)
	for i, key := range keys {
		if value, ok := table[key]; !ok || value != int64(i)^(rounds-1) {
			panic("wrong value after update")
		}
	}
}
