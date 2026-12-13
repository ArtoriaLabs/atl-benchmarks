// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

func dispatch(name string) int32 {
	switch name {
	case "help":
		return 1
	case "--help":
		return 2
	case "-h":
		return 3
	case "targets":
		return 4
	case "bootstrap":
		return 5
	case "link":
		return 6
	case "build":
		return 7
	case "run":
		return 8
	case "test":
		return 9
	case "asm":
		return 10
	case "obj":
		return 11
	case "types":
		return 12
	case "check":
		return 13
	case "parse":
		return 14
	case "tokens":
		return 15
	}
	return 0
}
