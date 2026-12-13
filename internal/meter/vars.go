package meter

import (
	"os"
	"runtime"
)

var (
	allocationPass = len(os.Args) > 1 && os.Args[1] == "alloc"
	before         runtime.MemStats
)
