//go:build !windows

package meter

import "time"

var origin = time.Now()
