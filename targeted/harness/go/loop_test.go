// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import "testing"

func BenchmarkAddLoop(b *testing.B) {
	var sum uint32
	for b.Loop() {
		sum += 21
	}
	b.ReportMetric(float64(sum), "checksum")
}

func BenchmarkAddBatch(b *testing.B) {
	var sum uint32
	for range b.N {
		sum += 21
	}
	b.StopTimer()
	b.ReportMetric(float64(sum), "checksum")
}

func BenchmarkMixLoop(b *testing.B) {
	state := uint32(42)
	for b.Loop() {
		state = (state ^ (state >> 13)) * 16777619
	}
	b.ReportMetric(float64(state), "checksum")
}

func BenchmarkMixBatch(b *testing.B) {
	state := uint32(42)
	for range b.N {
		state = (state ^ (state >> 13)) * 16777619
	}
	b.StopTimer()
	b.ReportMetric(float64(state), "checksum")
}
