"""Build the Go comparison on the host, run both programs on the same target."""
from pathlib import Path

from measure import ENV, run


class Target:
    def __init__(self, darling=False):
        self.darling = darling

    def build_go(self, folder, binary, *, test=False):
        flags = []
        env = ENV
        if self.darling:
            # Darling maps Go's zero-VM-size DWARF segment over __LINKEDIT.
            flags = ["-ldflags=-w"]
            env = dict(ENV, GOOS="darwin", GOARCH="amd64", CGO_ENABLED="0")
        action = ["test", "-c"] if test else ["build"]
        run("go", *action, *flags, "-o", binary, ".", cwd=folder, env=env)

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
        return {
            "target": "Darling " + self.run("/usr/bin/uname", "-sr")[0],
            "go_flags": "-ldflags=-w GOMAXPROCS=1 GODEBUG=asyncpreemptoff=1",
        }


def target_option(parser):
    parser.add_argument(
        "--darling", action="store_true",
        help="run Mach-O binaries with Darling on Linux, using a macOS ATL toolchain",
    )
