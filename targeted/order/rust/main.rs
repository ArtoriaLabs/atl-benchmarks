// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;
use std::hint::black_box;

fn input(label: &str, count: usize) -> Vec<i32> {
    let mut seed = 1729u32;
    (0..count)
        .map(|i| {
            seed = 1664525u32.wrapping_mul(seed).wrapping_add(1013904223);
            match label {
                "ordered" => i as i32,
                "reversed" => -(i as i32),
                "near" => (i ^ usize::from(i % 16 < 2)) as i32,
                "repeated" => (seed >> 27) as i32,
                _ => seed as i32,
            }
        })
        .collect()
}

fn measure(label: &str, count: usize, rounds: usize) {
    let source = input(label, count);
    let mut data = vec![0i32; count];
    for kind in ["intro", "stable"] {
        let mut sum = 0i64;
        let clock = Meter::start();
        for round in 0..rounds {
            data.copy_from_slice(&source);
            if kind == "stable" {
                data.sort();
            } else {
                data.sort_unstable();
            }
            sum += black_box(data[round % count]) as i64;
        }
        clock.report(format_args!("{label}.{kind}"), count * rounds, sum);
        assert!(data.is_sorted());
    }
}

fn main() {
    measure("small", 32, 16384);
    measure("near", 32, 16384);
    measure("shuffled", 32768, 12);
    measure("repeated", 32768, 12);
    measure("ordered", 32768, 32);
    measure("reversed", 32768, 32);
}
