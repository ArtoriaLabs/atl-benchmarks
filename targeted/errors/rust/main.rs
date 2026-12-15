// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;

const N: usize = 2_097_152;

fn advance(x: u32) -> u32 {
    x.wrapping_mul(1_664_525).wrapping_add(1_013_904_223)
}

fn weighted(x: u32, bias: u32) -> Option<u32> {
    x.checked_mul(2)?.checked_add(bias)
}

fn math(bias: u32, label: &str) {
    let mut sum = 0;
    let mut x = 17;
    let clock = Meter::start();
    for _ in 0..N {
        x = advance(x);
        sum += weighted(x & 0x7fff_ffff, bias).map_or(-1, i64::from);
    }
    clock.report(format_args!("math.{label}"), N, sum);
}

enum StoreError {
    Missing,
    Offline,
}

enum LoginError {
    UnknownUser,
    Unavailable,
    Retry(u32),
}

impl From<StoreError> for LoginError {
    fn from(error: StoreError) -> Self {
        match error {
            StoreError::Missing => Self::UnknownUser,
            StoreError::Offline => Self::Unavailable,
        }
    }
}

fn find(id: u32) -> Result<u32, StoreError> {
    match id {
        0 => Err(StoreError::Missing),
        1 => Err(StoreError::Offline),
        _ => Ok(id),
    }
}

fn login(id: u32) -> Result<u32, LoginError> {
    let user = find(id)?;
    if user < 10 {
        return Err(LoginError::Retry(10 - user));
    }
    Ok(user)
}

fn domain() {
    let mut sum = 0;
    let mut x = 17;
    let clock = Meter::start();
    for _ in 0..N {
        x = advance(x);
        sum += match login(x >> 22) {
            Ok(id) => i64::from(id),
            Err(LoginError::UnknownUser) => -1,
            Err(LoginError::Unavailable) => -2,
            Err(LoginError::Retry(seconds)) => -i64::from(seconds),
        };
    }
    clock.report("domain.propagate", N, sum);
}

fn indexing() {
    let values: [i64; 127] = std::array::from_fn(|i| (i ^ 57) as i64);
    let mut x = 17;
    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..N {
        x = advance(x);
        sum += values.get((x >> 25) as usize).copied().unwrap_or(-1);
    }
    clock.report("index.boundary", N, sum);
}

struct Counter<'a>(&'a mut i64, u32);

impl Drop for Counter<'_> {
    fn drop(&mut self) {
        *self.0 += i64::from(self.1 & 7);
    }
}

fn visit(calls: &mut i64, x: u32) -> bool {
    let _guard = Counter(calls, x);
    x >= 0x0100_0000
}

fn cleanup() {
    let mut calls = 0;
    let mut failures = 0;
    let mut x = 17;
    let clock = Meter::start();
    for _ in 0..N {
        x = advance(x);
        if !visit(&mut calls, x) {
            failures += 1;
        }
    }
    clock.report("cleanup.defer", N, calls ^ failures);
}

fn format_key() {
    let n = 131_072;
    let mut x = 17;
    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..n {
        x = advance(x);
        let text = format!("user:{x}");
        sum += text.len() as i64;
    }
    clock.report("text.format", n, sum);
}

fn main() {
    math(1, "success");
    math(0x0100_0000, "rare");
    math(0x8000_0000, "dense");
    domain();
    indexing();
    cleanup();
    format_key();
}
