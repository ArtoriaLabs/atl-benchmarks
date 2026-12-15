// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

const iterations = 2097152

const (
	found storeError = iota
	missing
	offline
)

const (
	success byte = iota
	unknownUser
	unavailable
	retry
)
