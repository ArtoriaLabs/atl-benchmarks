use crate::Packet;

pub fn encode(packet: &Packet) -> Vec<u8> {
    serde_json::to_vec(packet).unwrap()
}

pub fn decode(data: &[u8]) -> Option<Packet> {
    serde_json::from_slice(data).ok()
}
