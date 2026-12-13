// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package meter

import (
	"syscall"
	"unsafe"
)

func query(proc *syscall.LazyProc) int64 {
	var value int64
	ok, _, err := proc.Call(uintptr(unsafe.Pointer(&value)))
	if ok == 0 {
		panic(err)
	}

	return value
}

// Use the same high-resolution clock as ATL. Windows interrupt time can
// stand still for the entire duration of a small lookup benchmark.
func now() int64 {
	return (query(counter) - origin) * 1_000_000_000 / rate
}
