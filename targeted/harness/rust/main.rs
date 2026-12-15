// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;

use std::hint::black_box;

fn measure(name: &str, n: usize, seed: u32, step: impl Fn(u32) -> u32) {
    let mut state = seed;
    let clock = Meter::start();
    for _ in 0..n {
        state = step(state);
    }
    clock.report(name, n, i64::from(state));
}

fn mix(value: u32) -> u32 {
    (value ^ (value >> 13)).wrapping_mul(16_777_619)
}

fn main() {
    let n = std::env::args().nth(1).unwrap().parse().unwrap();
    // Keep the per-iteration result observable in the loop variant. LLVM
    // may legally replace a counted addition batch by a single multiply.
    measure("add_loop", n, 0, |v| black_box(v.wrapping_add(21)));
    measure("add_batch", n, 0, |v| v.wrapping_add(21));
    measure("mix_loop", n, 42, |v| black_box(mix(v)));
    measure("mix_batch", n, 42, mix);
}
