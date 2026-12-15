// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;
use std::collections::HashMap;
use std::hash::Hash;
use std::hint::black_box;

fn build<K: Eq + Hash + Clone>(keys: &[K], rounds: usize, reserve: usize) -> i64 {
    let mut total = 0;
    for _ in 0..rounds {
        let mut table = HashMap::with_capacity(reserve);
        for (i, key) in keys.iter().enumerate() {
            table.insert(key.clone(), i as i64);
        }
        total += table.len() as i64;
    }
    total
}

fn rotate<K: Eq + Hash + Clone>(table: &mut HashMap<K, i64>, old: &[K], new: &[K]) -> i64 {
    let mut removed = 0;
    for (i, key) in old.iter().enumerate() {
        if table.remove(key).is_some() {
            removed += 1;
        }
        table.insert(new[i].clone(), i as i64);
    }
    removed
}

fn probe<K: Eq + Hash + Clone>(label: &str, keys: &[K], other: &[K], builds: usize, scans: usize) {
    let n = keys.len();
    let count = n * scans;
    let inserts = n * builds;
    for (name, capacity) in [("reserved", n), ("grow", 0)] {
        let clock = Meter::start();
        let total = build(keys, builds, capacity);
        clock.report(format_args!("{label}.{name}"), inserts, total);
    }

    let mut table = HashMap::with_capacity(n);
    for (i, key) in keys.iter().enumerate() {
        table.insert(key.clone(), i as i64);
    }
    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..scans {
        for key in black_box(keys) {
            sum += table[key];
        }
    }
    clock.report(format_args!("{label}.hit"), count, sum);

    let mut absent = 0;
    let clock = Meter::start();
    for _ in 0..scans {
        for key in black_box(other) {
            if !table.contains_key(key) {
                absent += 1;
            }
        }
    }
    clock.report(format_args!("{label}.miss"), count, absent);

    let clock = Meter::start();
    for pass in 0..scans {
        for (i, key) in keys.iter().enumerate() {
            *table.get_mut(key).unwrap() = (i + pass) as i64;
        }
    }
    clock.report(format_args!("{label}.update"), count, table.len() as i64);

    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..scans {
        sum += black_box(&table).values().sum::<i64>();
    }
    clock.report(format_args!("{label}.iterate"), count, sum);

    let mut removed = 0;
    let clock = Meter::start();
    for _ in 0..builds {
        removed += rotate(&mut table, keys, other);
        removed += rotate(&mut table, other, keys);
    }
    clock.report(format_args!("{label}.churn"), inserts * 2, removed);
    assert_eq!(removed as usize, inserts * 2);
    assert_eq!(table.len(), n);
    for (i, key) in keys.iter().enumerate() {
        assert_eq!(table[key], i as i64);
    }

    if n >= 8 {
        for key in &keys[n >> 3..] {
            table.remove(key);
        }
        let mut sum = 0;
        let clock = Meter::start();
        for _ in 0..scans {
            sum += black_box(&table).values().sum::<i64>();
        }
        clock.report(format_args!("{label}.sparse"), (n >> 3) * scans, sum);
    }
}

fn random_keys(n: usize, builds: usize, scans: usize) {
    let mut keys = Vec::with_capacity(n);
    let mut other = Vec::with_capacity(n);
    let mut state = 125692_u64;
    for _ in 0..n {
        state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
        keys.push(state as i64);
        state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
        other.push(state as i64);
    }
    probe("random", &keys, &other, builds, scans);
}

fn ids(n: usize, builds: usize, scans: usize) {
    let mut keys = Vec::with_capacity(n);
    let mut state = 125692_u64;
    for i in 0..n {
        keys.push(i as i64 * 32771);
        state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
        let j = (state >> 32) as usize % (i + 1);
        keys.swap(i, j);
    }
    let other: Vec<i64> = keys.iter().map(|k| k + 1).collect();
    probe(&format!("id{n}"), &keys, &other, builds, scans);
}

fn text_keys(n: usize, builds: usize, scans: usize) {
    let paths = |suffix| {
        (0..n)
            .map(|i| format!("src/compiler/parser/{i}/syntax/tree.{suffix}"))
            .collect::<Vec<_>>()
    };
    let names = paths("atl");
    let other = paths("txt");
    probe("text", &names, &other, builds, scans);

    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..builds {
        let mut pool = HashMap::new();
        for (i, key) in names.iter().enumerate() {
            let id = *pool.entry(key.clone()).or_insert((i + 1) as i64);
            sum += id;
        }
    }
    clock.report("intern.grow", n * builds, sum);

    let mut index = HashMap::new();
    for (i, key) in names.iter().enumerate() {
        index.insert(key.clone(), (i + 1) as i64);
    }
    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..scans {
        for key in black_box(&names) {
            sum += index[key];
        }
    }
    clock.report("intern.hit", n * scans, sum);

    let mut missed = 0;
    let clock = Meter::start();
    for _ in 0..scans {
        for key in black_box(&other) {
            if !index.contains_key(key) {
                missed += 1;
            }
        }
    }
    clock.report("intern.miss", n * scans, missed);
    for (i, key) in names.iter().enumerate() {
        assert_eq!(index[key], (i + 1) as i64);
    }
}

fn main() {
    ids(4, 4096, 65536);
    ids(384, 128, 1024);
    ids(16384, 4, 16);
    ids(24576, 4, 16);
    ids(28672, 4, 16);
    ids(196608, 1, 4);
    random_keys(24576, 4, 16);
    text_keys(12288, 4, 16);
}
