// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

use crate::{Packet, Position};

fn varint(input: &mut &[u8]) -> Option<u64> {
    let mut result = 0;
    for shift in (0..64).step_by(7) {
        let (byte, rest) = input.split_first()?;
        *input = rest;
        if shift == 63 && *byte > 1 {
            return None;
        }
        result |= u64::from(byte & 127) << shift;
        if *byte < 128 {
            return Some(result);
        }
    }
    None
}

fn data<'a>(input: &mut &'a [u8]) -> Option<&'a [u8]> {
    let n = usize::try_from(varint(input)?).ok()?;
    let (value, rest) = input.split_at_checked(n)?;
    *input = rest;
    Some(value)
}

fn skip(input: &mut &[u8], tag: u64) -> Option<()> {
    if !(1..1 << 29).contains(&(tag >> 3)) {
        return None;
    }
    match tag & 7 {
        0 => {
            varint(input)?;
        }
        1 => *input = input.get(8..)?,
        2 => {
            data(input)?;
        }
        5 => *input = input.get(4..)?,
        _ => return None,
    }
    Some(())
}

fn position(mut input: &[u8], point: &mut Position) -> Option<()> {
    while !input.is_empty() {
        match varint(&mut input)? {
            8 => point.x = varint(&mut input)? as i32,
            16 => point.y = varint(&mut input)? as i32,
            tag => skip(&mut input, tag)?,
        }
    }
    Some(())
}

pub fn decode(mut input: &[u8]) -> Option<Packet> {
    let mut value = Packet::default();
    while !input.is_empty() {
        match varint(&mut input)? {
            8 => value.id = varint(&mut input)? as i64,
            18 => value.name = str::from_utf8(data(&mut input)?).ok()?.to_owned(),
            24 => value.active = varint(&mut input)? != 0,
            34 => position(data(&mut input)?, &mut value.point)?,
            40 => value.values.push(varint(&mut input)? as i32),
            42 => {
                let mut packed = data(&mut input)?;
                while !packed.is_empty() {
                    value.values.push(varint(&mut packed)? as i32);
                }
            }
            tag => skip(&mut input, tag)?,
        }
    }
    Some(value)
}

fn write(out: &mut Vec<u8>, mut n: u64) {
    while n >= 128 {
        out.push(n as u8 | 128);
        n >>= 7;
    }
    out.push(n as u8);
}

fn width(n: u64) -> usize {
    (64 - (n | 1).leading_zeros()).div_ceil(7) as usize
}

fn field(out: &mut Vec<u8>, tag: u8, n: u64) {
    if n != 0 {
        out.push(tag);
        write(out, n);
    }
}

pub fn encode(packet: &Packet) -> Vec<u8> {
    let mut out = Vec::with_capacity(64);
    field(&mut out, 8, packet.id as u64);
    if !packet.name.is_empty() {
        out.push(18);
        write(&mut out, packet.name.len() as u64);
        out.extend(packet.name.as_bytes());
    }
    field(&mut out, 24, u64::from(packet.active));

    let x = packet.point.x as u64;
    let y = packet.point.y as u64;
    let size = |n| if n == 0 { 0 } else { 1 + width(n) };
    out.push(34);
    write(&mut out, (size(x) + size(y)) as u64);
    field(&mut out, 8, x);
    field(&mut out, 16, y);
    if !packet.values.is_empty() {
        out.push(42);
        let size = packet
            .values
            .iter()
            .map(|&x| width(x as u64))
            .sum::<usize>();
        write(&mut out, size as u64);
        for &value in &packet.values {
            write(&mut out, value as u64);
        }
    }
    out
}
