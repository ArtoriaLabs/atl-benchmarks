// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;
use std::collections::HashMap;
use std::hint::black_box;

fn measure(n: usize, rounds: usize) {
    let keys: Vec<i64> = (0..n as i64).map(|i| i * 32771).collect();
    let count = n * rounds;
    let mut sum = 0;
    let clock = Meter::start();
    for pass in 0..rounds {
        let mut table = HashMap::new();
        for (i, &key) in keys.iter().enumerate() {
            table.insert(key, (i ^ pass) as i64);
        }
        sum += table.len() as i64;
    }
    clock.report(format_args!("n{n}.build"), count, sum);

    let mut table = HashMap::new();
    for (i, &key) in keys.iter().enumerate() {
        table.insert(key, i as i64);
    }

    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..rounds {
        for key in black_box(&keys) {
            sum += table[key];
        }
    }
    clock.report(format_args!("n{n}.hit"), count, sum);

    let mut absent = 0;
    let clock = Meter::start();
    for _ in 0..rounds {
        for key in black_box(&keys) {
            if !table.contains_key(&(key + 1)) {
                absent += 1;
            }
        }
    }
    clock.report(format_args!("n{n}.miss"), count, absent);

    let clock = Meter::start();
    for pass in 0..rounds {
        for (i, &key) in keys.iter().enumerate() {
            table.insert(key, (i ^ pass) as i64);
        }
    }
    clock.report(format_args!("n{n}.update"), count, table.len() as i64);
    for (i, key) in keys.iter().enumerate() {
        assert_eq!(table[key], (i ^ (rounds - 1)) as i64);
    }
}

fn main() {
    measure(2, 131072);
    measure(4, 65536);
    measure(8, 32768);
    measure(9, 32768);
    measure(64, 4096);
}
