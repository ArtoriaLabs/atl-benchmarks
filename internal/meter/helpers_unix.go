// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

//go:build !windows

package meter

import "time"

func now() int64 {
	return time.Since(origin).Nanoseconds()
}
