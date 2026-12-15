// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

#[path = "../../../internal/rust/meter.rs"]
mod meter;

use meter::Meter;
use std::collections::HashMap;
use std::hint::black_box;
use std::sync::LazyLock;

const PASSES: usize = 32;
const BATCH: usize = 8192;
const COMMANDS: [&str; 15] = [
    "help",
    "--help",
    "-h",
    "targets",
    "bootstrap",
    "link",
    "build",
    "run",
    "test",
    "asm",
    "obj",
    "types",
    "check",
    "parse",
    "tokens",
];
const RENDERS: [&str; 16] = [
    "renderer.mesh",
    "renderer.text",
    "renderer.quad",
    "renderer.line",
    "renderer.node",
    "renderer.tree",
    "renderer.view",
    "renderer.bone",
    "renderer.skin",
    "renderer.data",
    "renderer.path",
    "renderer.glow",
    "renderer.blur",
    "renderer.mask",
    "renderer.edge",
    "renderer.tile",
];

static COMMAND_IDS: LazyLock<HashMap<&'static str, i32>> = LazyLock::new(|| {
    COMMANDS
        .iter()
        .enumerate()
        .map(|(i, &s)| (s, i as i32 + 1))
        .collect()
});

fn dispatch(name: &str) -> i32 {
    match name {
        "help" => 1,
        "--help" => 2,
        "-h" => 3,
        "targets" => 4,
        "bootstrap" => 5,
        "link" => 6,
        "build" => 7,
        "run" => 8,
        "test" => 9,
        "asm" => 10,
        "obj" => 11,
        "types" => 12,
        "check" => 13,
        "parse" => 14,
        "tokens" => 15,
        _ => 0,
    }
}

fn render_id(name: &str) -> i32 {
    match name {
        "renderer.mesh" => 1,
        "renderer.text" => 2,
        "renderer.quad" => 3,
        "renderer.line" => 4,
        "renderer.node" => 5,
        "renderer.tree" => 6,
        "renderer.view" => 7,
        "renderer.bone" => 8,
        "renderer.skin" => 9,
        "renderer.data" => 10,
        "renderer.path" => 11,
        "renderer.glow" => 12,
        "renderer.blur" => 13,
        "renderer.mask" => 14,
        "renderer.edge" => 15,
        "renderer.tile" => 16,
        _ => 0,
    }
}

fn random() -> impl Iterator<Item = usize> {
    let mut state = 125692_u64;
    (0..BATCH).map(move |_| {
        state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
        (state >> 32) as usize
    })
}

fn stream(source: &[&str], weighted: bool) -> Vec<String> {
    random()
        .map(|r| {
            let index = if weighted {
                match r % 100 {
                    0..40 => 6,
                    40..65 => 7,
                    65..80 => 8,
                    80..90 => 12,
                    _ => (r / 100) % source.len(),
                }
            } else {
                r % source.len()
            };
            source[index].to_owned()
        })
        .collect()
}

fn measure<T>(label: &str, task: &str, keys: &[T], passes: usize, lookup: impl Fn(&T) -> i32) {
    let mut sum = 0;
    let clock = Meter::start();
    for _ in 0..passes {
        for key in black_box(keys) {
            sum += i64::from(lookup(key));
        }
    }
    clock.report(format_args!("{label}.{task}"), keys.len() * passes, sum);
}

fn probe(label: &str, source: &[&str], weighted: bool) {
    let keys = stream(source, weighted);
    let commands = LazyLock::force(&COMMAND_IDS);
    measure(label, "switch", &keys, PASSES, |key| dispatch(key));
    measure(label, "contains", &keys, PASSES, |key| {
        i32::from(commands.contains_key(key.as_str()))
    });
}

fn opcodes() {
    let keys: Vec<i32> = random().map(|i| (i & 15) as i32).collect();
    let costs = [1, 13, 4, 0, 90, 120, 18, 24, 9, 80, 2, 16, 10, 5, 3, 7];
    measure("opcode", "switch", &keys, PASSES, |&op| match op {
        0 => 1,
        1 => 13,
        2 => 4,
        3 => 0,
        4 => 90,
        5 => 120,
        6 => 18,
        7 => 24,
        8 => 9,
        9 => 80,
        10 => 2,
        11 => 16,
        12 => 10,
        13 => 5,
        14 => 3,
        15 => 7,
        _ => 0,
    });
    measure("opcode", "static", &keys, PASSES, |&op| costs[op as usize]);
}

fn main() {
    let commands = LazyLock::force(&COMMAND_IDS);
    let keys = COMMANDS.map(str::to_owned);
    let mut dynamic = HashMap::with_capacity(keys.len());
    for key in &keys {
        dynamic.insert(key.clone(), commands[key.as_str()]);
    }
    measure("commands", "static", &keys, 32768, |key| {
        commands[key.as_str()]
    });
    measure("commands", "mutable", &keys, 32768, |key| dynamic[key]);
    measure("commands", "switch", &keys, 32768, |key| dispatch(key));
    measure("commands", "contains", &keys, 32768, |key| {
        i32::from(commands.contains_key(key.as_str()))
    });
    probe("uniform", &COMMANDS, false);
    probe("weighted", &COMMANDS, true);
    probe("length", &["", "x", "new-file", "start-build"], false);
    probe(
        "miss",
        &[
            "co",
            "xyz",
            "page",
            "wrong",
            "random",
            "unknown",
            "something",
        ],
        false,
    );
    probe(
        "near",
        &[
            "helq",
            "--helz",
            "-t",
            "targats",
            "bootstraq",
            "line",
            "builx",
            "rug",
            "tent",
            "asc",
            "obx",
            "typez",
            "checq",
            "parss",
            "tokenz",
        ],
        false,
    );

    let strings = stream(&RENDERS, false);
    let renders: HashMap<_, _> = RENDERS
        .iter()
        .enumerate()
        .map(|(i, &s)| (s, i + 1))
        .collect();
    measure("prefix", "switch", &strings, PASSES, |key| render_id(key));
    measure("prefix", "contains", &strings, PASSES, |key| {
        i32::from(renders.contains_key(key.as_str()))
    });
    opcodes();
}
