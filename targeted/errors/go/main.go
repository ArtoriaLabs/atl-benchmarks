// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"strconv"

	"bench/internal/meter"
)

func advance(x uint32) uint32 {
	return x*1664525 + 1013904223
}

func weighted(x, bias uint32) (uint32, bool) {
	result := uint64(x)*2 + uint64(bias)
	return uint32(result), result <= 0xffffffff
}

func math(bias uint32, label string) {
	var sum int64
	x := uint32(17)
	start := meter.Start()
	for range iterations {
		x = advance(x)
		if value, ok := weighted(x&0x7fffffff, bias); ok {
			sum += int64(value)
		} else {
			sum--
		}
	}
	meter.Record("math", label, iterations, sum, start)
}

func find(id uint32) (uint32, storeError) {
	if id == 0 {
		return 0, missing
	}

	if id == 1 {
		return 0, offline
	}

	return id, found
}

func login(id uint32) (uint32, loginError) {
	user, failure := find(id)
	switch failure {
	case missing:
		return 0, loginError{
			code: unknownUser,
		}
	case offline:
		return 0, loginError{
			code: unavailable,
		}
	}
	if user < 10 {
		return 0, loginError{
			code:    retry,
			seconds: 10 - user,
		}
	}

	return user, loginError{}
}

func domain() {
	var sum int64
	x := uint32(17)
	start := meter.Start()
	for range iterations {
		x = advance(x)
		id, failure := login(x >> 22)
		switch failure.code {
		case success:
			sum += int64(id)
		case unknownUser:
			sum--
		case unavailable:
			sum -= 2
		case retry:
			sum -= int64(failure.seconds)
		}
	}
	meter.Record("domain", "propagate", iterations, sum, start)
}

func indexing() {
	var values [127]int64
	for i := range values {
		values[i] = int64(i ^ 57)
	}
	x := uint32(17)
	var sum int64
	start := meter.Start()
	for range iterations {
		x = advance(x)
		if index := x >> 25; index < uint32(len(values)) {
			sum += values[index]
		} else {
			sum--
		}
	}
	meter.Record("index", "boundary", iterations, sum, start)
}

func count(x uint32) {
	calls += int64(x & 7)
}

func visit(x uint32) bool {
	defer count(x)
	return x >= 0x01000000
}

func cleanup() {
	calls = 0
	var failures int64
	x := uint32(17)
	start := meter.Start()
	for range iterations {
		x = advance(x)
		if !visit(x) {
			failures++
		}
	}
	meter.Record("cleanup", "defer", iterations, calls^failures, start)
}

func formatKey() {
	const n = 131072
	x := uint32(17)
	var sum int64
	start := meter.Start()
	for range n {
		x = advance(x)
		text := "user:" + strconv.FormatUint(uint64(x), 10)
		sum += int64(len(text))
	}
	meter.Record("text", "format", n, sum, start)
}

func main() {
	math(1, "success")
	math(0x01000000, "rare")
	math(0x80000000, "dense")
	domain()
	indexing()
	cleanup()
	formatKey()
}
