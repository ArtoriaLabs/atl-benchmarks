// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

use std::fmt::Display;
use std::hint::black_box;
use std::time::Instant;

#[cfg(heap_stats)]
mod heap {
    use std::alloc::{GlobalAlloc, Layout, System};
    use std::sync::atomic::{AtomicU64, Ordering::Relaxed};

    static REQUESTS: AtomicU64 = AtomicU64::new(0);
    static BYTES: AtomicU64 = AtomicU64::new(0);

    struct Counting;

    #[global_allocator]
    static ALLOCATOR: Counting = Counting;

    fn request(size: usize) {
        REQUESTS.fetch_add(1, Relaxed);
        BYTES.fetch_add(size as u64, Relaxed);
    }

    // SAFETY: forward each allocation and deallocation with its original
    // pointer and layout. Counting uses only non-allocating operations.
    unsafe impl GlobalAlloc for Counting {
        unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
            request(layout.size());
            unsafe { System.alloc(layout) }
        }

        unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
            request(layout.size());
            unsafe { System.alloc_zeroed(layout) }
        }

        unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, size: usize) -> *mut u8 {
            request(size);
            unsafe { System.realloc(ptr, layout, size) }
        }

        unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
            unsafe { System.dealloc(ptr, layout) }
        }
    }

    pub fn snapshot() -> (u64, u64) {
        (REQUESTS.load(Relaxed), BYTES.load(Relaxed))
    }
}

// Timed builds use the default allocator with no instrumentation. The
// optional columns describe total requests and requested bytes, like ATL.
pub struct Meter {
    start: Instant,
    #[cfg(heap_stats)]
    heap: (u64, u64),
}

impl Meter {
    pub fn start() -> Self {
        Self {
            start: Instant::now(),
            #[cfg(heap_stats)]
            heap: heap::snapshot(),
        }
    }

    #[inline(never)]
    pub fn report(self, name: impl Display, n: usize, checksum: i64) {
        let value = black_box(checksum);
        let ns = self.start.elapsed().as_nanos();
        #[cfg(heap_stats)]
        {
            let (calls, bytes) = heap::snapshot();
            let requests = calls - self.heap.0;
            let total = bytes - self.heap.1;
            println!("{name}\t{n}\t{value}\t{ns}\t{requests}\t{total}");
        }
        #[cfg(not(heap_stats))]
        println!("{name}\t{n}\t{value}\t{ns}");
    }
}
