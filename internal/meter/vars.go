package meter

import "os"

var (
	allocationPass         = len(os.Args) > 1 && os.Args[1] == "alloc"
	startCalls, startBytes uint64
)
