# Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
# SPDX-License-Identifier: MIT

"""Reuse verified external comparisons independently of the ATL build."""
import hashlib
import json
import platform
import tempfile
from datetime import datetime, timezone
from functools import cache
from pathlib import Path

from measure import ENV, ROOT, absolute, save, version

TOOLS = ROOT / "tools"
FLAGS = {
    "csharp": ("DOTNET_ROOT", "DOTNET_TieredCompilation", "DOTNET_TieredPGO", "DOTNET_GCServer",
               "DOTNET_ReadyToRun", "DOTNET_EnableHWIntrinsic", "DOTNET_PROCESSOR_COUNT"),
    "go": ("GOARCH", "GOOS", "GOAMD64", "GOEXPERIMENT", "CGO_ENABLED", "GODEBUG", "GOMAXPROCS"),
    "rust": ("RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "CARGO_BUILD_TARGET", "RUSTC", "RUSTC_WRAPPER"),
}


def comparison_options(parser, *, dotnet=False):
    parser.add_argument("--force", action="store_true", help="remeasure and replace cached comparisons")
    parser.add_argument("--atl-only", action="store_true", help="omit external comparisons")
    if not dotnet:
        parser.add_argument("--no-rust", action="store_true", help="omit Rust")
    parser.add_argument("--cache-dir", type=absolute, default=ROOT / ".local-build/comparisons",
                        help="directory for reusable external measurements")


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


@cache
def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources(topic, language):
    folder = ROOT / "targeted" / topic / language
    if language == "csharp":
        yield from folder.glob("*.cs")
        yield from folder.glob("*.csproj")
    elif language == "go":
        yield ROOT / "go.mod"
        if (ROOT / "go.sum").exists():
            yield ROOT / "go.sum"
        yield from folder.glob("*.go")
        if topic not in ("harness", "concurrent"):
            yield from (ROOT / "internal/meter").glob("*.go")
    else:
        yield ROOT / "internal/rust/meter.rs"
        yield from folder.glob("*.rs")
        yield from folder.glob("Cargo.*")


def read_entry(path, key):
    try:
        entry = json.loads(path.read_bytes())
        if entry["key"] == key and entry["digest"] == digest(entry["data"]):
            return entry["data"]
    except (FileNotFoundError, ValueError, TypeError, KeyError):
        pass
    return None


def write_entry(path, key, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"key": key, "data": data, "digest": digest(data)}
    # A failed/interrupted refresh must leave the last good result readable.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        out.write(json.dumps(entry).encode())
    Path(out.name).replace(path)


class Comparisons:
    def __init__(self, args, runner, target=None, *, helpers=()):
        self.args = args
        self.scripts = [Path(runner), TOOLS / "measure.py", TOOLS / "target.py", Path(__file__)]
        self.scripts.extend(TOOLS / name for name in helpers)
        self.host = [platform.node(), platform.platform(), platform.machine(), platform.processor()]
        self.platform = target.metadata() if target else {}
        self.pending = {}
        self.report = {}

    def needed(self, topic, language, inputs=None, *, cargo=False, **settings):
        """Call before generating, building or running the comparison."""
        args = self.args
        if args.atl_only or (language == "rust" and args.no_rust):
            return False
        files = list(inputs if inputs is not None else sources(topic, language))
        files.extend(self.scripts)
        compiler = {"rust": "rustc", "go": "go", "csharp": "dotnet"}[language]
        tools = [version(compiler)]
        if cargo:
            tools.append(version("cargo"))
        key = digest({
            "topic": topic, "language": language, "tools": tools,
            "host": self.host, "target": self.platform,
            "environment": {k: ENV.get(k) for k in FLAGS[language]},
            "sources": {p.resolve().relative_to(ROOT).as_posix(): file_hash(p) for p in files},
            "samples": args.samples, "settings": settings,
        })
        path = args.cache_dir / topic / language / (key + ".json")
        hit = None if args.force else read_entry(path, key)
        self.pending[language] = (topic, path, key, hit)
        if hit is not None:
            print(f"Reusing {topic} {language} measured {hit['measured_at']}", flush=True)
        return hit is None

    def finish(self, rows, checks=None):
        """Validate fresh output before publishing any measurement in this group."""
        for language, (topic, _, _, hit) in self.pending.items():
            if hit is not None and hit["checks"] != checks:
                raise ValueError(f"{topic} differs from cached {language} output. Rerun with --force to compare live.")

        for language, (topic, path, key, hit) in self.pending.items():
            if hit is None:
                labels = {"go", "go2"} if language == "go" else {language}
                samples = {k: v for k, v in rows.items() if k.split(".")[-2] in labels}
                if not samples:
                    raise ValueError(f"missing {topic} measurements for {language}")
                stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                write_entry(path, key, {"rows": samples, "checks": checks, "measured_at": stamp})
            else:
                rows.update(hit["rows"])
                stamp = hit["measured_at"]
            self.report.setdefault(topic, {})[language] = {
                "cached": hit is not None, "measured_at": stamp, "key": key,
            }
        self.pending.clear()

    def save(self, rows):
        save(self.args.out, rows, self.args.samples, self.platform, self.report)
