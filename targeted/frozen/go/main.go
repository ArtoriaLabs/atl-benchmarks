// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"strings"

	"bench/internal/meter"
)

func main() {
	const rounds = 32768
	keys := []string{
		"help",
		"--help",
		"-h",
		"targets",
		"bootstrap",
		"link",
		"build",
		"run",
		"test",
		"asm",
		"obj",
		"types",
		"check",
		"parse",
		"tokens",
	}
	dynamic := make(map[string]int32, len(keys))
	for i, key := range keys {
		keys[i] = strings.Clone(key)
		dynamic[strings.Clone(key)] = commands[key]
	}

	count := int64(rounds * len(keys))
	var sum int64
	start := meter.Start()
	for range rounds {
		for _, key := range keys {
			value, ok := commands[key]
			if !ok {
				panic("missing command")
			}
			sum += int64(value)
		}
	}
	meter.Record("commands", "static", count, sum, start)

	sum = 0
	start = meter.Start()
	for range rounds {
		for _, key := range keys {
			value, ok := dynamic[key]
			if !ok {
				panic("missing command")
			}
			sum += int64(value)
		}
	}
	meter.Record("commands", "mutable", count, sum, start)

	sum = 0
	start = meter.Start()
	for range rounds {
		for _, key := range keys {
			sum += int64(dispatch(key))
		}
	}
	meter.Record("commands", "switch", count, sum, start)

	sum = 0
	start = meter.Start()
	for range rounds {
		for _, key := range keys {
			if _, ok := commands[key]; ok {
				sum++
			}
		}
	}
	meter.Record("commands", "contains", count, sum, start)

	probe("uniform", keys, false)
	probe("weighted", keys, true)
	probe("length", []string{"", "x", "new-file", "start-build"}, false)
	probe("miss", []string{"co", "xyz", "page", "wrong", "random", "unknown", "something"}, false)
	probe("near", []string{
		"helq",
		"--helz",
		"-t",
		"targats",
		"bootstraq",
		"line",
		"builx",
		"rug",
		"tent",
		"asc",
		"obx",
		"typez",
		"checq",
		"parss",
		"tokenz",
	}, false)
	sharedPrefix()
	numbers()
}
