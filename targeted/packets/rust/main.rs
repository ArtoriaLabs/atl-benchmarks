// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;
use serde::{Deserialize, Serialize};

mod binary;
mod json;
mod protobuf;

use std::hint::black_box;

const PAYLOAD: &str = r#"{"id":123456789,"name":"packet-π","active":true,"point":{"x":234,"y":567},"values":[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]}"#;

#[derive(Debug, Default, PartialEq, Serialize, Deserialize)]
struct Position {
    x: i32,
    y: i32,
}

#[derive(Debug, Default, PartialEq, Serialize, Deserialize)]
struct Packet {
    id: i64,
    name: String,
    active: bool,
    point: Position,
    values: Vec<i32>,
}

fn measure(
    codec: &str,
    n: usize,
    packet: &Packet,
    encode: impl Fn(&Packet) -> Vec<u8>,
    decode: impl Fn(&[u8]) -> Option<Packet>,
) {
    let wire = encode(packet);
    assert_eq!(decode(&wire).as_ref(), Some(packet));
    let mut checksum = 0;
    let clock = Meter::start();
    for _ in 0..n {
        let p = black_box(decode(black_box(&wire)).unwrap());
        checksum += p.id + p.name.len() as i64 + i64::from(p.point.y) + p.values.len() as i64;
    }
    clock.report(format_args!("{codec}_decode"), n, checksum);
    let mut bytes = 0;
    let clock = Meter::start();
    for _ in 0..n {
        let text = black_box(encode(black_box(packet)));
        bytes += text.len() as i64;
    }
    clock.report(format_args!("{codec}_encode"), n, bytes);
}

fn main() {
    let n = std::env::args().nth(1).unwrap().parse().unwrap();
    let packet = json::decode(PAYLOAD.as_bytes()).unwrap();
    assert_eq!(json::encode(&packet), PAYLOAD.as_bytes());
    measure("json", n, &packet, json::encode, json::decode);
    measure("protobuf", n, &packet, protobuf::encode, protobuf::decode);
    measure("binary", n, &packet, binary::encode, binary::decode);
}
