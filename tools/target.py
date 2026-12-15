# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Build native comparisons and run all programs on the same target."""
from pathlib import Path

from measure import ENV, EXE, run


class Target:
    def __init__(self, darling=False, *, go_test=False):
        self.darling = darling
        self.go_test = go_test

    def build_go(self, folder, binary):
        flags = []
        env = ENV
        if self.darling:
            # Darling maps Go's zero-VM-size DWARF segment over __LINKEDIT.
            flags = ["-ldflags=-w"]
            env = dict(ENV, GOOS="darwin", GOARCH="amd64", CGO_ENABLED="0")
            if self.go_test:
                # Go 1.27.1 faults in the forced GC before testing.B starts
                # under Darling. Its other collector completes the same cases.
                env["GOEXPERIMENT"] = "nogreenteagc"
        action = ["test", "-c"] if self.go_test else ["build"]
        run("go", *action, *flags, "-o", binary, ".", cwd=folder, env=env)

    def build_rust(self, source, binary, *, counted=False):
        flags = ["--edition=2024", "-C", "opt-level=3", "-C", "codegen-units=1"]
        if self.darling:
            flags.extend(["--target", "x86_64-apple-darwin"])
        if counted:
            flags.extend(["--cfg", "heap_stats"])
        run("rustc", *flags, source, "-o", binary)

    def rust_pair(self, folder, work, *args):
        commands = []
        for suffix, counted in (("", False), ("-mem", True)):
            binary = work / ("rust" + suffix + EXE)
            self.build_rust(folder / "main.rs", binary, counted=counted)
            commands.append([binary, *args])
        return commands

    def run(self, *args, go=False):
        if not self.darling:
            return run(*args)
        command = ["darling", "shell"]
        if go:
            # Parallel GC and async preemption can stall under Darling.
            command.extend(["/usr/bin/env", "GOMAXPROCS=1", "GODEBUG=asyncpreemptoff=1"])
        for arg in args:
            if isinstance(arg, Path):
                arg = "/Volumes/SystemRoot" + str(arg.resolve())
            command.append(arg)
        return run(*command, timeout=90)

    def metadata(self):
        if not self.darling:
            return {}
        flags = "-ldflags=-w GOMAXPROCS=1 GODEBUG=asyncpreemptoff=1"
        if self.go_test:
            flags += " GOEXPERIMENT=nogreenteagc"
        return {
            "target": "Darling " + self.run("/usr/bin/uname", "-sr")[0],
            "go_flags": flags,
        }


def target_option(parser):
    parser.add_argument(
        "--no-rust", action="store_true",
        help="omit the Rust comparison on hosts without a native Rust target",
    )
    parser.add_argument(
        "--darling", action="store_true",
        help="run Mach-O binaries with Darling on Linux, using a macOS ATL toolchain",
    )
