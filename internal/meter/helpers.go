package meter

import (
	"fmt"
	"runtime"
)

func Start() int64 {
	if allocationPass {
		runtime.ReadMemStats(&before)
		return 0
	}

	return now()
}

func Record(label, task string, operations, checksum, start int64) {
	if allocationPass {
		var after runtime.MemStats
		runtime.ReadMemStats(&after)
		fmt.Println(
			label+"."+task,
			operations,
			checksum,
			after.Mallocs-before.Mallocs,
			after.TotalAlloc-before.TotalAlloc,
		)
		return
	}

	elapsed := now() - start
	fmt.Println(label+"."+task, operations, checksum, elapsed)
}
