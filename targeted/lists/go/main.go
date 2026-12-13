// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

func main() {
	measure(4, 65536)
	measure(8, 65536)
	measure(9, 65536)
	measure(64, 8192)
	measure(8192, 128)
	measure(1048576, 3)
}
