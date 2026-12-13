// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

package main

import (
	"maps"
	"sync"
	"testing"
	"time"
)

const keys = 4096

type item struct {
	value   int32
	expires time.Duration
}

type cache struct {
	mu    sync.Mutex
	start time.Time
	items map[int32]item
}

func (c *cache) set(key, value int32) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.items[key] = item{
		value:   value,
		expires: time.Since(c.start) + time.Minute,
	}
}

func (c *cache) get(key int32) int32 {
	c.mu.Lock()
	defer c.mu.Unlock()
	value, ok := c.items[key]
	if !ok || time.Since(c.start) >= value.expires {
		delete(c.items, key)
		panic("unexpected cache miss")
	}

	return value.value
}

func cacheBatch(capacity int) int64 {
	c := cache{
		start: time.Now(),
		items: make(map[int32]item, capacity),
	}
	for key := range int32(keys) {
		c.set(key, key)
	}
	var sum int64
	for key := range int32(keys) {
		sum += int64(c.get(key))
	}
	return sum
}

func BenchmarkGrowing(b *testing.B) {
	var sum int64
	for b.Loop() {
		sum += cacheBatch(0)
	}
	b.ReportMetric(float64(sum), "checksum")
}

func BenchmarkReserved(b *testing.B) {
	var sum int64
	for b.Loop() {
		sum += cacheBatch(keys)
	}
	b.ReportMetric(float64(sum), "checksum")
}

type store struct {
	mu    sync.Mutex
	items map[int32]int32
}

func (s *store) insert(key, value int32) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, found := s.items[key]; found {
		return false
	}
	s.items[key] = value
	return true
}

func (s *store) populate() int64 {
	var won int64
	for key := range int32(keys) {
		if s.insert(key, key) {
			won++
		}
	}
	return won
}

func contenders() int64 {
	s := store{
		items: make(map[int32]int32, keys),
	}
	var first, second int64
	var group sync.WaitGroup
	group.Add(2)
	go func() {
		defer group.Done()
		first = s.populate()
	}()
	go func() {
		defer group.Done()
		second = s.populate()
	}()
	won := s.populate()
	group.Wait()
	return won + first + second
}

func BenchmarkSerial(b *testing.B) {
	var sum int64
	for b.Loop() {
		s := store{
			items: make(map[int32]int32, keys),
		}
		sum += s.populate() + s.populate() + s.populate()
	}
	b.ReportMetric(float64(sum), "checksum")
}

func BenchmarkContended(b *testing.B) {
	var sum int64
	for b.Loop() {
		sum += contenders()
	}
	b.ReportMetric(float64(sum), "checksum")
}

func BenchmarkClock(b *testing.B) {
	var count int64
	for b.Loop() {
		start := time.Now()
		for range 8192 {
			if time.Since(start) < 0 {
				b.Fatal("monotonic clock moved backwards")
			}
		}
		count += 8192
	}
	b.ReportMetric(float64(count), "checksum")
}

type sharedStore struct {
	mu    sync.RWMutex
	items map[int32]int32
}

func (s *sharedStore) readAll() int64 {
	var total int64
	for key := range int32(keys) {
		s.mu.RLock()
		value, ok := s.items[key]
		s.mu.RUnlock()
		if !ok {
			panic("unexpected miss")
		}
		total += int64(value & (keys - 1))
	}
	return total
}

func (s *sharedStore) accessBatch(writing bool, generation int32) int64 {
	var first, second, sum int64
	var group sync.WaitGroup
	group.Add(2)
	go func() {
		defer group.Done()
		first = s.readAll()
	}()
	go func() {
		defer group.Done()
		second = s.readAll()
	}()
	if writing {
		for key := range int32(keys) {
			s.mu.Lock()
			s.items[key] = key | generation
			s.mu.Unlock()
		}
	} else {
		sum = s.readAll()
	}
	group.Wait()
	return sum + first + second
}

func newSharedStore() *sharedStore {
	s := &sharedStore{
		items: make(map[int32]int32, keys),
	}
	for key := range int32(keys) {
		s.items[key] = key
	}
	return s
}

func sharedAccess(b *testing.B, writing bool) {
	s := newSharedStore()
	var sum int64
	var generation int32
	for b.Loop() {
		generation ^= keys
		sum += s.accessBatch(writing, generation)
	}
	b.ReportMetric(float64(sum), "checksum")
}

func BenchmarkReaders(b *testing.B) {
	sharedAccess(b, false)
}

func BenchmarkMixed(b *testing.B) {
	sharedAccess(b, true)
}

func (s *sharedStore) sumSnapshot() int64 {
	s.mu.RLock()
	snapshot := maps.Clone(s.items)
	s.mu.RUnlock()
	var sum int64
	for _, value := range snapshot {
		sum += int64(value)
	}
	return sum
}

func (s *sharedStore) snapshotBatch() int64 {
	var first, second int64
	var group sync.WaitGroup
	group.Add(2)
	go func() {
		defer group.Done()
		first = s.sumSnapshot()
	}()
	go func() {
		defer group.Done()
		second = s.sumSnapshot()
	}()
	sum := s.sumSnapshot()
	group.Wait()
	return sum + first + second
}

func BenchmarkSnapshots(b *testing.B) {
	s := newSharedStore()
	var sum int64
	for b.Loop() {
		sum += s.snapshotBatch()
	}
	b.ReportMetric(float64(sum), "checksum")
}
