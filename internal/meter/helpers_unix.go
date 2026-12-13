//go:build !windows

package meter

import "time"

func now() int64 {
	return time.Since(origin).Nanoseconds()
}
