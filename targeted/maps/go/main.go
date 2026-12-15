// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

func main() {
	ids(4, 4096, 65536)
	ids(384, 128, 1024)
	ids(16384, 4, 16)
	ids(24576, 4, 16)
	ids(28672, 4, 16)
	ids(196608, 1, 4)
	randomKeys(24576, 4, 16)
	textKeys(12288, 4, 16)
}
