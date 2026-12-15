// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;

use std::collections::{HashMap, hash_map::Entry};
use std::sync::{Mutex, RwLock};
use std::thread;
use std::time::{Duration, Instant};

const KEYS: i32 = 4096;
type Map = HashMap<i32, i32>;
type Store = RwLock<Map>;

struct EntryValue {
    value: i32,
    expires: Duration,
}

fn cache_batch(capacity: usize) -> i64 {
    let start = Instant::now();
    let cache = Mutex::new(HashMap::with_capacity(capacity));
    for key in 0..KEYS {
        let mut items = cache.lock().unwrap();
        items.insert(
            key,
            EntryValue {
                value: key,
                expires: start.elapsed() + Duration::from_secs(60),
            },
        );
    }
    let mut sum = 0;
    for key in 0..KEYS {
        let mut items = cache.lock().unwrap();
        let entry = &items[&key];
        if start.elapsed() >= entry.expires {
            items.remove(&key);
            panic!("unexpected cache miss");
        }
        sum += i64::from(entry.value);
    }
    sum
}

fn populate(store: &Mutex<Map>) -> i64 {
    let mut won = 0;
    for key in 0..KEYS {
        if let Entry::Vacant(entry) = store.lock().unwrap().entry(key) {
            entry.insert(key);
            won += 1;
        }
    }
    won
}

fn insert_batch(contended: bool) -> i64 {
    let store = Mutex::new(Map::with_capacity(KEYS as usize));
    if !contended {
        return populate(&store) + populate(&store) + populate(&store);
    }
    thread::scope(|scope| {
        let first = scope.spawn(|| populate(&store));
        let second = scope.spawn(|| populate(&store));
        populate(&store) + first.join().unwrap() + second.join().unwrap()
    })
}

fn read_all(store: &Store) -> i64 {
    let mut sum = 0;
    for key in 0..KEYS {
        let value = store.read().unwrap()[&key];
        sum += i64::from(value & (KEYS - 1));
    }
    sum
}

fn sum_snapshot(store: &Store) -> i64 {
    let snapshot = store.read().unwrap().clone();
    snapshot.values().copied().map(i64::from).sum()
}

fn access_batch(store: &Store, generation: Option<i32>, read: fn(&Store) -> i64) -> i64 {
    thread::scope(|scope| {
        let first = scope.spawn(|| read(store));
        let second = scope.spawn(|| read(store));
        let mut sum = 0;
        if let Some(bit) = generation {
            for key in 0..KEYS {
                store.write().unwrap().insert(key, key | bit);
            }
        } else {
            sum = read(store);
        }
        sum + first.join().unwrap() + second.join().unwrap()
    })
}

fn shared() -> Store {
    Store::new((0..KEYS).map(|key| (key, key)).collect())
}

fn measure(name: &str, n: usize, mut batch: impl FnMut() -> i64) {
    let mut total = 0;
    let clock = Meter::start();
    for _ in 0..n {
        total += batch();
    }
    clock.report(name, n, total);
}

fn main() {
    let n = std::env::args().nth(1).unwrap().parse().unwrap();
    measure("growing", n, || cache_batch(0));
    measure("reserved", n, || cache_batch(KEYS as usize));
    measure("serial", n, || insert_batch(false));
    measure("contended", n, || insert_batch(true));
    measure("clock", n, || {
        let start = Instant::now();
        for _ in 0..8192 {
            assert!(Instant::now().checked_duration_since(start).is_some());
        }
        8192
    });

    let store = shared();
    measure("readers", n, || access_batch(&store, None, read_all));
    let store = shared();
    let mut generation = 0;
    measure("mixed", n, || {
        generation ^= KEYS;
        access_batch(&store, Some(generation), read_all)
    });
    let store = shared();
    measure("snapshots", n, || access_batch(&store, None, sum_snapshot));
}
