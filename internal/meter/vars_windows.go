package meter

import "syscall"

var (
	kernel  = syscall.NewLazyDLL("kernel32.dll")
	counter = kernel.NewProc("QueryPerformanceCounter")
	rate    = query(kernel.NewProc("QueryPerformanceFrequency"))
	origin  = query(counter)
)
