# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Measure ATL and C# class dispatch, traversal and ownership on the same host."""
import argparse
import tempfile
from pathlib import Path

from collection import build_atl, measure
from comparisons import Comparisons, comparison_options
from measure import ENV, ROOT, absolute, positive, run, version
from target import Target

FOLDER = ROOT / "targeted/classes"


def managed(work):
    project = FOLDER / "csharp/Classes.csproj"
    out = work / "csharp"
    env = dict(ENV, DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")
    run("dotnet", "build", project, "-c", "Release", "--disable-build-servers",
        "--artifacts-path", work / "artifacts", "-o", out, env=env)
    # Reuse the same optimized code for timing and managed byte counters.
    command = ["dotnet", out / "Classes.dll"]
    return command, command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atl", type=absolute, required=True)
    parser.add_argument("--baseline", type=absolute, help="earlier ATL with class dispatch support")
    parser.add_argument("--samples", type=positive, default=9)
    parser.add_argument("--out", type=Path, required=True)
    comparison_options(parser, dotnet=True)
    args = parser.parse_args()
    target = Target()
    comparisons = Comparisons(args, __file__, target, helpers=("collection.py",))
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as scratch:
        work = Path(scratch)
        entry = FOLDER / "atl/classes_bench.atl"
        programs = {"current": build_atl(args.atl, "", entry, work / "atl", work / "cache", target)}
        if args.baseline:
            programs["baseline"] = build_atl(args.baseline, "", entry, work / "old", work / "cache", target)
        if not args.atl_only:
            sdk = version("dotnet")
            major = sdk.split(".")[0]
            runtimes, _ = run("dotnet", "--list-runtimes")
            framework = [line.split()[1] for line in runtimes.splitlines()
                         if line.startswith(f"Microsoft.NETCore.App {major}.")]
            comparisons.platform.update(dotnet=sdk, runtimes=framework)
            if comparisons.needed("classes", "csharp"):
                programs["csharp"] = managed(work)
        rows, checksums = measure(programs, args.samples, target)
    comparisons.finish(rows, checksums)
    comparisons.save(rows)


if __name__ == "__main__":
    main()
