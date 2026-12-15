// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"strconv"
	"strings"

	"bench/internal/meter"
)

// Insert the same independent key copies as ATL. Updates reuse the stored key.
func clone[K comparable](k K) K {
	if text, ok := any(k).(string); ok {
		return any(strings.Clone(text)).(K)
	}

	return k
}

func build[K comparable](keys []K, repeat, reserve int) int64 {
	var total int64
	for range repeat {
		table := make(map[K]int64, reserve)
		for i, key := range keys {
			table[clone(key)] = int64(i)
		}
		total += int64(len(table))
	}
	return total
}

func rotate[K comparable](table map[K]int64, outgoing, incoming []K) int64 {
	var removed int64
	for i, key := range outgoing {
		if _, ok := table[key]; ok {
			removed++
		}
		delete(table, key)
		table[clone(incoming[i])] = int64(i)
	}
	return removed
}

func probe[K comparable](label string, keys, other []K, builds, scans int) {
	n := len(keys)
	count := int64(n * scans)
	inserts := int64(n * builds)
	start := meter.Start()
	filled := build(keys, builds, n)
	meter.Record(label, "reserved", inserts, filled, start)
	start = meter.Start()
	grown := build(keys, builds, 0)
	meter.Record(label, "grow", inserts, grown, start)

	table := make(map[K]int64, n)
	for i, key := range keys {
		table[clone(key)] = int64(i)
	}
	var sum int64
	start = meter.Start()
	for range scans {
		for _, key := range keys {
			value, ok := table[key]
			if !ok {
				panic("missing key")
			}
			sum += value
		}
	}
	meter.Record(label, "hit", count, sum, start)

	var absent int64
	start = meter.Start()
	for range scans {
		for _, key := range other {
			if _, ok := table[key]; !ok {
				absent++
			}
		}
	}
	meter.Record(label, "miss", count, absent, start)

	start = meter.Start()
	for pass := range scans {
		for i, key := range keys {
			table[key] = int64(i + pass)
		}
	}
	meter.Record(label, "update", count, int64(len(table)), start)

	sum = 0
	start = meter.Start()
	for range scans {
		for _, value := range table {
			sum += value
		}
	}
	meter.Record(label, "iterate", count, sum, start)

	var removed int64
	start = meter.Start()
	for range builds {
		removed += rotate(table, keys, other)
		removed += rotate(table, other, keys)
	}
	meter.Record(label, "churn", inserts*2, removed, start)
	if removed != inserts*2 || len(table) != n {
		panic("wrong number of entries after churn")
	}
	for i, key := range keys {
		if value, ok := table[key]; !ok || value != int64(i) {
			panic("wrong entry after churn")
		}
	}

	if n >= 8 {
		for _, key := range keys[n>>3:] {
			delete(table, key)
		}
		sum = 0
		start = meter.Start()
		for range scans {
			for _, value := range table {
				sum += value
			}
		}
		meter.Record(label, "sparse", int64(n>>3*scans), sum, start)
	}
}

func ids(n, builds, scans int) {
	keys := make([]int64, n)
	other := make([]int64, n)
	state := uint64(125692)
	for i := range n {
		keys[i] = int64(i * 32771)
		state = state*6364136223846793005 + 1
		j := (state >> 32) % uint64(i+1)
		keys[i], keys[j] = keys[j], keys[i]
	}
	for i, key := range keys {
		other[i] = key + 1
	}
	probe("id"+strconv.Itoa(n), keys, other, builds, scans)
}

func randomKeys(n, builds, scans int) {
	keys := make([]int64, n)
	other := make([]int64, n)
	state := uint64(125692)
	for i := range n {
		state = state*6364136223846793005 + 1
		keys[i] = int64(state)
		state = state*6364136223846793005 + 1
		other[i] = int64(state)
	}
	probe("random", keys, other, builds, scans)
}

func textKeys(n, builds, scans int) {
	names := make([]string, n)
	other := make([]string, n)
	for i := range n {
		stem := "src/compiler/parser/" + strconv.Itoa(i) + "/syntax/tree."
		names[i] = stem + "atl"
		other[i] = stem + "txt"
	}
	probe("text", names, other, builds, scans)

	start := meter.Start()
	var sum int64
	for range builds {
		pool := make(map[string]int64)
		for i, key := range names {
			id, ok := pool[key]
			if !ok {
				id = int64(i + 1)
				pool[strings.Clone(key)] = id
			}
			sum += id
		}
	}
	meter.Record("intern", "grow", int64(n*builds), sum, start)
	index := make(map[string]int64)
	for i, key := range names {
		index[strings.Clone(key)] = int64(i + 1)
	}
	sum = 0
	start = meter.Start()
	for range scans {
		for _, key := range names {
			sum += index[key]
		}
	}
	meter.Record("intern", "hit", int64(n*scans), sum, start)

	var missed int64
	start = meter.Start()
	for range scans {
		for _, key := range other {
			if index[key] == 0 {
				missed++
			}
		}
	}
	meter.Record("intern", "miss", int64(n*scans), missed, start)
	for i, key := range names {
		if index[key] != int64(i+1) {
			panic("wrong interned ID")
		}
	}
}
