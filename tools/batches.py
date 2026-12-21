# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Compare testing.B and std.testing.B in fresh processes, with checked totals."""
from measure import EXE, ordered, run
from target import Target


def go_results(log, names):
    for line in log.splitlines():
        if not line.startswith("Benchmark"):
            continue
        label, n, *cells = line.split()
        name = names[label.split("-")[0].removeprefix("Benchmark")]
        data = dict(zip(cells[1::2], map(float, cells[::2]), strict=True))
        yield name, int(n), int(data["checksum"]), data["ns/op"], data["allocs/op"], data["B/op"]


def raw_results(log):
    for line in log.splitlines():
        name, n, checksum, ns, *heap = line.split("\t")
        calls, size = [int(c) / int(n) for c in heap] if heap else (None, None)
        yield name, int(n), int(checksum), int(ns) / int(n), calls, size


def compare(args, work, rows, source, go_programs, names, expected, *, rust, rust_builder=None, atl_flags=()):
    commands = {}
    if rust:
        folder = source.parent.parent / "rust"
        build = rust_builder or Target().rust_pair
        timed, counted = build(folder, work, str(args.n))
        commands.update(rust=timed, rust_mem=counted)
    for name, binary in go_programs.items():
        commands[name] = [binary, "-test.bench=.", f"-test.benchtime={args.n}x", "-test.benchmem"]
    for name, compiler in (("atl", args.atl), ("before", args.baseline)):
        if not compiler:
            continue
        for counted in (False, True):
            variant = name + ("_mem" if counted else "")
            out = work / (variant + "-bench" + EXE)
            flags = ["-mem"] if counted else []
            run(compiler, "bench", "-c", *atl_flags, *flags, "-cache", work / "cache", "-o", out, source)
            commands[variant] = [out, "-raw", "-n", str(args.n)]

    for iteration in range(args.samples + 1):
        for lang, command in ordered(list(commands.items()), iteration):
            counted = lang.endswith("_mem")
            if counted and iteration:
                continue
            output, _ = run(*command)
            go = lang in go_programs
            results = go_results(output, names) if go else raw_results(output)
            seen = set()
            for name, n, checksum, ns, calls, size in results:
                if name in seen or n != args.n or checksum != expected[name] * n or ns <= 0:
                    raise ValueError(f"invalid {lang} sample: {output}")
                if (counted or go) != (calls is not None):
                    raise ValueError(f"unexpected {lang} allocation columns: {output}")
                seen.add(name)
                key = name + "." + lang.removesuffix("_mem")
                if iteration:
                    rows[key + ".ns"].append(ns)
                if counted or (go and iteration):
                    rows[key + ".requests"].append(calls)
                    rows[key + ".bytes"].append(size)
            if seen != (set(names.values()) if go else set(expected)):
                raise ValueError(f"incomplete results for {lang}: {output}")
