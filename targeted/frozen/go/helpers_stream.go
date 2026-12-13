// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"strings"

	"bench/internal/meter"
)

func renderID(name string) int32 {
	switch name {
	case "renderer.mesh":
		return 1
	case "renderer.text":
		return 2
	case "renderer.quad":
		return 3
	case "renderer.line":
		return 4
	case "renderer.node":
		return 5
	case "renderer.tree":
		return 6
	case "renderer.view":
		return 7
	case "renderer.bone":
		return 8
	case "renderer.skin":
		return 9
	case "renderer.data":
		return 10
	case "renderer.path":
		return 11
	case "renderer.glow":
		return 12
	case "renderer.blur":
		return 13
	case "renderer.mask":
		return 14
	case "renderer.edge":
		return 15
	case "renderer.tile":
		return 16
	}
	return 0
}

func stream(source []string, weighted bool) []string {
	keys := make([]string, batch)
	state := uint64(125692)
	for i := range keys {
		state = state*6364136223846793005 + 1
		r := state >> 32
		at := r % uint64(len(source))
		if weighted {
			n := r % 100
			switch {
			case n < 40:
				at = 6
			case n < 65:
				at = 7
			case n < 80:
				at = 8
			case n < 90:
				at = 12
			default:
				at = (r / 100) % uint64(len(source))
			}
		}
		keys[i] = strings.Clone(source[at])
	}
	return keys
}

func probe(label string, source []string, weighted bool) {
	keys := stream(source, weighted)
	count := int64(len(keys) * passes)
	var sum int64
	start := meter.Start()
	for range passes {
		for _, key := range keys {
			sum += int64(dispatch(key))
		}
	}
	meter.Record(label, "switch", count, sum, start)

	sum = 0
	start = meter.Start()
	for range passes {
		for _, key := range keys {
			if _, ok := commands[key]; ok {
				sum++
			}
		}
	}
	meter.Record(label, "contains", count, sum, start)
}

func sharedPrefix() {
	source := []string{
		"renderer.mesh",
		"renderer.text",
		"renderer.quad",
		"renderer.line",
		"renderer.node",
		"renderer.tree",
		"renderer.view",
		"renderer.bone",
		"renderer.skin",
		"renderer.data",
		"renderer.path",
		"renderer.glow",
		"renderer.blur",
		"renderer.mask",
		"renderer.edge",
		"renderer.tile",
	}
	renders := make(map[string]int32, len(source))
	for i, key := range source {
		renders[key] = int32(i + 1)
	}
	keys := stream(source, false)
	count := int64(len(keys) * passes)
	var sum int64
	start := meter.Start()
	for range passes {
		for _, key := range keys {
			sum += int64(renderID(key))
		}
	}
	meter.Record("prefix", "switch", count, sum, start)

	sum = 0
	start = meter.Start()
	for range passes {
		for _, key := range keys {
			if _, ok := renders[key]; ok {
				sum++
			}
		}
	}
	meter.Record("prefix", "contains", count, sum, start)
}
