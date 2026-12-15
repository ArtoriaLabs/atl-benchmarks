// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;
use std::hint::black_box;

fn plain(count: usize, seed: i64, capacity: usize) -> i64 {
    let mut values = Vec::with_capacity(capacity);
    for i in 0..count {
        values.push(i as i64 ^ seed);
    }
    values.into_iter().sum()
}

fn fixed(count: usize, seed: i64) -> i64 {
    let mut values = [0_i64; 8];
    for i in 0..count {
        values[i] = i as i64 ^ seed;
    }
    values[..count].iter().sum()
}

fn small(count: usize, seed: i64) -> i64 {
    let mut inline = [0_i64; 8];
    let mut spill = Vec::new();
    for i in 0..count {
        let value = i as i64 ^ seed;
        if let Some(slot) = inline.get_mut(i) {
            *slot = value;
        } else {
            if spill.is_empty() {
                spill.reserve(2 * inline.len());
                spill.extend_from_slice(&inline);
            }
            spill.push(value);
        }
    }
    if spill.is_empty() {
        inline[..count].iter().sum()
    } else {
        spill.into_iter().sum()
    }
}

fn measure(count: usize, builds: usize) {
    let count = black_box(count);
    let operations = count * builds;
    for (name, capacity) in [("grow", 0), ("reserved", count)] {
        let clock = Meter::start();
        let total = (0..builds).map(|i| plain(count, i as i64, capacity)).sum();
        clock.report(format_args!("n{count}.{name}"), operations, total);
    }

    let clock = Meter::start();
    let total = (0..builds).map(|i| small(count, i as i64)).sum();
    clock.report(format_args!("n{count}.small"), operations, total);

    if count <= 8 {
        let clock = Meter::start();
        let total = (0..builds).map(|i| fixed(count, i as i64)).sum();
        clock.report(format_args!("n{count}.fixed"), operations, total);
    }

    let mut values = Vec::with_capacity(count);
    let mut total = 0;
    let clock = Meter::start();
    for round in 0..builds {
        values.clear();
        for i in 0..count {
            values.push((i ^ round) as i64);
        }
        total += values.iter().sum::<i64>();
    }
    clock.report(format_args!("n{count}.reuse"), operations, total);
}

fn main() {
    measure(4, 65536);
    measure(8, 65536);
    measure(9, 65536);
    measure(64, 8192);
    measure(8192, 128);
    measure(1048576, 3);
}
