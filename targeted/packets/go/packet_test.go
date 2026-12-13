// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"encoding/json"
	"testing"
)

type Position struct {
	X int32 `json:"x"`
	Y int32 `json:"y"`
}

type Packet struct {
	ID     int64    `json:"id"`
	Name   string   `json:"name"`
	Active bool     `json:"active"`
	Point  Position `json:"point"`
	Values []int32  `json:"values"`
}

const payload = `{"id":123456789,"name":"packet-π","active":true,"point":{"x":234,"y":567},"values":[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]}`

func BenchmarkDecode(b *testing.B) {
	input := []byte(payload)
	var total int64
	for b.Loop() {
		var packet Packet
		if err := json.Unmarshal(input, &packet); err != nil {
			b.Fatal(err)
		}

		total += packet.ID + int64(len(packet.Name)) + int64(packet.Point.Y) + int64(
			len(packet.Values),
		)
	}
	b.ReportMetric(float64(total), "checksum")
}

func BenchmarkEncode(b *testing.B) {
	var packet Packet
	if err := json.Unmarshal([]byte(payload), &packet); err != nil {
		b.Fatal(err)
	}

	var total int64
	for b.Loop() {
		wire, err := json.Marshal(&packet)
		if err != nil {
			b.Fatal(err)
		}

		total += int64(len(wire))
	}
	b.ReportMetric(float64(total), "checksum")
}
