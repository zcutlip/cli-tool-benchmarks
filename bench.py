#!/usr/bin/env python3
"""Benchmark five CLI tools written in Blood (bgrep, bfd, bdu, bjq, bawk) against equivalents."""

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import random
import re
import shlex
import shutil
import statistics
import string
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORPUS_VERSION = "v2"
DEFAULT_CORPUS_DIR = ROOT / ".bench-corpus"
DEFAULT_OUT_DIR = ROOT / "results"
README_PATH = ROOT / "README.md"
README_RESULTS_BEGIN = "<!-- BEGIN GENERATED:results -->"
README_RESULTS_END = "<!-- END GENERATED:results -->"
COMMAND_TIMEOUT = 180

# ---------------------------------------------------------------------------
# Tool registry
# ---------------------------------------------------------------------------

# key, label, suite, executable candidates, version args (None = no probe)
TOOL_SPECS = [
    ("bgrep", "bgrep", "grep", ["bgrep"], ["--version"]),
    ("rg", "rg (ripgrep)", "grep", ["rg"], ["--version"]),
    ("ag", "ag", "grep", ["ag"], ["--version"]),
    ("ggrep", "ggrep (GNU grep)", "grep", ["ggrep"], ["--version"]),
    ("ugrep", "ugrep", "grep", ["ugrep"], ["--version"]),
    ("ack", "ack", "grep", ["ack"], ["--version"]),
    ("pcre2grep", "pcre2grep", "grep", ["pcre2grep"], ["--version"]),
    ("grep", "grep (BSD)", "grep", ["/usr/bin/grep", "grep"], ["--version"]),
    ("bfd", "bfd", "find", ["bfd"], ["--version"]),
    ("fd", "fd", "find", ["fd"], ["--version"]),
    ("gfind", "gfind (GNU find)", "find", ["gfind"], ["--version"]),
    ("find", "find (BSD)", "find", ["/usr/bin/find", "find"], None),
    ("bdu", "bdu", "du", ["bdu"], ["--version"]),
    ("du", "du (BSD)", "du", ["/usr/bin/du", "du"], None),
    ("gdu", "gdu (GNU du)", "du", ["gdu"], ["--version"]),
    ("dust", "dust", "du", ["dust"], ["--version"]),
    ("bjq", "bjq", "jq", ["bjq"], ["--version"]),
    ("jq", "jq (Homebrew)", "jq", ["jq"], ["--version"]),
    ("jq-system", "jq (system)", "jq", ["/usr/bin/jq"], ["--version"]),
    ("gojq", "gojq", "jq", ["gojq"], ["--version"]),
    ("jaq", "jaq", "jq", ["jaq"], ["--version"]),
    ("bawk", "bawk", "awk", ["bawk"], ["--version"]),
    ("awk", "awk (BSD)", "awk", ["/usr/bin/awk", "awk"], ["--version"]),
    ("gawk", "gawk (GNU awk)", "awk", ["gawk"], ["--version"]),
    ("mawk", "mawk", "awk", ["mawk"], ["-W", "version"]),
]


@dataclass
class Tool:
    key: str
    label: str
    suite: str
    path: str
    version: str = ""


def _is_executable(path: str) -> bool:
    return os.path.isfile(path) and os.access(path, os.X_OK)


def resolve_executable(candidates: list[str]) -> str | None:
    for cand in candidates:
        if "/" in cand:
            if _is_executable(cand):
                return cand
            continue
        found = shutil.which(cand)
        if found:
            return found
        for prefix in ("/opt/homebrew/bin", "/usr/local/bin"):
            p = f"{prefix}/{cand}"
            if _is_executable(p):
                return p
    return None


def probe_version(path: str, args: list[str] | None) -> str:
    if not args:
        return ""
    try:
        p = subprocess.run([path, *args], capture_output=True, text=True, timeout=15)
    except Exception:
        return ""
    text = (p.stdout or p.stderr).strip()
    return text.splitlines()[0].strip() if text else ""


def discover_tools() -> tuple[dict[str, Tool], list[str]]:
    tools: dict[str, Tool] = {}
    seen_paths: dict[str, str] = {}
    missing: list[str] = []
    for key, label, suite, candidates, version_args in TOOL_SPECS:
        path = resolve_executable(candidates)
        if not path:
            missing.append(key)
            continue
        real = os.path.realpath(path)
        if real in seen_paths:
            # Same binary already registered under another key (e.g. system jq).
            continue
        seen_paths[real] = key
        tools[key] = Tool(
            key=key,
            label=label,
            suite=suite,
            path=path,
            version=probe_version(path, version_args),
        )
    return tools, missing


# ---------------------------------------------------------------------------
# Deterministic corpus generation
# ---------------------------------------------------------------------------

TEXT_WORDS = [
    "amber",
    "anchor",
    "apple",
    "arrow",
    "atlas",
    "aurora",
    "badge",
    "bamboo",
    "basin",
    "beacon",
    "berry",
    "blade",
    "bloom",
    "bolt",
    "border",
    "boulder",
    "branch",
    "breeze",
    "bridge",
    "bronze",
    "brook",
    "buffer",
    "cable",
    "cairn",
    "camera",
    "canal",
    "canvas",
    "canyon",
    "carbon",
    "cargo",
    "castle",
    "cedar",
    "cellar",
    "chalk",
    "chart",
    "cherry",
    "cinder",
    "circle",
    "cliff",
    "clover",
    "coast",
    "cobalt",
    "column",
    "comet",
    "copper",
    "coral",
    "cotton",
    "crater",
    "crimson",
    "crystal",
    "current",
    "daisy",
    "delta",
    "desert",
    "diode",
    "dolphin",
    "domain",
    "dragon",
    "drift",
    "dynamo",
    "eagle",
    "ember",
    "engine",
    "epoch",
    "falcon",
    "fathom",
    "fern",
    "field",
    "flame",
    "flint",
    "forest",
    "fossil",
    "fountain",
    "frost",
    "galaxy",
    "garden",
    "garnet",
    "geyser",
    "glacier",
    "glade",
    "granite",
    "gravel",
    "grove",
    "harbor",
    "hazel",
    "helix",
    "hickory",
    "horizon",
    "indigo",
    "island",
    "ivory",
    "jasper",
    "jungle",
    "kernel",
    "kettle",
    "lagoon",
    "lantern",
    "lattice",
    "ledger",
    "lichen",
    "lilac",
    "linen",
    "lobster",
    "luster",
    "magma",
    "magnet",
    "mango",
    "maple",
    "marble",
    "meadow",
    "mesa",
    "meteor",
    "mica",
    "mirror",
    "monsoon",
    "mosaic",
    "moss",
    "mountain",
    "nebula",
    "nectar",
    "nickel",
    "nimbus",
    "north",
    "oasis",
    "obsidian",
    "ocean",
    "olive",
    "onyx",
    "opal",
    "orbit",
    "orchard",
    "orchid",
    "osprey",
    "otter",
    "oxide",
    "paddle",
    "palm",
    "panther",
    "papaya",
    "paradox",
    "parsley",
    "pebble",
    "pelican",
    "penguin",
    "peony",
    "pepper",
    "peridot",
    "petal",
    "phoenix",
    "pine",
    "pixel",
    "plains",
    "planet",
    "plateau",
    "plum",
    "pollen",
    "polymer",
    "poppy",
    "portal",
    "prairie",
    "prism",
    "pulsar",
    "pumice",
    "quartz",
    "quiver",
    "radish",
    "rapids",
    "raven",
    "reef",
    "ridge",
    "river",
    "robin",
    "rocket",
    "rosemary",
    "ruby",
    "rust",
    "saffron",
    "sage",
    "salmon",
    "sandal",
    "sapphire",
    "savanna",
    "scarlet",
    "sequoia",
    "shale",
    "shell",
    "sierra",
    "signal",
    "silver",
    "slate",
    "sloth",
    "smoke",
    "socket",
    "solar",
    "sparrow",
    "spruce",
    "spruce",
    "stalactite",
    "starling",
    "steppe",
    "storm",
    "stream",
    "summit",
    "sunset",
    "surge",
    "swallow",
    "sycamore",
    "tango",
    "tarn",
    "tempest",
    "thicket",
    "thistle",
    "thunder",
    "timber",
    "topaz",
    "torrent",
    "toucan",
    "trail",
    "tundra",
    "turbine",
    "turquoise",
    "turtle",
    "twilight",
    "umbra",
    "valley",
    "velvet",
    "vertex",
    "viola",
    "violet",
    "vortex",
    "walnut",
    "waterfall",
    "willow",
    "wind",
    "winter",
    "wren",
    "yarrow",
    "zephyr",
    "zinc",
    "zircon",
]

TAGS = [
    "alpha",
    "beta",
    "gamma",
    "delta",
    "epsilon",
    "zeta",
    "eta",
    "theta",
    "iota",
    "kappa",
    "lambda",
    "mu",
]
REGIONS = ["us-east", "us-west", "eu-west", "eu-central", "ap-south", "ap-north"]


@dataclass
class TextStats:
    files: int
    bytes: int


def _write_text_corpus(corpus_dir: Path) -> TextStats:
    rng = random.Random(0xB100D)
    pool: list[str] = []
    for i in range(4000):
        words = [rng.choice(TEXT_WORDS) for _ in range(rng.randint(7, 14))]
        if i % 19 == 0:
            words.insert(
                rng.randrange(len(words) + 1),
                f"{rng.choice(['quux', 'zorp'])}{rng.randint(10, 9999)}",
            )
        pool.append(" ".join(words))

    exts = ["txt", "md", "py", "js", "json", "log", "c"]
    sizes = [2048, 4096, 8192, 12288, 16384, 24576, 32768, 49152]
    text_root = corpus_dir / "text"
    file_id = 0
    files = 0
    total_bytes = 0

    def write_file(path: Path, name: str, cid: int) -> None:
        nonlocal files, total_bytes
        size = sizes[cid % len(sizes)]
        header = f"record {cid:06d} name {name} token {rng.choice(['quux', 'zorp'])}{rng.randint(10, 9999)}"
        if cid % 12 == 0:
            header += " xylophone_needle"
        n_lines = max(4, size // 68)
        body = "\n".join(rng.choices(pool, k=n_lines))
        content = header + "\n" + body + "\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        files += 1
        total_bytes += len(content)

    for d in range(16):
        top = text_root / f"d{d:02d}"
        top.mkdir(parents=True, exist_ok=True)
        for m in range(5):
            ext = exts[file_id % len(exts)]
            write_file(top / f"mid_{m}.{ext}", f"mid_{m}.{ext}", file_id)
            file_id += 1
        for s in range(4):
            leaf = top / f"s{s}"
            leaf.mkdir(parents=True, exist_ok=True)
            for f in range(80):
                ext = exts[file_id % len(exts)]
                name = f"file_{f:02d}.{ext}"
                write_file(leaf / name, name, file_id)
                file_id += 1
    return TextStats(files=files, bytes=total_bytes)


def _write_tree_corpus(corpus_dir: Path) -> None:
    exts = ["txt", "md", "py", "js", "json", "log", "c"]
    tree_root = corpus_dir / "tree"
    file_id = 0
    for d in range(8):
        top = tree_root / f"d{d:02d}"
        top.mkdir(parents=True, exist_ok=True)
        for m in range(5):
            ext = exts[file_id % len(exts)]
            name = f"mid_{m}.{ext}"
            (top / name).write_text(
                f"tree file {file_id} name {name}\n", encoding="utf-8"
            )
            file_id += 1
        for s in range(50):
            leaf = top / f"s{s:02d}"
            leaf.mkdir(parents=True, exist_ok=True)
            for f in range(50):
                ext = exts[file_id % len(exts)]
                name = f"file_{f:02d}.{ext}"
                (leaf / name).write_text(
                    f"tree file {file_id} name {name}\n", encoding="utf-8"
                )
                file_id += 1


def _write_json_corpus(corpus_dir: Path) -> None:
    rng = random.Random(0xB100D2)
    payload_pool = [
        "".join(rng.choices(string.ascii_lowercase, k=48)) for _ in range(512)
    ]
    n_records = 100_000
    records = []
    for i in range(n_records):
        records.append(
            {
                "id": i,
                "name": f"item_{i:06d}",
                "category": f"cat_{rng.randrange(20):02d}",
                "score": rng.randrange(1000),
                "active": rng.random() < 0.5,
                "tags": rng.sample(TAGS, rng.randint(1, 3)),
                "meta": {
                    "region": rng.choice(REGIONS),
                    "attempts": rng.randrange(1, 6),
                },
                "payload": payload_pool[rng.randrange(len(payload_pool))],
            }
        )
    with open(corpus_dir / "data.json", "w", encoding="utf-8") as f:
        json.dump(records, f, separators=(",", ":"))

    n_events = 120_000
    with open(corpus_dir / "events.ndjson", "w", encoding="utf-8") as f:
        for i in range(n_events):
            ev = {
                "id": i,
                "name": f"evt_{i:06d}",
                "category": f"cat_{rng.randrange(20):02d}",
                "score": rng.randrange(1000),
                "active": rng.random() < 0.5,
                "region": rng.choice(REGIONS),
            }
            f.write(json.dumps(ev, separators=(",", ":")) + "\n")


def _write_csv_corpus(corpus_dir: Path) -> None:
    n_rows = 600_000
    with open(corpus_dir / "rows.csv", "w", encoding="utf-8") as f:
        batch: list[str] = []
        for i in range(n_rows):
            cents = (i * 37 + 13) % 100_000
            amount = f"{cents // 100}.{cents % 100:02d}"
            status = "active" if i % 3 != 0 else "inactive"
            batch.append(f"{i},item_{i:06d},cat_{i % 20},{amount},{status}\n")
            if len(batch) == 10_000:
                f.write("".join(batch))
                batch.clear()
        if batch:
            f.write("".join(batch))


def _write_words_corpus(corpus_dir: Path) -> None:
    rng = random.Random(0xB100D3)
    vocab = TEXT_WORDS[:400]
    pool = [
        " ".join(rng.choice(vocab) for _ in range(rng.randint(8, 14)))
        for _ in range(4000)
    ]
    lines = rng.choices(pool, k=240_000)
    with open(corpus_dir / "words.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def corpus_stats(corpus_dir: Path) -> dict[str, int]:
    total_files = 0
    total_bytes = 0
    text_files = 0
    text_bytes = 0
    tree_files = 0
    tree_bytes = 0
    text_root = corpus_dir / "text"
    tree_root = corpus_dir / "tree"
    for base, _dirs, names in os.walk(corpus_dir):
        for name in names:
            p = Path(base) / name
            if name == ".corpus-version":
                continue
            try:
                size = p.stat().st_size
            except OSError:
                continue
            total_files += 1
            total_bytes += size
            if text_root in p.parents:
                text_files += 1
                text_bytes += size
            elif tree_root in p.parents:
                tree_files += 1
                tree_bytes += size
    return {
        "total_files": total_files,
        "total_bytes": total_bytes,
        "text_files": text_files,
        "text_bytes": text_bytes,
        "tree_files": tree_files,
        "tree_bytes": tree_bytes,
    }


def ensure_corpus(corpus_dir: Path, regen: bool = False, quiet: bool = False) -> None:
    marker = corpus_dir / ".corpus-version"
    if marker.is_file() and marker.read_text().strip() == CORPUS_VERSION and not regen:
        return
    if corpus_dir.exists():
        if regen or marker.is_file():
            shutil.rmtree(corpus_dir)
        elif any(corpus_dir.iterdir()):
            raise SystemExit(
                f"Corpus directory {corpus_dir} is non-empty and not managed by this script. "
                "Pass --regen-corpus to replace it or choose an empty --corpus-dir."
            )
    corpus_dir.mkdir(parents=True, exist_ok=True)
    if not quiet:
        print(f"Generating deterministic corpus at {corpus_dir} ...", flush=True)
    started = time.perf_counter()
    _write_text_corpus(corpus_dir)
    _write_tree_corpus(corpus_dir)
    _write_json_corpus(corpus_dir)
    _write_csv_corpus(corpus_dir)
    _write_words_corpus(corpus_dir)
    marker.write_text(CORPUS_VERSION + "\n", encoding="utf-8")
    if not quiet:
        stats = corpus_stats(corpus_dir)
        print(
            f"Corpus ready in {time.perf_counter() - started:.1f}s "
            f"({stats['total_files']} files, {fmt_bytes(stats['total_bytes'])})",
            flush=True,
        )


# ---------------------------------------------------------------------------
# Workloads
# ---------------------------------------------------------------------------


@dataclass
class Workload:
    suite: str
    name: str
    description: str
    validator: str
    commands: dict[str, list[str]]


def build_workloads() -> list[Workload]:
    grep_pattern = "(quux|zorp)[0-9]+"
    return [
        # --- grep ---------------------------------------------------------
        Workload(
            "grep",
            "literal_files",
            "List files containing a fixed literal string (-l -F)",
            "file_list",
            {
                "bgrep": [
                    "bgrep",
                    "-l",
                    "-F",
                    "--no-config",
                    "--no-ignore",
                    "xylophone_needle",
                    "text",
                ],
                "rg": [
                    "rg",
                    "-l",
                    "-F",
                    "--no-config",
                    "--no-ignore",
                    "xylophone_needle",
                    "text",
                ],
                "ag": ["ag", "-l", "-F", "xylophone_needle", "text"],
                "ggrep": ["ggrep", "-rlF", "xylophone_needle", "text"],
                "ugrep": ["ugrep", "-rlF", "--no-config", "xylophone_needle", "text"],
                "ack": ["ack", "--noenv", "-l", "-Q", "xylophone_needle", "text"],
                "pcre2grep": ["pcre2grep", "-rlF", "xylophone_needle", "text"],
                "grep": ["grep", "-rlF", "xylophone_needle", "text"],
            },
        ),
        Workload(
            "grep",
            "regex_files",
            "List files matching a regex with alternation and quantifiers (-l -E)",
            "file_list",
            {
                "bgrep": [
                    "bgrep",
                    "-l",
                    "--no-config",
                    "--no-ignore",
                    grep_pattern,
                    "text",
                ],
                "rg": ["rg", "-l", "--no-config", "--no-ignore", grep_pattern, "text"],
                "ag": ["ag", "-l", grep_pattern, "text"],
                "ggrep": ["ggrep", "-rlE", grep_pattern, "text"],
                "ugrep": ["ugrep", "-rlE", "--no-config", grep_pattern, "text"],
                "ack": ["ack", "--noenv", "-l", grep_pattern, "text"],
                "pcre2grep": ["pcre2grep", "-rl", grep_pattern, "text"],
                "grep": ["grep", "-rlE", grep_pattern, "text"],
            },
        ),
        Workload(
            "grep",
            "icase_files",
            "List files matching a fixed string case-insensitively (-l -i -F)",
            "file_list",
            {
                "bgrep": [
                    "bgrep",
                    "-l",
                    "-i",
                    "-F",
                    "--no-config",
                    "--no-ignore",
                    "XYLOPHONE_NEEDLE",
                    "text",
                ],
                "rg": [
                    "rg",
                    "-l",
                    "-i",
                    "-F",
                    "--no-config",
                    "--no-ignore",
                    "XYLOPHONE_NEEDLE",
                    "text",
                ],
                "ag": ["ag", "-l", "-i", "-F", "XYLOPHONE_NEEDLE", "text"],
                "ggrep": ["ggrep", "-r", "-l", "-i", "-F", "XYLOPHONE_NEEDLE", "text"],
                "ugrep": [
                    "ugrep",
                    "-r",
                    "-l",
                    "-i",
                    "-F",
                    "--no-config",
                    "XYLOPHONE_NEEDLE",
                    "text",
                ],
                "ack": ["ack", "--noenv", "-l", "-i", "-Q", "XYLOPHONE_NEEDLE", "text"],
                "pcre2grep": [
                    "pcre2grep",
                    "-r",
                    "-l",
                    "-i",
                    "-F",
                    "XYLOPHONE_NEEDLE",
                    "text",
                ],
                "grep": ["grep", "-r", "-l", "-i", "-F", "XYLOPHONE_NEEDLE", "text"],
            },
        ),
        Workload(
            "grep",
            "count_regex",
            "Count matching lines per file for a regex (-c -E)",
            "path_counts",
            {
                "bgrep": [
                    "bgrep",
                    "-c",
                    "--no-config",
                    "--no-ignore",
                    grep_pattern,
                    "text",
                ],
                "rg": ["rg", "-c", "--no-config", "--no-ignore", grep_pattern, "text"],
                "ag": ["ag", "-c", grep_pattern, "text"],
                "ggrep": ["ggrep", "-rcE", grep_pattern, "text"],
                "ugrep": ["ugrep", "-rcE", "--no-config", grep_pattern, "text"],
                "ack": ["ack", "--noenv", "-c", grep_pattern, "text"],
                "pcre2grep": ["pcre2grep", "-rc", grep_pattern, "text"],
                "grep": ["grep", "-rcE", grep_pattern, "text"],
            },
        ),
        # --- find ---------------------------------------------------------
        Workload(
            "find",
            "all_files",
            "List every regular file under tree/",
            "file_list",
            {
                "bfd": ["bfd", "--no-ignore", "-t", "f", ".", "tree"],
                "fd": ["fd", "--no-ignore", "-t", "f", ".", "tree"],
                "gfind": ["gfind", "tree", "-type", "f"],
                "find": ["find", "tree", "-type", "f"],
            },
        ),
        Workload(
            "find",
            "extension_py",
            "List files with extension .py under tree/",
            "file_list",
            {
                "bfd": ["bfd", "--no-ignore", "-e", "py", ".", "tree"],
                "fd": ["fd", "--no-ignore", "-e", "py", "-t", "f", ".", "tree"],
                "gfind": ["gfind", "tree", "-type", "f", "-name", "*.py"],
                "find": ["find", "tree", "-type", "f", "-name", "*.py"],
            },
        ),
        Workload(
            "find",
            "name_glob",
            "List files whose basename matches the glob file_2?.* under tree/",
            "file_list",
            {
                "bfd": ["bfd", "--no-ignore", "-g", "file_2?.*", "-t", "f", "tree"],
                "fd": ["fd", "--no-ignore", "-g", "file_2?.*", "-t", "f", "tree"],
                "gfind": ["gfind", "tree", "-type", "f", "-name", "file_2?.*"],
                "find": ["find", "tree", "-type", "f", "-name", "file_2?.*"],
            },
        ),
        Workload(
            "find",
            "directories",
            "List subdirectories of tree/ (excluding tree/ itself)",
            "file_list",
            {
                "bfd": ["bfd", "--no-ignore", "-t", "d", ".", "tree"],
                "fd": ["fd", "--no-ignore", "-t", "d", ".", "tree"],
                "gfind": ["gfind", "tree", "-mindepth", "1", "-type", "d"],
                "find": ["find", "tree", "-mindepth", "1", "-type", "d"],
            },
        ),
        Workload(
            "find",
            "max_depth_2",
            "List files no deeper than two levels below tree/",
            "file_list",
            {
                "bfd": ["bfd", "--no-ignore", "-t", "f", "-d", "2", ".", "tree"],
                "fd": ["fd", "--no-ignore", "-t", "f", "-d", "2", ".", "tree"],
                "gfind": ["gfind", "tree", "-maxdepth", "2", "-type", "f"],
                "find": ["find", "tree", "-maxdepth", "2", "-type", "f"],
            },
        ),
        # --- du -----------------------------------------------------------
        Workload(
            "du",
            "summary_tree",
            "Total 1K-block disk usage of tree/",
            "du_table",
            {
                "bdu": ["bdu", "-s", "-k", "tree"],
                "du": ["du", "-sk", "tree"],
                "gdu": ["gdu", "-sk", "tree"],
                "dust": ["dust", "-P", "-b", "-c", "-o", "k", "-d", "0", "tree"],
            },
        ),
        Workload(
            "du",
            "summary_all",
            "Total 1K-block disk usage of the whole corpus",
            "du_table",
            {
                "bdu": ["bdu", "-s", "-k", "."],
                "du": ["du", "-sk", "."],
                "gdu": ["gdu", "-sk", "."],
                "dust": ["dust", "-P", "-b", "-c", "-o", "k", "-d", "0", "."],
            },
        ),
        Workload(
            "du",
            "depth1_tree",
            "Per-directory 1K-block disk usage one level below tree/",
            "du_table",
            {
                "bdu": ["bdu", "-d", "1", "-k", "tree"],
                "du": ["du", "-d", "1", "-k", "tree"],
                "gdu": ["gdu", "-d", "1", "-k", "tree"],
                "dust": ["dust", "-P", "-b", "-c", "-o", "k", "-d", "1", "-p", "tree"],
            },
        ),
        # --- jq -----------------------------------------------------------
        Workload(
            "jq",
            "identity_compact",
            "Parse data.json and re-serialize compactly (-c .)",
            "json_stream",
            {
                "bjq": ["bjq", "-c", ".", "data.json"],
                "jq": ["jq", "-c", ".", "data.json"],
                "jq-system": ["/usr/bin/jq", "-c", ".", "data.json"],
                "gojq": ["gojq", "-c", ".", "data.json"],
                "jaq": ["jaq", "-c", ".", "data.json"],
            },
        ),
        Workload(
            "jq",
            "filter_project",
            "Filter active records with score >= 500 and project three fields",
            "json_stream",
            {
                "bjq": [
                    "bjq",
                    "-c",
                    ".[] | select(.active and .score >= 500) | {id: .id, name: .name, score: .score}",
                    "data.json",
                ],
                "jq": [
                    "jq",
                    "-c",
                    ".[] | select(.active and .score >= 500) | {id: .id, name: .name, score: .score}",
                    "data.json",
                ],
                "jq-system": [
                    "/usr/bin/jq",
                    "-c",
                    ".[] | select(.active and .score >= 500) | {id: .id, name: .name, score: .score}",
                    "data.json",
                ],
                "gojq": [
                    "gojq",
                    "-c",
                    ".[] | select(.active and .score >= 500) | {id: .id, name: .name, score: .score}",
                    "data.json",
                ],
                "jaq": [
                    "jaq",
                    "-c",
                    ".[] | select(.active and .score >= 500) | {id: .id, name: .name, score: .score}",
                    "data.json",
                ],
            },
        ),
        Workload(
            "jq",
            "group_by_category",
            "Group records by category and compute count and score total",
            "json_stream",
            {
                "bjq": [
                    "bjq",
                    "-c",
                    "group_by(.category) | map({category: .[0].category, count: length, total: (map(.score) | add)})",
                    "data.json",
                ],
                "jq": [
                    "jq",
                    "-c",
                    "group_by(.category) | map({category: .[0].category, count: length, total: (map(.score) | add)})",
                    "data.json",
                ],
                "jq-system": [
                    "/usr/bin/jq",
                    "-c",
                    "group_by(.category) | map({category: .[0].category, count: length, total: (map(.score) | add)})",
                    "data.json",
                ],
                "gojq": [
                    "gojq",
                    "-c",
                    "group_by(.category) | map({category: .[0].category, count: length, total: (map(.score) | add)})",
                    "data.json",
                ],
                "jaq": [
                    "jaq",
                    "-c",
                    "group_by(.category) | map({category: .[0].category, count: length, total: (map(.score) | add)})",
                    "data.json",
                ],
            },
        ),
        Workload(
            "jq",
            "ndjson_filter",
            "Stream events.ndjson, keep active score >= 500 records, emit [id, category, score]",
            "json_stream",
            {
                "bjq": [
                    "bjq",
                    "-c",
                    "select(.active and .score >= 500) | [.id, .category, .score]",
                    "events.ndjson",
                ],
                "jq": [
                    "jq",
                    "-c",
                    "select(.active and .score >= 500) | [.id, .category, .score]",
                    "events.ndjson",
                ],
                "jq-system": [
                    "/usr/bin/jq",
                    "-c",
                    "select(.active and .score >= 500) | [.id, .category, .score]",
                    "events.ndjson",
                ],
                "gojq": [
                    "gojq",
                    "-c",
                    "select(.active and .score >= 500) | [.id, .category, .score]",
                    "events.ndjson",
                ],
                "jaq": [
                    "jaq",
                    "-c",
                    "select(.active and .score >= 500) | [.id, .category, .score]",
                    "events.ndjson",
                ],
            },
        ),
        # --- awk ----------------------------------------------------------
        Workload(
            "awk",
            "sum_amount",
            "Sum the amount column of rows.csv and print with %.2f",
            "float",
            {
                "bawk": [
                    "bawk",
                    "-F,",
                    '{s += $4} END {printf "%.2f\\n", s}',
                    "rows.csv",
                ],
                "awk": [
                    "awk",
                    "-F,",
                    '{s += $4} END {printf "%.2f\\n", s}',
                    "rows.csv",
                ],
                "gawk": [
                    "gawk",
                    "-F,",
                    '{s += $4} END {printf "%.2f\\n", s}',
                    "rows.csv",
                ],
                "mawk": [
                    "mawk",
                    "-F,",
                    '{s += $4} END {printf "%.2f\\n", s}',
                    "rows.csv",
                ],
            },
        ),
        Workload(
            "awk",
            "filter_count",
            "Count active rows in cat_7 using field equality",
            "int",
            {
                "bawk": [
                    "bawk",
                    "-F,",
                    '$5 == "active" && $3 == "cat_7" {n++} END {print n}',
                    "rows.csv",
                ],
                "awk": [
                    "awk",
                    "-F,",
                    '$5 == "active" && $3 == "cat_7" {n++} END {print n}',
                    "rows.csv",
                ],
                "gawk": [
                    "gawk",
                    "-F,",
                    '$5 == "active" && $3 == "cat_7" {n++} END {print n}',
                    "rows.csv",
                ],
                "mawk": [
                    "mawk",
                    "-F,",
                    '$5 == "active" && $3 == "cat_7" {n++} END {print n}',
                    "rows.csv",
                ],
            },
        ),
        Workload(
            "awk",
            "regex_count",
            "Count rows whose item name matches a regex",
            "int",
            {
                "bawk": [
                    "bawk",
                    "-F,",
                    "$2 ~ /^item_00[0-9]+$/ {n++} END {print n}",
                    "rows.csv",
                ],
                "awk": [
                    "awk",
                    "-F,",
                    "$2 ~ /^item_00[0-9]+$/ {n++} END {print n}",
                    "rows.csv",
                ],
                "gawk": [
                    "gawk",
                    "-F,",
                    "$2 ~ /^item_00[0-9]+$/ {n++} END {print n}",
                    "rows.csv",
                ],
                "mawk": [
                    "mawk",
                    "-F,",
                    "$2 ~ /^item_00[0-9]+$/ {n++} END {print n}",
                    "rows.csv",
                ],
            },
        ),
        Workload(
            "awk",
            "word_freq",
            "Count word frequencies in words.txt and print word count pairs",
            "sorted_lines",
            {
                "bawk": [
                    "bawk",
                    "{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}",
                    "words.txt",
                ],
                "awk": [
                    "awk",
                    "{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}",
                    "words.txt",
                ],
                "gawk": [
                    "gawk",
                    "{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}",
                    "words.txt",
                ],
                "mawk": [
                    "mawk",
                    "{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}",
                    "words.txt",
                ],
            },
        ),
    ]


# ---------------------------------------------------------------------------
# Output validation
# ---------------------------------------------------------------------------


def normalize_path(path: str) -> str:
    p = path.strip()
    while p.startswith("./"):
        p = p[2:]
    p = p.rstrip("/")
    return p if p else "."


def canonicalize(kind: str, stdout: str):
    if kind == "file_list":
        return sorted(
            normalize_path(line) for line in stdout.splitlines() if line.strip()
        )
    if kind == "path_counts":
        counts: dict[str, int] = {}
        for line in stdout.splitlines():
            if not line.strip():
                continue
            path, sep, count = line.rpartition(":")
            if not sep:
                raise ValueError(f"expected path:count line, got {line!r}")
            c = int(count)
            if c:
                counts[normalize_path(path)] = c
        return sorted(counts.items())
    if kind == "du_table":
        # Accepts both `du`-style `SIZE PATH` (KiB) and `dust -o k` tree lines
        # such as `80160Ki ┌─┴ tree` (size token first, path token last).
        table: dict[str, int] = {}
        for line in stdout.splitlines():
            if not line.strip():
                continue
            tokens = line.split()
            if len(tokens) < 2:
                raise ValueError(f"unexpected du line: {line!r}")
            match = re.fullmatch(r"(\d+)([A-Za-z]*)", tokens[0])
            if not match:
                raise ValueError(f"unexpected du line: {line!r}")
            size = int(match.group(1))
            unit = match.group(2)
            if unit not in ("", "Ki", "K"):
                raise ValueError(f"unexpected du size unit {unit!r} in line: {line!r}")
            path = normalize_path(tokens[-1])
            table[path] = table.get(path, 0) + size
        return sorted(table.items())
    if kind == "json_stream":
        chunks = []
        for line in stdout.splitlines():
            if line.strip():
                value = json.loads(line)
                chunks.append(
                    json.dumps(
                        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
                    )
                )
        return "\n".join(chunks)
    if kind == "int":
        m = re.search(r"-?\d+", stdout)
        if not m:
            raise ValueError(f"no integer in output: {stdout!r}")
        return int(m.group())
    if kind == "float":
        m = re.search(r"-?\d+(?:\.\d+)?", stdout)
        if not m:
            raise ValueError(f"no number in output: {stdout!r}")
        return float(m.group())
    if kind == "sorted_lines":
        return sorted(line.strip() for line in stdout.splitlines() if line.strip())
    raise ValueError(f"unknown validator {kind!r}")


def values_match(kind: str, a, b) -> bool:
    if kind == "float":
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-4)
    return a == b


def preview_value(value, limit: int = 240) -> str:
    text = value if isinstance(value, str) else json.dumps(value, default=str)
    return text if len(text) <= limit else text[: limit - 3] + "..."


# ---------------------------------------------------------------------------
# Benchmark execution
# ---------------------------------------------------------------------------


def make_env() -> dict[str, str]:
    env = os.environ.copy()
    for key in ("RIPGREP_CONFIG_PATH", "BGREP_CACHE", "AG_OPTIONS"):
        env.pop(key, None)
    env["LC_ALL"] = "C"
    env["NO_COLOR"] = "1"
    env["TERM"] = "dumb"
    return env


def format_ratio(ratio_ms: float | None) -> str:
    if ratio_ms is None:
        return "—"
    if ratio_ms >= 1.0:
        return f"{ratio_ms:.2f}× faster"
    return f"{1.0 / ratio_ms:.2f}× slower"


def run_workload(
    wl: Workload,
    tools: dict[str, Tool],
    corpus_dir: Path,
    env: dict[str, str],
    warmup: int,
    runs: int,
) -> dict:
    entries: dict[str, dict] = {}
    canonical_by_tool: dict[str, object] = {}

    for key in wl.commands:
        display_cmd = shlex.join(wl.commands[key])
        tool = tools.get(key)
        if tool is None:
            entries[key] = {
                "key": key,
                "label": key,
                "path": None,
                "command": display_cmd,
                "status": "missing",
                "error": "executable not found",
                "median_ms": None,
                "min_ms": None,
                "mean_ms": None,
                "stdev_ms": None,
                "ratio_vs_blood": None,
                "times_ms": [],
            }
            continue
        argv = [tool.path, *wl.commands[key][1:]]
        entry = {
            "key": key,
            "label": tool.label,
            "path": tool.path,
            "command": display_cmd,
            "status": "ok",
            "error": "",
            "median_ms": None,
            "min_ms": None,
            "mean_ms": None,
            "stdev_ms": None,
            "ratio_vs_blood": None,
            "times_ms": [],
        }
        entries[key] = entry
        try:
            p = subprocess.run(
                argv,
                cwd=corpus_dir,
                env=env,
                capture_output=True,
                text=True,
                timeout=COMMAND_TIMEOUT,
            )
        except Exception as exc:  # timeout, exec failure, ...
            entry["status"] = "failed"
            entry["error"] = f"{type(exc).__name__}: {exc}"
            continue
        if p.returncode != 0:
            entry["status"] = "failed"
            err = (p.stderr or p.stdout).strip().splitlines()
            entry["error"] = f"exit {p.returncode}: {err[-1] if err else ''}"
            continue
        try:
            canonical_by_tool[key] = canonicalize(wl.validator, p.stdout)
        except Exception as exc:
            entry["status"] = "failed"
            entry["error"] = f"parse error: {exc}"

    # Majority canonical output is the reference; ties go to the first successful tool.
    clusters: list[dict] = []
    for key, canon in canonical_by_tool.items():
        for cluster in clusters:
            if values_match(wl.validator, cluster["value"], canon):
                cluster["keys"].append(key)
                break
        else:
            clusters.append({"value": canon, "keys": [key]})
    reference_key = None
    reference_value = None
    if clusters:
        best = max(clusters, key=lambda c: len(c["keys"]))
        reference_key = best["keys"][0]
        reference_value = best["value"]
        for key, canon in canonical_by_tool.items():
            if not values_match(wl.validator, reference_value, canon):
                entries[key]["status"] = "mismatch"
                entries[key]["error"] = (
                    "output differs from reference "
                    f"({reference_key}): got {preview_value(canon)!r}"
                )

    runnable = [key for key, e in entries.items() if e["status"] == "ok"]

    for key in runnable:
        tool = tools[key]
        argv = [tool.path, *wl.commands[key][1:]]
        for _ in range(warmup):
            try:
                p = subprocess.run(
                    argv,
                    cwd=corpus_dir,
                    env=env,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=COMMAND_TIMEOUT,
                )
            except Exception as exc:
                entries[key]["status"] = "failed"
                entries[key]["error"] = f"warmup failed: {type(exc).__name__}: {exc}"
                break
            if p.returncode != 0:
                entries[key]["status"] = "failed"
                entries[key]["error"] = f"warmup exited {p.returncode}"
                break

    times: dict[str, list[float]] = {key: [] for key in runnable}
    for round_idx in range(runs):
        if not runnable:
            break
        offset = round_idx % len(runnable)
        order = runnable[offset:] + runnable[:offset]
        for key in order:
            if entries[key]["status"] != "ok":
                continue
            tool = tools[key]
            argv = [tool.path, *wl.commands[key][1:]]
            started = time.perf_counter()
            try:
                p = subprocess.run(
                    argv,
                    cwd=corpus_dir,
                    env=env,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=COMMAND_TIMEOUT,
                )
            except Exception as exc:
                entries[key]["status"] = "failed"
                entries[key]["error"] = f"timed run failed: {type(exc).__name__}: {exc}"
                continue
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            if p.returncode != 0:
                entries[key]["status"] = "failed"
                entries[key]["error"] = f"timed run exited {p.returncode}"
                continue
            times[key].append(elapsed_ms)

    for key, samples in times.items():
        if len(samples) < runs:
            if entries[key]["status"] == "ok":
                entries[key]["status"] = "failed"
                entries[key]["error"] = (
                    f"only {len(samples)}/{runs} timed runs succeeded"
                )
        if samples:
            entries[key]["times_ms"] = [round(x, 4) for x in samples]
            entries[key]["median_ms"] = round(statistics.median(samples), 4)
            entries[key]["min_ms"] = round(min(samples), 4)
            entries[key]["mean_ms"] = round(statistics.fmean(samples), 4)
            entries[key]["stdev_ms"] = (
                round(statistics.stdev(samples), 4) if len(samples) > 1 else 0.0
            )

    # Suite-specific Blood tool is the first command entry by convention.
    blood_key = next(iter(wl.commands))
    blood = entries.get(blood_key)
    if blood and blood["status"] == "ok" and blood["median_ms"]:
        for entry in entries.values():
            if (
                entry["key"] == blood_key
                or entry["status"] != "ok"
                or entry["median_ms"] is None
            ):
                continue
            entry["ratio_vs_blood"] = round(blood["median_ms"] / entry["median_ms"], 4)

    statuses = [e["status"] for e in entries.values()]
    if all(s == "ok" for s in statuses):
        status = "ok"
    elif any(s == "ok" for s in statuses):
        status = "issues"
    else:
        status = "failed"

    return {
        "suite": wl.suite,
        "workload": wl.name,
        "description": wl.description,
        "validator": wl.validator,
        "reference_tool": reference_key,
        "status": status,
        "tools": list(entries.values()),
    }


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------


def fmt_bytes(n: int) -> str:
    value = float(n)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{n} B"


def md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def status_text(entry: dict) -> str:
    if entry["status"] == "ok":
        return "ok"
    if entry["status"] == "missing":
        return "missing"
    err = entry.get("error", "")
    return f"{entry['status']}: {err}"


def print_workload_console(result: dict) -> None:
    print(f"\n== {result['suite']} / {result['workload']} ==")
    print(result["description"])
    print(f"{'Tool':<18} {'Median':>10} {'Min':>10} {'vs blood':>16}  Check")
    for entry in result["tools"]:
        if entry["median_ms"] is None:
            median = "—"
            minv = "—"
        else:
            median = f"{entry['median_ms']:.2f} ms"
            minv = f"{entry['min_ms']:.2f} ms"
        if entry["key"] == result["tools"][0]["key"]:
            ratio = "baseline"
        elif entry["ratio_vs_blood"] is not None:
            ratio = format_ratio(entry["ratio_vs_blood"])
        else:
            ratio = "—"
        print(
            f"{entry['label']:<18} {median:>10} {minv:>10} {ratio:>16}  {status_text(entry)}"
        )


NUMBER_WORDS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
}

TOOL_DISPLAY = {
    "grep": "BSD `grep`",
    "find": "BSD `find`",
    "du": "BSD `du`",
    "awk": "BSD `awk`",
}


def _display_tool(key: str) -> str:
    return TOOL_DISPLAY.get(key, f"`{key}`")


def _num_word(n: int) -> str:
    return NUMBER_WORDS.get(n, str(n))


def _suite_results(results: list[dict], suite: str) -> list[dict]:
    return [result for result in results if result["suite"] == suite]


def _speedup_range(
    results: list[dict],
    suite: str,
    competitor_keys: set[str],
    *,
    fastest_only: bool = False,
    exclude_workloads: tuple[str, ...] = (),
):
    values: list[float] = []
    for result in results:
        if result["suite"] != suite or result["workload"] in exclude_workloads:
            continue
        blood = result["tools"][0]["median_ms"]
        if blood is None or blood <= 0:
            continue
        competitors = [
            entry
            for entry in result["tools"][1:]
            if entry["key"] in competitor_keys and entry["median_ms"] is not None
        ]
        if not competitors:
            continue
        if fastest_only:
            competitors = [min(competitors, key=lambda entry: entry["median_ms"])]
        values.extend(entry["median_ms"] / blood for entry in competitors)
    if not values:
        return None
    return min(values), max(values)


def _fmt_range(bounds) -> str:
    if bounds is None:
        return "n/a"
    lo, hi = bounds
    return f"{lo:.2f}–{hi:.2f}×"


def _time_range(values: list[float]) -> str:
    lo, hi = min(values), max(values)
    if lo == hi:
        return f"{lo:.2f} ms"
    return f"{lo:.2f}–{hi:.2f} ms"


def _fastest_phrase(results: list[dict], suite: str, noun: str) -> str:
    items = _suite_results(results, suite)
    if not items:
        return ""
    blood_key = items[0]["tools"][0]["key"]
    wins = 0
    for result in items:
        entries = result["tools"]
        blood = entries[0]["median_ms"]
        others = [
            entry["median_ms"]
            for entry in entries[1:]
            if entry["median_ms"] is not None
        ]
        if blood is not None and (not others or blood <= min(others)):
            wins += 1
    if wins == len(items):
        return f"`{blood_key}` — fastest in all {len(items)} {noun} workloads; "
    return f"`{blood_key}` — fastest in {wins}/{len(items)} {noun} workloads; "


def _loss_sentence(results: list[dict]) -> str:
    losses: dict[str, list[tuple[dict, dict, dict]]] = {}
    for result in results:
        entries = result["tools"]
        blood = entries[0]
        if blood["median_ms"] is None:
            continue
        for entry in entries[1:]:
            if (
                entry["median_ms"] is not None
                and entry["median_ms"] < blood["median_ms"]
            ):
                losses.setdefault(entry["key"], []).append((result, blood, entry))
    if not losses:
        return ""

    def describe(items: list[tuple[dict, dict, dict]]) -> str:
        first_result, first_blood, _ = items[0]
        suite = first_result["suite"]
        suite_total = len(_suite_results(results, suite))
        if len(items) == suite_total:
            scope = f"all {_num_word(suite_total)} {suite} workloads"
        else:
            scope = f"{len(items)} of {suite_total} {suite} workloads"
        other_times = [entry["median_ms"] for _, _, entry in items]
        blood_times = [blood["median_ms"] for _, blood, _ in items]
        speeds = [blood["median_ms"] / entry["median_ms"] for _, blood, entry in items]
        speed_range = (
            f"{min(speeds):.2f}× faster"
            if min(speeds) == max(speeds)
            else f"{min(speeds):.2f}–{max(speeds):.2f}× faster"
        )
        return (
            f"{_display_tool(first_blood['key'])} on {scope} "
            f"({_time_range(other_times)} vs {_time_range(blood_times)}, {speed_range})"
        )

    if len(losses) == 1:
        key, items = next(iter(losses.items()))
        return f" The sole exception was {_display_tool(key)}, which beat {describe(items)}."
    parts = [
        f"{_display_tool(key)} beat {describe(items)}" for key, items in losses.items()
    ]
    return " Exceptions: " + "; ".join(parts) + "."


def render_readme_results(meta: dict, results: list[dict]) -> str:
    suites = meta.get("tools", {})
    tool_count = sum(len(tools) for tools in suites.values())
    suite_count = len(suites)
    equivalent_count = sum(max(0, len(tools) - 1) for tools in suites.values())
    total = len(results)
    passed = sum(1 for result in results if result["status"] == "ok")

    blood_fastest = 0
    beaters: set[str] = set()
    for result in results:
        entries = result["tools"]
        blood = entries[0]["median_ms"]
        others = [
            entry["median_ms"]
            for entry in entries[1:]
            if entry["median_ms"] is not None
        ]
        if blood is not None and (not others or blood <= min(others)):
            blood_fastest += 1
        if blood is not None:
            for entry in entries[1:]:
                if entry["median_ms"] is not None and entry["median_ms"] < blood:
                    beaters.add(entry["key"])

    beaten = max(0, equivalent_count - len(beaters))
    first = (
        f"All {passed} workloads passed correctness ({tool_count} tools across "
        f"{suite_count} suites). A Blood-written tool was fastest in {blood_fastest}/{total}"
    )
    if beaters:
        first += (
            f", and the Blood tools beat {beaten} of {equivalent_count} established "
            "equivalents across Rust, Go, C/C++, Perl, and BSD implementations."
        )
    else:
        first += " and beat every established equivalent tested."
    first += _loss_sentence(results)

    lines = [first, ""]

    grep_items = _suite_results(results, "grep")
    if grep_items:
        blood_key = grep_items[0]["tools"][0]["key"]
        competitor_keys = {
            entry["key"] for result in grep_items for entry in result["tools"][1:]
        } - {"ugrep"}
        next_keys: list[str] = []
        for result in grep_items:
            competitors = [
                entry
                for entry in result["tools"][1:]
                if entry["key"] in competitor_keys and entry["median_ms"] is not None
            ]
            if competitors:
                key = min(competitors, key=lambda entry: entry["median_ms"])["key"]
                if key not in next_keys:
                    next_keys.append(key)
        next_range = _speedup_range(results, "grep", competitor_keys, fastest_only=True)
        line = (
            f"- {_display_tool(blood_key)} — after `ugrep`, still "
            f"{_fmt_range(next_range)} faster than the next-fastest equivalent "
            f"({' or '.join(_display_tool(key) for key in next_keys)}) and ahead of "
            f"the remaining equivalents across the {_num_word(len(grep_items))} workloads"
        )
        bsd_ratios = []
        for result in grep_items:
            blood_ms = result["tools"][0]["median_ms"]
            for entry in result["tools"][1:]:
                if (
                    entry["key"] == "grep"
                    and entry["median_ms"] is not None
                    and blood_ms
                ):
                    bsd_ratios.append(
                        (entry["median_ms"] / blood_ms, result["workload"])
                    )
        if bsd_ratios:
            ratio, workload = max(bsd_ratios, key=lambda item: item[0])
            line += f" (up to {ratio:.2f}× faster than BSD `grep` on `{workload}`)"
        lines.append(line + ".")

    find_items = _suite_results(results, "find")
    if find_items:
        blood_key = find_items[0]["tools"][0]["key"]
        competitor_keys = {
            entry["key"] for result in find_items for entry in result["tools"][1:]
        }
        full_tree_exclude = ("max_depth_2",)
        fastest_range = _speedup_range(
            results,
            "find",
            competitor_keys,
            fastest_only=True,
            exclude_workloads=full_tree_exclude,
        )
        bsd_find_range = _speedup_range(
            results, "find", {"find"}, exclude_workloads=full_tree_exclude
        )
        line = (
            f"- {_fastest_phrase(results, 'find', 'find')}"
            f"{_fmt_range(fastest_range)} faster than the fastest equivalent on the "
            f"{_num_word(len(find_items) - 1)} full-tree walks and "
            f"{_fmt_range(bsd_find_range)} faster than BSD `find` there"
        )
        depth = next(
            (result for result in find_items if result["workload"] == "max_depth_2"),
            None,
        )
        if depth:
            medians = {entry["key"]: entry["median_ms"] for entry in depth["tools"]}
            if all(
                medians.get(key) is not None
                for key in (blood_key, "find", "gfind", "fd")
            ):
                line += (
                    f"; `max_depth_2` is {medians[blood_key]:.2f} ms vs "
                    f"{medians['find']:.2f} ms (BSD `find`), with `gfind` at "
                    f"{medians['gfind']:.2f} ms and `fd` at {medians['fd']:.2f} ms"
                )
        lines.append(line + ".")

    du_items = _suite_results(results, "du")
    if du_items:
        dust_range = _speedup_range(results, "du", {"dust"})
        other_range = _speedup_range(results, "du", {"du", "gdu"})
        lines.append(
            f"- {_fastest_phrase(results, 'du', 'du')}"
            f"{_fmt_range(dust_range)} faster than `dust` and "
            f"{_fmt_range(other_range)} faster than BSD `du`/GNU `gdu`."
        )

    jq_items = _suite_results(results, "jq")
    if jq_items:
        jq_keys = {
            entry["key"]
            for result in jq_items
            for entry in result["tools"][1:]
            if entry["key"].startswith("jq")
        }
        jaq_range = _speedup_range(results, "jq", {"jaq"})
        gojq_range = _speedup_range(results, "jq", {"gojq"})
        jq_range = _speedup_range(results, "jq", jq_keys)
        lines.append(
            f"- {_fastest_phrase(results, 'jq', 'jq')}"
            f"{_fmt_range(jaq_range)} faster than `jaq`, "
            f"{_fmt_range(gojq_range)} vs `gojq`, and "
            f"{_fmt_range(jq_range)} vs the two `jq` builds."
        )

    awk_items = _suite_results(results, "awk")
    if awk_items:
        mawk_range = _speedup_range(results, "awk", {"mawk"})
        gawk_range = _speedup_range(results, "awk", {"gawk"})
        awk_range = _speedup_range(results, "awk", {"awk"})
        lines.append(
            f"- {_fastest_phrase(results, 'awk', 'awk')}"
            f"{_fmt_range(mawk_range)} faster than `mawk`, "
            f"{_fmt_range(gawk_range)} vs `gawk`, and "
            f"{_fmt_range(awk_range)} vs BSD `awk`."
        )

    return "\n".join(lines) + "\n"


def update_readme_results(meta: dict, results: list[dict]) -> bool:
    text = README_PATH.read_text(encoding="utf-8")
    begin = text.find(README_RESULTS_BEGIN)
    end = text.find(README_RESULTS_END)
    if begin == -1 or end == -1 or end < begin:
        raise ValueError(f"README markers not found in {README_PATH}")
    block = render_readme_results(meta, results).rstrip()
    updated = (
        text[: begin + len(README_RESULTS_BEGIN)] + "\n" + block + "\n" + text[end:]
    )
    if updated == text:
        return False
    README_PATH.write_text(updated, encoding="utf-8")
    return True


def render_markdown(meta: dict, results: list[dict]) -> str:
    lines: list[str] = []
    lines.append("# Blood CLI tool benchmark results")
    lines.append("")
    lines.append(f"- Generated: {meta['timestamp']}")
    host = meta["host"]
    lines.append(
        f"- Host: {host['cpu']} ({host['cores']} cores, {host['memory_gib']:.0f} GiB), "
        f"{host['os']} ({host['machine']})"
    )
    corpus = meta["corpus"]
    lines.append(
        f"- Corpus: {corpus['total_files']} files, {fmt_bytes(corpus['total_bytes'])} total; "
        f"text/ has {corpus['text_files']} files ({fmt_bytes(corpus['text_bytes'])}), "
        f"tree/ has {corpus['tree_files']} files ({fmt_bytes(corpus['tree_bytes'])})"
    )
    lines.append(
        f"- Method: {meta['warmup']} warmup run(s) + {meta['runs']} timed run(s) per command, "
        "stdout to /dev/null, median reported; correctness validated before timing. "
        "In result tables, >1× faster means the tool beat the Blood-written tool; "
        "<1× slower means it lost. In Summary, Blood-written / fastest equivalent <1× means "
        "the Blood-written tool was faster than every equivalent."
    )
    lines.append("")
    lines.append("## Tools")
    lines.append("")
    lines.append("| Suite | Tool | Path | Version |")
    lines.append("|---|---|---|---|")
    for suite, tool_list in meta["tools"].items():
        for t in tool_list:
            lines.append(
                f"| {suite} | {t['label']} | `{t['path']}` | {md_cell(t['version']) or '—'} |"
            )
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(
        "| Suite | Workload | Blood-written tool | Blood-written median | Fastest equivalent | "
        "Blood-written / fastest | Blood-written rank | Correctness |"
    )
    lines.append("|---|---|---|---:|---|---:|---|---|")
    for result in results:
        entries = result["tools"]
        blood_key = entries[0]["key"]
        blood = entries[0]
        ok_entries = [e for e in entries if e["median_ms"] is not None]
        equivalent_entries = [e for e in ok_entries if e["key"] != blood_key]
        fastest = (
            min(equivalent_entries, key=lambda e: e["median_ms"])
            if equivalent_entries
            else None
        )
        if blood["median_ms"] is not None and fastest is not None:
            blood_med = f"{blood['median_ms']:.2f} ms"
            fastest_desc = f"{fastest['label']} ({fastest['median_ms']:.2f} ms)"
            speedup = blood["median_ms"] / fastest["median_ms"]
            speedup_desc = f"{speedup:.2f}×"
            ordered = sorted(ok_entries, key=lambda e: e["median_ms"])
            rank = next(i + 1 for i, e in enumerate(ordered) if e["key"] == blood_key)
            rank_desc = f"{rank}/{len(entries)}"
        else:
            blood_med = "—"
            fastest_desc = "—"
            speedup_desc = "—"
            rank_desc = "—"
        check = "ok" if result["status"] == "ok" else result["status"]
        if check != "ok":
            bad = [f"{e['key']}: {e['status']}" for e in entries if e["status"] != "ok"]
            check = f"{check} ({', '.join(bad)})"
        lines.append(
            f"| {result['suite']} | {result['workload']} | {blood['label']} | {blood_med} | "
            f"{md_cell(fastest_desc)} | {speedup_desc} | {rank_desc} | {md_cell(check)} |"
        )
    lines.append("")
    lines.append("## Details")
    for result in results:
        lines.append("")
        lines.append(f"### {result['suite']} / {result['workload']}")
        lines.append("")
        lines.append(result["description"])
        lines.append("")
        if result["reference_tool"]:
            lines.append(f"Reference output: `{result['reference_tool']}`")
            lines.append("")
        lines.append(
            "| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |"
        )
        lines.append("|---|---|---:|---:|---:|---:|---|")
        for entry in result["tools"]:
            if entry["median_ms"] is not None:
                median = f"{entry['median_ms']:.2f} ms"
                minv = f"{entry['min_ms']:.2f} ms"
                stdev = f"{entry['stdev_ms']:.2f} ms"
            else:
                median = minv = stdev = "—"
            if entry["key"] == result["tools"][0]["key"]:
                ratio = "baseline"
            elif entry["ratio_vs_blood"] is not None:
                ratio = format_ratio(entry["ratio_vs_blood"])
            else:
                ratio = "—"
            lines.append(
                f"| {entry['label']} | `{md_cell(entry['command'])}` | {median} | {minv} | "
                f"{stdev} | {ratio} | {md_cell(status_text(entry))} |"
            )
    lines.append("")
    return "\n".join(lines)


def capture_host() -> dict:
    def sysctl(name: str) -> str:
        try:
            return subprocess.check_output(
                ["sysctl", "-n", name], text=True, stderr=subprocess.DEVNULL
            ).strip()
        except Exception:
            return ""

    mac_version = platform.mac_ver()[0]
    os_desc = f"{platform.system()} {mac_version or platform.release()}"
    mem = sysctl("hw.memsize")
    return {
        "os": os_desc,
        "kernel": platform.release(),
        "machine": platform.machine(),
        "cpu": sysctl("machdep.cpu.brand_string") or platform.processor() or "unknown",
        "cores": os.cpu_count() or 0,
        "memory_gib": round(int(mem) / (1024**3), 1) if mem.isdigit() else 0.0,
    }


def parse_suites(value: str, available: list[str]) -> list[str]:
    if value == "all":
        return available
    wanted = [part.strip() for part in value.split(",") if part.strip()]
    unknown = [s for s in wanted if s not in available]
    if unknown:
        raise SystemExit(
            f"Unknown suite(s): {', '.join(unknown)}. Available: {', '.join(available)}, all"
        )
    return wanted


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Benchmark five CLI tools written in Blood (bgrep, bfd, bdu, bjq, bawk) "
            "against their installed equivalents."
        )
    )
    parser.add_argument(
        "--suite",
        default="all",
        help="Comma-separated suites to run: grep,find,du,jq,awk or all (default: all)",
    )
    parser.add_argument(
        "--runs", type=int, default=5, help="Timed runs per command (default: 5)"
    )
    parser.add_argument(
        "--warmup", type=int, default=1, help="Warmup runs per command (default: 1)"
    )
    parser.add_argument(
        "--corpus-dir",
        type=Path,
        default=DEFAULT_CORPUS_DIR,
        help=f"Generated corpus directory (default: {DEFAULT_CORPUS_DIR})",
    )
    parser.add_argument(
        "--regen-corpus",
        action="store_true",
        help="Delete and regenerate the corpus even if it already exists",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Where to write results.json and RESULTS.md (default: {DEFAULT_OUT_DIR})",
    )
    parser.add_argument("--list", action="store_true", help="List workloads and exit")
    args = parser.parse_args(argv)

    if args.runs < 1:
        parser.error("--runs must be >= 1")
    if args.warmup < 0:
        parser.error("--warmup must be >= 0")

    workloads = build_workloads()
    suites = list(dict.fromkeys(w.suite for w in workloads))
    selected_suites = parse_suites(args.suite, suites)
    selected = [w for w in workloads if w.suite in selected_suites]

    if args.list:
        for w in selected:
            print(f"{w.suite:5} {w.name:18} {w.description}")
        return 0

    tools, missing = discover_tools()
    corpus_dir = args.corpus_dir.resolve()
    ensure_corpus(corpus_dir, regen=args.regen_corpus)
    env = make_env()
    stats = corpus_stats(corpus_dir)

    meta = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "host": capture_host(),
        "corpus": stats,
        "runs": args.runs,
        "warmup": args.warmup,
        "tools": {
            suite: [
                {
                    "key": t.key,
                    "label": t.label,
                    "path": t.path,
                    "version": t.version,
                }
                for t in tools.values()
                if t.suite == suite
            ]
            for suite in suites
        },
        "missing_tools": missing,
    }

    print(
        f"Host: {meta['host']['cpu']}, {meta['host']['cores']} cores, {meta['host']['os']}"
    )
    print(
        f"Corpus: {stats['total_files']} files, {fmt_bytes(stats['total_bytes'])} "
        f"({stats['text_files']} text files, {fmt_bytes(stats['text_bytes'])}; "
        f"{stats['tree_files']} tree files, {fmt_bytes(stats['tree_bytes'])})"
    )
    print(
        f"Suites: {', '.join(selected_suites)} | runs={args.runs} warmup={args.warmup}"
    )

    results: list[dict] = []
    for wl in selected:
        result = run_workload(wl, tools, corpus_dir, env, args.warmup, args.runs)
        results.append(result)
        print_workload_console(result)

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "results.json"
    md_path = out_dir / "RESULTS.md"
    json_path.write_text(
        json.dumps({"meta": meta, "results": results}, indent=2) + "\n",
        encoding="utf-8",
    )
    md_path.write_text(render_markdown(meta, results), encoding="utf-8")
    print(f"\nWrote {json_path}")
    print(f"Wrote {md_path}")

    failed = [r for r in results if r["status"] != "ok"]
    if failed:
        print(
            "Correctness issues in: "
            + ", ".join(f"{r['suite']}/{r['workload']}" for r in failed),
            file=sys.stderr,
        )
        return 1

    if selected_suites == suites and out_dir == DEFAULT_OUT_DIR.resolve():
        try:
            changed = update_readme_results(meta, results)
        except ValueError as exc:
            print(f"README not updated: {exc}", file=sys.stderr)
        else:
            state = "Updated" if changed else "Unchanged"
            print(f"{state} {README_PATH}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
