// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

type storeError byte

type loginError struct {
	code    byte
	seconds uint32
}
