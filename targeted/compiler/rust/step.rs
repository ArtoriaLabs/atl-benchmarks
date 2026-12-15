// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

fn mix(input: u64) -> u64 {
    let x = input ^ 12345;
    if x & 1 != 0 {
        return x.wrapping_mul(1664525).wrapping_add(1013904223);
    }
    (x >> 3) ^ (x << 9)
}
