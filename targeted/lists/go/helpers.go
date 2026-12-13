// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"strconv"

	"bench/internal/meter"
)

func plain(count, seed, capacity int64) int64 {
	values := make([]int64, 0, capacity)
	for i := range count {
		values = append(values, i^seed)
	}
	var sum int64
	for _, value := range values {
		sum += value
	}
	return sum
}

func small(count, seed int64) int64 {
	var inline [8]int64
	values := inline[:0]
	for i := range count {
		values = append(values, i^seed)
	}
	var sum int64
	for _, value := range values {
		sum += value
	}
	return sum
}

func fixed(count, seed int64) int64 {
	var values [8]int64
	for i := range count {
		values[i] = i ^ seed
	}
	var sum int64
	for _, value := range values[:count] {
		sum += value
	}
	return sum
}

func measure(count, builds int64) {
	label := "n" + strconv.FormatInt(count, 10)
	operations := count * builds
	var sum, start int64
	sum = 0
	start = meter.Start()
	for round := range builds {
		sum += plain(count, round, 0)
	}
	meter.Record(label, "grow", operations, sum, start)

	sum = 0
	start = meter.Start()
	for round := range builds {
		sum += plain(count, round, count)
	}
	meter.Record(label, "reserved", operations, sum, start)

	sum = 0
	start = meter.Start()
	for round := range builds {
		sum += small(count, round)
	}
	meter.Record(label, "small", operations, sum, start)

	if count <= 8 {
		sum = 0
		start = meter.Start()
		for round := range builds {
			sum += fixed(count, round)
		}
		meter.Record(label, "fixed", operations, sum, start)
	}

	values := make([]int64, 0, count)
	sum = 0
	start = meter.Start()
	for round := range builds {
		values = values[:0]
		for i := range count {
			values = append(values, i^round)
		}
		for _, value := range values {
			sum += value
		}
	}
	meter.Record(label, "reuse", operations, sum, start)
}
