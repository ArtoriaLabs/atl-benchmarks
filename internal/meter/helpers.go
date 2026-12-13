// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package meter

import (
	"fmt"
	"runtime"
)

func snapshot() (calls, bytes uint64) {
	var stats runtime.MemStats
	runtime.ReadMemStats(&stats)
	return stats.Mallocs, stats.TotalAlloc
}

func Start() int64 {
	if allocationPass {
		startCalls, startBytes = snapshot()
		return 0
	}

	return now()
}

func Record(label, task string, operations, checksum, start int64) {
	if allocationPass {
		calls, bytes := snapshot()
		fmt.Println(
			label+"."+task,
			operations,
			checksum,
			calls-startCalls,
			bytes-startBytes,
		)
		return
	}

	elapsed := now() - start
	fmt.Println(label+"."+task, operations, checksum, elapsed)
}
