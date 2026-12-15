// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

use crate::{Packet, Position};

fn take<'a>(input: &mut &'a [u8], len: usize) -> Option<&'a [u8]> {
    let (value, rest) = input.split_at_checked(len)?;
    *input = rest;
    Some(value)
}

fn number<const N: usize>(input: &mut &[u8]) -> Option<[u8; N]> {
    take(input, N)?.try_into().ok()
}

fn size(input: &mut &[u8]) -> Option<usize> {
    Some(u32::from_le_bytes(number(input)?) as usize)
}

pub fn decode(mut input: &[u8]) -> Option<Packet> {
    let id = i64::from_le_bytes(number(&mut input)?);
    let len = size(&mut input)?;
    let name = str::from_utf8(take(&mut input, len)?).ok()?.to_owned();
    let active = match number(&mut input)? {
        [0] => false,
        [1] => true,
        _ => return None,
    };
    if number::<1>(&mut input)? != [1] || size(&mut input)? != 8 {
        return None;
    }
    let point = Position {
        x: i32::from_le_bytes(number(&mut input)?),
        y: i32::from_le_bytes(number(&mut input)?),
    };
    let count = size(&mut input)?;
    if count.checked_mul(4)? != input.len() {
        return None;
    }
    let values = input
        .chunks_exact(4)
        .map(|chunk| i32::from_le_bytes(chunk.try_into().unwrap()))
        .collect();
    Some(Packet {
        id,
        name,
        active,
        point,
        values,
    })
}

pub fn encode(packet: &Packet) -> Vec<u8> {
    let mut out = Vec::with_capacity(30 + packet.name.len() + packet.values.len() * 4);
    out.extend(packet.id.to_le_bytes());
    out.extend(u32::try_from(packet.name.len()).unwrap().to_le_bytes());
    out.extend(packet.name.as_bytes());
    out.push(u8::from(packet.active));
    out.push(1);
    out.extend(8_u32.to_le_bytes());
    out.extend(packet.point.x.to_le_bytes());
    out.extend(packet.point.y.to_le_bytes());
    out.extend(u32::try_from(packet.values.len()).unwrap().to_le_bytes());
    for value in &packet.values {
        out.extend(value.to_le_bytes());
    }
    out
}
