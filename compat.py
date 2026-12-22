#!/usr/bin/env python3
"""Drop-in compatibility audit for the five Blood CLI tools.

Two independent checks, both against the benchmark corpus:

* option congruence -- share of each equivalent's documented CLI options
  accepted by the Blood tool under the same spelling (and not colliding on a
  shared short flag's long meaning).
* byte parity -- deterministic probe commands run with identical argv against
  the Blood tool and every equivalent in its suite; raw stdout bytes and exit
  status must match.

The console report is styled for a terminal.  ``--json`` emits plain JSON for
scripts or agents.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import bench

ROOT = Path(__file__).resolve().parent
SUITES = ["grep", "find", "du", "jq", "awk"]
BLOOD_TOOL = {
    "grep": "bgrep",
    "find": "bfd",
    "du": "bdu",
    "jq": "bjq",
    "awk": "bawk",
}
PROBE_TIMEOUT = 120

# Help commands for tools that expose a structured option listing.
HELP_ARGS = {
    "bgrep": ["--help"],
    "rg": ["--help"],
    "ag": ["--help"],
    "ggrep": ["--help"],
    "ugrep": ["--help"],
    "ack": ["--help"],
    "pcre2grep": ["--help"],
    "bfd": ["--help"],
    "fd": ["--help"],
    "gfind": ["--help"],
    "bdu": ["--help"],
    "gdu": ["--help"],
    "dust": ["--help"],
    "bjq": ["--help"],
    "jq": ["--help"],
    "jq-system": ["--help"],
    "gojq": ["--help"],
    "jaq": ["--help"],
    "bawk": ["--help"],
    "gawk": ["--help"],
    "mawk": ["-W", "help"],
}

# BSD tools on macOS have no option-listing --help; these surfaces are taken
# from their man pages (plus --version for /usr/bin/awk, read from the binary).
BSD_FIND_TOKENS = """
-E -H -L -P -X -d -f -s -x -Bmin -Bnewer -Btime -acl -amin -anewer -atime
-cmin -cnewer -ctime -delete -depth -empty -exec -execdir -flags -fstype -gid
-group -ignore_readdir_race -ilname -iname -inum -ipath -iregex -iwholename
-links -lname -ls -maxdepth -mindepth -mmin -mnewer -mount -mtime -name -newer
-newerXY -nogroup -noignore_readdir_race -noleaf -nouser -ok -okdir -path -perm
-print -print0 -prune -quit -regex -samefile -size -sparse -type -uid -user
-wholename -xattr -xattrname -not -false -true
"""
CURATED_HELP = {
    "awk": """\
  -F fs
  -v var=value
  -f progfile
  -safe
  --version
""",
    "du": """\
  --libxo
  -A
  -B blocksize
  -H
  -I mask
  -L
  -P
  -a
  -c
  -d depth
  -g
  -h
  -k
  -l
  -m
  -n
  -r
  -s
  --si
  -t threshold
  -x
""",
    "find": "\n".join("  " + tok for tok in BSD_FIND_TOKENS.split()) + "\n",
    "grep": """\
  -A num, --after-context=num
  -a, --text
  -B num, --before-context=num
  -b, --byte-offset
  -C num, --context=num
  -c, --count
  --colour[=when], --color[=when]
  -D action, --devices=action
  -d action, --directories=action
  -E, --extended-regexp
  -e pattern, --regexp=pattern
  -F, --fixed-strings
  -f file, --file=file
  -G, --basic-regexp
  -H
  -h, --no-filename
  -I
  -i, --ignore-case
  -J, --bz2decompress
  -L, --files-without-match
  -l, --files-with-matches
  --mmap
  -M, --lzma
  -m num, --max-count=num
  -n, --line-number
  -O
  -o, --only-matching
  -p
  -q, --quiet, --silent
  -R, -r, --recursive
  -S
  -s, --no-messages
  -U, --binary
  -u
  -V, --version
  -v, --invert-match
  -w, --word-regexp
  -x, --line-regexp
  -y
  -z, --null-data
  -X, --xz
  -Z, --decompress
  --exclude pattern
  --exclude-dir pattern
  --include pattern
  --include-dir pattern
  --label
  --null
  --binary-files=value
  --line-buffered
""",
}

# Deterministic commands, identical argv on the Blood tool and each equivalent.
# Run with cwd = .bench-corpus.
PROBES = {
    "grep": [
        ("line-number", ["-n", "-F", "xylophone_needle", "text/d00/mid_0.txt"]),
        ("count", ["-c", "-F", "xylophone_needle", "text/d00/mid_0.txt"]),
        ("file-list", ["-l", "-F", "xylophone_needle", "text/d00/mid_0.txt"]),
        ("only-matching", ["-o", "-F", "quux", "text/d00/mid_0.txt"]),
        ("ignore-case", ["-i", "-F", "XYLOPHONE_NEEDLE", "text/d00/mid_0.txt"]),
        ("invert", ["-v", "-F", "quux", "text/d00/mid_0.txt"]),
        ("word", ["-w", "-F", "umbra", "text/d00/mid_0.txt"]),
        (
            "line-regexp",
            [
                "-x",
                "-F",
                "record 000000 name mid_0.txt token quux8763 xylophone_needle",
                "text/d00/mid_0.txt",
            ],
        ),
        ("max-count", ["-m", "2", "-F", "quux", "text/d00/mid_0.txt"]),
        ("context", ["-C", "1", "-F", "zorp3019", "text/d00/mid_0.txt"]),
        ("multiple-patterns", ["-e", "quux", "-e", "zorp", "-c", "text/d00/mid_0.txt"]),
        ("replace", ["-r", "MATCH", "-F", "quux", "text/d00/mid_0.txt"]),
        (
            "recursive-sorted",
            [
                "--sort",
                "path",
                "--no-config",
                "--no-ignore",
                "-l",
                "-F",
                "xylophone_needle",
                "text",
            ],
        ),
        (
            "recursive-sorted-count",
            [
                "--sort",
                "path",
                "--no-config",
                "--no-ignore",
                "-c",
                "-F",
                "xylophone_needle",
                "text",
            ],
        ),
        ("with-filename", ["-H", "-n", "-F", "xylophone_needle", "text/d00/mid_0.txt"]),
        ("column", ["--column", "-F", "xylophone_needle", "text/d00/mid_0.txt"]),
        ("vimgrep", ["--vimgrep", "-F", "quux", "text/d00/mid_0.txt"]),
        (
            "heading",
            ["--heading", "-n", "-F", "xylophone_needle", "text/d00/mid_0.txt"],
        ),
    ],
    "find": [
        ("glob-single", ["-g", "file_00.c", "text/d00/s0"]),
        ("extension-depth1", ["-e", "py", "-t", "f", "-d", "1", ".", "text/d00"]),
        ("exact-name", ["--exact", "mid_0.txt", "text/d00"]),
        ("dir-exact", ["-t", "d", "-d", "1", "--exact", "s0", "text/d00"]),
        ("print0", ["-0", "-g", "file_00.c", "text/d00/s0"]),
        ("absolute", ["-a", "-g", "file_00.c", "text/d00/s0"]),
        (
            "format",
            [
                "--format",
                "{}|{/}|{//}|{.}|{/.}",
                "-g",
                "file_00.c",
                "text/d00/s0",
            ],
        ),
        ("quiet-hit", ["-q", "-g", "file_00.c", "text/d00/s0"]),
        ("quiet-miss", ["-q", "-g", "nope_zzz", "text/d00"]),
        ("color-never", ["-c", "never", "-g", "file_00.c", "text/d00/s0"]),
        ("fixed-substring", ["-F", "file_00", "text/d00/s0"]),
        (
            "strip-cwd-prefix",
            ["--strip-cwd-prefix=always", "-g", "file_00.c", "text/d00/s0"],
        ),
        ("case-insensitive", ["-i", "-g", "FILE_00.C", "text/d00/s0"]),
        ("path-separator", ["--path-separator", ":", "-g", "file_00.c", "text/d00/s0"]),
    ],
    "du": [
        ("summary-k", ["-s", "-k", "tree"]),
        ("summary-bytes", ["-s", "-b", "tree"]),
        ("depth1-k", ["-d", "1", "-k", "tree"]),
        ("total-k", ["-c", "-k", "-d", "1", "tree"]),
        ("human", ["-h", "-s", "tree"]),
        ("si", ["--si", "-s", "tree"]),
        ("block-size", ["-B", "4096", "-s", "tree"]),
        ("apparent-conflict", ["-a", "-k", "tree"]),
        ("null-conflict", ["-0", "-k", "tree"]),
        ("dereference", ["-L", "-s", "-k", "tree"]),
        ("count-links", ["-l", "-s", "-k", "tree"]),
        ("one-fs", ["-x", "-s", "-k", "tree"]),
        ("summary-all", ["-s", "-k", "."]),
    ],
    "jq": [
        ("compact-slice", ["-c", ".[0:3]", "data.json"]),
        ("pretty-slice", [".[0:3]", "data.json"]),
        ("raw-output", ["-r", ".[0] | .name, .category", "data.json"]),
        ("join-output", ["-j", ".[0] | .name, .category", "data.json"]),
        ("sort-keys", ["-S", "-c", ".[0]", "data.json"]),
        ("slurp", ["-s", "-c", "length", "events.ndjson"]),
        ("raw-input", ["-R", "-s", "-c", "length", "rows.csv"]),
        ("null-input", ["-n", "-c", "[1,2,3] | map(. * 2)"]),
        ("exit-status-true", ["-e", "-n", "true"]),
        ("exit-status-false", ["-e", "-n", "false"]),
        ("args", ["-n", "--args", "-c", "$ARGS.positional", "a", "b"]),
        ("argjson", ["-n", "--argjson", "x", "5", "-c", "$x + 1"]),
        ("tab-indent", ["--tab", "-n", "{a:1}"]),
        ("indent4", ["--indent", "4", "-n", "{a:1}"]),
        ("raw-output0", ["--raw-output0", "-n", '"a", "b"']),
        (
            "filter-select",
            [
                "-c",
                ".[0:50] | map(select(.active and .score >= 500)) | .[0]",
                "data.json",
            ],
        ),
        ("ndjson", ["-c", "select(.active) | [.id, .score]", "events.ndjson"]),
        ("ascii-output", ["-a", "-n", '["é"]']),
        ("color-output", ["-C", "-n", "{a:1}"]),
        ("seq", ["--seq", "-n", "{a:1}"]),
        ("stream", ["-c", "--stream", "."], b"[1,2]"),
        ("stream-errors", ["-c", "--stream-errors", "."], b"[1,2"),
        ("build-configuration", ["--build-configuration"]),
        ("library-path", ["-L", ".", "-n", "."]),
    ],
    "awk": [
        ("sum-printf", ["-F,", '{s += $4} END {printf "%.2f\\n", s}', "rows.csv"]),
        ("field-count", ["-F,", "{n++} END {print n}", "rows.csv"]),
        (
            "regex-match",
            ["-F,", "$2 ~ /^item_00[0-9]+$/ {n++} END {print n}", "rows.csv"],
        ),
        (
            "word-freq",
            [
                "{for (i=1;i<=NF;i++) c[$i]++} END {for (w in c) print w, c[w]}",
                "words.txt",
            ],
        ),
        (
            "printf-formats",
            ['BEGIN { printf "%d|%05.2f|%s|%c|%e\\n", 42, 3.14159, "x", 65, 1234.5 }'],
        ),
        ("ofmt", ['BEGIN { x = 1/3; print x; OFMT="%.2f"; print x }']),
        (
            "substr-index-length",
            [
                'BEGIN { print substr("abcdef", 2, 3), index("abc", "b"), length("hello") }'
            ],
        ),
        (
            "split-substitute",
            [
                (
                    'BEGIN { n = split("a:b:c", arr, ":"); print n, arr[1], arr[3]; '
                    's="hello world"; gsub(/o/, "0", s); print s }'
                )
            ],
        ),
        ("var-assign", ["-v", "x=7", "BEGIN { print x * 6 }"]),
        ("numeric-format", ["BEGIN { print 1/3; print 1000000 * 1000000 }"]),
        ("escapes", ['BEGIN { print "a\\tb" }']),
        (
            "array-delete",
            ["BEGIN { a[1]=1; a[2]=2; delete a[1]; for (k in a) print k, a[k] }"],
        ),
    ],
}

# Bad usage and runtime error cases for exit-code and stream-separation checks.
# Each entry is (name, kind, argv); "usage" cases must exit 2.
ERROR_PROBES = {
    "grep": [
        (
            "unknown-flag",
            "usage",
            ["--no-such-flag", "xylophone_needle", "text/d00/mid_0.txt"],
        ),
        ("missing-value", "usage", ["-e"]),
        ("no-args", "usage", []),
        ("missing-file", "runtime", ["-F", "xylophone_needle", "no_such_file_xyz"]),
    ],
    "find": [
        ("unknown-flag", "usage", ["--no-such-flag"]),
        ("missing-value", "usage", ["--max-depth"]),
        ("invalid-value", "usage", ["-t", "bogus", ".", "text/d00"]),
        ("missing-path", "runtime", ["-t", "f", ".", "no_such_dir_xyz"]),
    ],
    "du": [
        ("unknown-flag", "usage", ["--no-such-flag"]),
        ("missing-value", "usage", ["-d"]),
        ("invalid-value", "usage", ["--max-depth", "notanumber", "."]),
        ("missing-path", "runtime", ["-s", "no_such_dir_xyz"]),
    ],
    "jq": [
        ("unknown-flag", "usage", ["--no-such-flag", "."]),
        ("invalid-value", "usage", ["--indent", "9", "-n", "."]),
        ("bad-filter", "program", ["-n", ".["]),
        ("missing-file", "runtime", ["-c", ".", "no_such_file_xyz"]),
    ],
    "awk": [
        ("unknown-flag", "usage", ["--no-such-flag"]),
        ("missing-value", "usage", ["-v"]),
        ("bad-program", "program", ["BEGIN {"]),
        ("missing-file", "runtime", ["{print}", "no_such_file_xyz"]),
    ],
}
ERROR_REPEATS = 3

# Probes whose output is human-facing presentation (ANSI styling).  They are
# compared with SGR sequences stripped; a raw-only mismatch is reported as
# cosmetic instead of counting against compatibility.
PRESENTATION_PROBES = {
    "jq": {"color-output"},
}


@dataclass
class OptionSurface:
    tokens: set[str] = field(default_factory=set)
    # single short flag -> long aliases defined on the same option line
    aliases: dict[str, set[str]] = field(default_factory=dict)
    source: str = "help"


LONG_RE = re.compile(r"--([A-Za-z][A-Za-z0-9_-]*)(?:\(([a-z]+)\))?")
NO_RE = re.compile(r"--\[no\]([A-Za-z][A-Za-z0-9_-]*)")
DASH_RE = re.compile(r"(?<![\w-])-([A-Za-z0-9.@%?_][A-Za-z0-9.@%?_-]*)")
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
ANSI_BYTES_RE = re.compile(rb"\x1b\[[0-9;]*m")


def parse_options(text: str, source: str = "help") -> OptionSurface:
    tokens: set[str] = set()
    aliases: dict[str, set[str]] = {}
    for line in text.splitlines():
        m = re.match(r"^([ \t]+)(-\S.*)$", line)
        if not m:
            continue
        indent, rest = m.groups()
        if "\t" not in indent and len(indent) > 6:
            continue
        if "\t" in line:
            cells = [c.strip() for c in line.split("\t") if c.strip()]
            spec = " ".join(c for c in cells if c.startswith("-"))
        else:
            spec = re.split(r"\s{2,}", rest, maxsplit=1)[0]
        if not re.match(r"^--?[A-Za-z0-9.@%?]", spec):
            continue
        longs: list[str] = []
        for name, suffix in LONG_RE.findall(spec):
            longs.append("--" + name)
            if suffix:
                longs.append("--" + name + suffix)
        for name in NO_RE.findall(spec):
            longs.extend(["--" + name, "--no-" + name])
        scrubbed = NO_RE.sub(" ", LONG_RE.sub(" ", spec))
        shorts = ["-" + tok for tok in DASH_RE.findall(scrubbed)]
        tokens.update(shorts)
        tokens.update(longs)
        if longs:
            for short in shorts:
                if len(short) == 2:
                    aliases.setdefault(short, set()).update(longs)
    return OptionSurface(tokens=tokens, aliases=aliases, source=source)


def option_surface(key: str, path: str) -> OptionSurface:
    if key in CURATED_HELP:
        return parse_options(CURATED_HELP[key], source="man")
    args = HELP_ARGS.get(key, ["--help"])
    try:
        proc = subprocess.run(
            [path, *args], capture_output=True, timeout=20, check=False
        )
        text = (proc.stdout + proc.stderr).decode("utf-8", "replace")
    except (OSError, subprocess.SubprocessError):
        text = ""
    return parse_options(text, source="help")


@dataclass
class ProbeResult:
    rc: int
    stdout: bytes
    stderr: bytes = b""
    error: str = ""


def probe_parts(probe: tuple) -> tuple[str, list[str], bytes | None]:
    name, argv = probe[0], probe[1]
    stdin = probe[2] if len(probe) > 2 else None
    return name, argv, stdin


def run_probe(
    path: str, args: list[str], cwd: Path, input_data: bytes | None = None
) -> ProbeResult:
    kwargs: dict = {}
    if input_data is not None:
        kwargs["input"] = input_data
    else:
        kwargs["stdin"] = subprocess.DEVNULL
    try:
        proc = subprocess.run(
            [path, *args],
            capture_output=True,
            cwd=cwd,
            timeout=PROBE_TIMEOUT,
            check=False,
            **kwargs,
        )
    except subprocess.TimeoutExpired:
        return ProbeResult(-1, b"", b"", "timeout")
    except Exception as exc:  # noqa: BLE001
        return ProbeResult(-1, b"", b"", f"spawn-error: {exc}")
    return ProbeResult(proc.returncode, proc.stdout, proc.stderr)


def run_error_probe(
    path: str, args: list[str], cwd: Path, repeats: int = ERROR_REPEATS
) -> dict:
    runs = [run_probe(path, args, cwd) for _ in range(repeats)]
    rcs = [run.rc for run in runs]
    errors = [run.error for run in runs if run.error]
    return {
        "rc": rcs[0],
        "rcs": rcs,
        "error": errors[0] if errors else "",
        "stable": not errors and len(set(rcs)) == 1,
        "stdout_empty": all(len(run.stdout) == 0 for run in runs),
        "stderr_nonempty": all(len(run.stderr) > 0 for run in runs),
        "stdout_bytes": max(len(run.stdout) for run in runs),
        "stderr_bytes": max(len(run.stderr) for run in runs),
    }


def error_hygiene(cases: dict[str, dict], probes: list[tuple]) -> dict:
    error_cases = [case for case in cases.values() if case["rc"] != 0]
    return {
        "usage_rc_2": all(
            cases[name]["rc"] == 2 for name, kind, _ in probes if kind == "usage"
        ),
        "stable": all(case["stable"] for case in cases.values()),
        "stdout_clean": all(case["stdout_empty"] for case in error_cases),
        "stderr_diagnostic": all(case["stderr_nonempty"] for case in error_cases),
    }


def evaluate_error_case(blood: dict, candidate: dict, kind: str) -> dict:
    reasons = []
    if blood["rc"] != candidate["rc"]:
        reasons.append(f"rc {blood['rc']} vs {candidate['rc']}")
    if kind == "usage":
        if blood["rc"] != 2:
            reasons.append(f"blood usage rc {blood['rc']} != 2")
        if candidate["rc"] != 2:
            reasons.append(f"candidate usage rc {candidate['rc']} != 2")
    if not blood["stable"] or not candidate["stable"]:
        reasons.append("rc unstable")
    if blood["rc"] != 0 and not blood["stdout_empty"]:
        reasons.append("blood stdout not empty")
    if candidate["rc"] != 0 and not candidate["stdout_empty"]:
        reasons.append("candidate stdout not empty")
    if blood["rc"] != 0 and not blood["stderr_nonempty"]:
        reasons.append("blood stderr empty")
    if candidate["rc"] != 0 and not candidate["stderr_nonempty"]:
        reasons.append("candidate stderr empty")
    if blood["error"] or candidate["error"]:
        reasons.append(blood["error"] or candidate["error"])
    return {
        "pass": not reasons,
        "reasons": reasons,
        "blood": blood,
        "candidate": candidate,
    }


def first_diff(a: bytes, b: bytes) -> int:
    limit = min(len(a), len(b))
    return next((i for i in range(limit) if a[i] != b[i]), limit)


def comparable_stdout(data: bytes, presentation: bool) -> bytes:
    return ANSI_BYTES_RE.sub(b"", data) if presentation else data


def compare_probe(
    ref: ProbeResult, got: ProbeResult, presentation: bool = False
) -> tuple[bool, dict]:
    if ref.error or got.error:
        return False, {
            "reason": ref.error or got.error,
            "rc_blood": ref.rc,
            "rc_equivalent": got.rc,
            "bytes_blood": len(ref.stdout),
            "bytes_equivalent": len(got.stdout),
        }
    ref_out = comparable_stdout(ref.stdout, presentation)
    got_out = comparable_stdout(got.stdout, presentation)
    same_out = ref_out == got_out
    same_rc = ref.rc == got.rc
    if same_out and same_rc:
        return True, {}
    reason = "rc-diff" if same_out else "stdout-diff"
    return False, {
        "reason": reason,
        "rc_blood": ref.rc,
        "rc_equivalent": got.rc,
        "bytes_blood": len(ref_out),
        "bytes_equivalent": len(got_out),
        "first_diff": first_diff(ref_out, got_out),
    }


def find_conflicts(a: OptionSurface, b: OptionSurface) -> list[dict]:
    conflicts = []
    for flag in sorted(a.aliases.keys() & b.aliases.keys()):
        a_long = a.aliases[flag]
        b_long = b.aliases[flag]
        if a_long and b_long and not (a_long & b_long):
            conflicts.append(
                {
                    "flag": flag,
                    "blood": sorted(a_long),
                    "candidate": sorted(b_long),
                }
            )
    return conflicts


UNKNOWN_MARKERS = (
    "unrecognized flag",
    "unrecognized option",
    "unrecognized argument",
    "unknown flag",
    "unknown option",
    "unexpected argument",
    "invalid option",
    "not an option",
)
UNSAFE_NAMES = {
    "delete",
    "exec",
    "execdir",
    "ok",
    "okdir",
    "output",
    "export",
    "import",
    "profile",
    "dump",
    "generate",
    "run-tests",
    "shell",
    "in-place",
    "pre",
    "pre-glob",
    "compress",
    "compress-level",
    "export-json",
    "output-json",
    "output-format",
    "save-config",
    "to",
    "from",
}
UNSAFE_SHORTS = {"-o", "-O", "-p", "-P", "-i", "-I", "-E", "-e", "-f", "-x", "-X", "-D"}


def can_probe_option(token: str) -> bool:
    if token in UNSAFE_SHORTS:
        return False
    if not token.startswith("--") and len(token) > 2:
        # Bare multi-letter find primaries risk being read as a short-flag cluster.
        return False
    name = token.lstrip("-")
    if name in UNSAFE_NAMES:
        return False
    return not any(
        bad in name for bad in ("delete", "exec", "in-place", "run-tests", "generate")
    )


def accepts_option_hidden(
    blood_path: str,
    token: str,
    blood_key: str,
    cache: dict[tuple[str, str], bool],
    cwd: Path,
) -> bool:
    """Check whether the Blood tool accepts a flag absent from its --help.

    Unknown options are a parse error before --help is considered by every
    Blood tool, so ``TOOL TOKEN --help`` cleanly separates accepted flags from
    rejected ones.  Flags whose use could write/execute are not probed.
    """
    if not can_probe_option(token):
        return False
    cache_key = (blood_key, token)
    if cache_key in cache:
        return cache[cache_key]
    try:
        proc = subprocess.run(
            [blood_path, token, "--help"],
            capture_output=True,
            cwd=cwd,
            timeout=15,
            check=False,
        )
        stderr = proc.stderr.decode("utf-8", "replace").lower()
    except (OSError, subprocess.SubprocessError):
        cache[cache_key] = False
        return False
    accepted = not any(marker in stderr for marker in UNKNOWN_MARKERS)
    cache[cache_key] = accepted
    return accepted


def evaluate_suite(
    suite: str,
    tools: dict[str, bench.Tool],
    corpus_dir: Path,
    hidden_cache: dict[tuple[str, str], bool],
) -> dict | None:
    blood_key = BLOOD_TOOL[suite]
    if blood_key not in tools:
        return None
    blood = tools[blood_key]
    surfaces = {key: option_surface(key, tool.path) for key, tool in tools.items()}
    bsurf = surfaces[blood_key]
    probes = PROBES[suite]

    refs: dict[str, ProbeResult] = {}
    for probe in probes:
        name, argv, stdin = probe_parts(probe)
        refs[name] = run_probe(blood.path, argv, corpus_dir, stdin)

    error_probes = ERROR_PROBES[suite]
    blood_errors = {
        name: run_error_probe(blood.path, argv, corpus_dir)
        for name, _kind, argv in error_probes
    }
    blood_error_hygiene = error_hygiene(blood_errors, error_probes)

    suite_hidden: set[str] = set()
    candidates = []
    for key, tool in tools.items():
        if tool.suite != suite or key == blood_key:
            continue
        csurf = surfaces[key]
        documented_missing = sorted(csurf.tokens - bsurf.tokens)
        hidden_accepted = [
            token
            for token in documented_missing
            if accepts_option_hidden(
                blood.path, token, blood_key, hidden_cache, corpus_dir
            )
        ]
        suite_hidden.update(hidden_accepted)
        b_accepted = bsurf.tokens | set(hidden_accepted)
        shared = b_accepted & csurf.tokens
        missing = sorted(csurf.tokens - b_accepted)
        extra = sorted(b_accepted - csurf.tokens)
        conflicts = find_conflicts(bsurf, csurf)
        conflict_flags = {c["flag"] for c in conflicts}
        congruent = shared - conflict_flags
        coverage = len(congruent) / len(csurf.tokens) if csurf.tokens else 0.0
        raw_shared = len(shared)
        union = len(b_accepted | csurf.tokens)
        jaccard = raw_shared / union if union else 0.0

        passed = 0
        raw_passed = 0
        failed: list[dict] = []
        cosmetic_diffs: list[dict] = []
        for probe in probes:
            name, argv, stdin = probe_parts(probe)
            ref = refs[name]
            got = run_probe(tool.path, argv, corpus_dir, stdin)
            presentation = name in PRESENTATION_PROBES.get(suite, set())
            ok, detail = compare_probe(ref, got, presentation=presentation)
            raw_ok = (
                not ref.error
                and not got.error
                and ref.stdout == got.stdout
                and ref.rc == got.rc
            )
            if raw_ok:
                raw_passed += 1
            if ok:
                passed += 1
                if presentation and not raw_ok:
                    cosmetic_diffs.append(
                        {
                            "probe": name,
                            "reason": "ansi-styling",
                            "raw_bytes_blood": len(ref.stdout),
                            "raw_bytes_equivalent": len(got.stdout),
                            "first_diff": first_diff(ref.stdout, got.stdout),
                        }
                    )
            else:
                failed.append({"probe": name, **detail})

        candidate_errors: dict[str, dict] = {}
        error_cases = []
        for name, kind, argv in error_probes:
            blood_obs = blood_errors[name]
            candidate_obs = run_error_probe(tool.path, argv, corpus_dir)
            candidate_errors[name] = candidate_obs
            result = evaluate_error_case(blood_obs, candidate_obs, kind)
            error_cases.append(
                {
                    "probe": name,
                    "kind": kind,
                    "pass": result["pass"],
                    "reasons": result["reasons"],
                    "blood_rc": blood_obs["rc"],
                    "candidate_rc": candidate_obs["rc"],
                    "blood": blood_obs,
                    "candidate": candidate_obs,
                }
            )
        errors_matched = sum(1 for case in error_cases if case["pass"])
        candidate_error_hygiene = error_hygiene(candidate_errors, error_probes)
        errors_ok = errors_matched == len(error_probes)

        full_options = not missing and not conflicts
        byte_exact = passed == len(probes)
        strict = full_options and byte_exact and errors_ok
        candidates.append(
            {
                "key": key,
                "label": tool.label,
                "version": tool.version,
                "options": {
                    "candidate_total": len(csurf.tokens),
                    "shared": raw_shared,
                    "congruent": len(congruent),
                    "coverage": round(coverage, 4),
                    "jaccard": round(jaccard, 4),
                    "missing": missing,
                    "extra": extra,
                    "accepted_undocumented": hidden_accepted,
                    "conflicts": conflicts,
                    "source": csurf.source,
                },
                "bytes": {
                    "passed": passed,
                    "total": len(probes),
                    "failed": failed,
                    "raw_passed": raw_passed,
                    "raw_exact": raw_passed == len(probes),
                    "cosmetic_diffs": cosmetic_diffs,
                },
                "errors": {
                    "matched": errors_matched,
                    "total": len(error_probes),
                    "hygiene": candidate_error_hygiene,
                    "cases": error_cases,
                },
                "full_options": full_options,
                "byte_exact": byte_exact,
                "errors_ok": errors_ok,
                "strict_drop_in": strict,
            }
        )
    candidates.sort(
        key=lambda c: (
            not c["strict_drop_in"],
            -c["options"]["jaccard"],
            -c["options"]["coverage"],
            -c["bytes"]["passed"],
            -c["bytes"]["raw_passed"],
            -c["errors"]["matched"],
            c["label"],
        )
    )
    return {
        "suite": suite,
        "blood": {
            "key": blood_key,
            "label": blood.label,
            "version": blood.version,
            "path": blood.path,
            "options": len(bsurf.tokens),
            "accepted_undocumented": sorted(suite_hidden),
        },
        "probes": [
            {
                "name": probe_parts(probe)[0],
                "argv": probe_parts(probe)[1],
                **(
                    {"presentation": True}
                    if probe_parts(probe)[0] in PRESENTATION_PROBES.get(suite, set())
                    else {}
                ),
                **(
                    {"stdin": probe_parts(probe)[2].decode("utf-8", "replace")}
                    if probe_parts(probe)[2] is not None
                    else {}
                ),
            }
            for probe in probes
        ],
        "error_probes": [
            {"name": name, "kind": kind, "argv": argv}
            for name, kind, argv in error_probes
        ],
        "blood_errors": blood_errors,
        "blood_error_hygiene": blood_error_hygiene,
        "candidates": candidates,
    }


# ---------------------------------------------------------------------------
# Console report
# ---------------------------------------------------------------------------

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
DIM = "\x1b[2m"
C_BLUE = "\x1b[38;5;75m"
C_CYAN = "\x1b[38;5;51m"
C_MINT = "\x1b[38;5;114m"
C_GOLD = "\x1b[38;5;220m"
C_ORANGE = "\x1b[38;5;215m"
C_ROSE = "\x1b[38;5;204m"
C_RED = "\x1b[38;5;203m"
C_PURPLE = "\x1b[38;5;141m"
C_GREY = "\x1b[38;5;245m"
C_WHITE = "\x1b[38;5;255m"


class Style:
    def __init__(self, enabled: bool):
        self.enabled = enabled

    def paint(self, code: str, text: str) -> str:
        if not self.enabled:
            return text
        return f"{code}{text}{RESET}"


def visible_len(text: str) -> int:
    return len(ANSI_RE.sub("", text))


def pad(text: str, width: int, align: str = "left") -> str:
    gap = max(0, width - visible_len(text))
    if align == "right":
        return " " * gap + text
    if align == "center":
        left = gap // 2
        return " " * left + text + " " * (gap - left)
    return text + " " * gap


def gradient(
    text: str, start=(255, 105, 180), end=(116, 184, 255), style: Style | None = None
) -> str:
    if style is None or not style.enabled:
        return text
    n = max(1, len(text) - 1)
    out = []
    for i, ch in enumerate(text):
        t = i / n
        r = int(start[0] + (end[0] - start[0]) * t)
        g = int(start[1] + (end[1] - start[1]) * t)
        b = int(start[2] + (end[2] - start[2]) * t)
        out.append(f"\x1b[38;2;{r};{g};{b}m{ch}")
    return "".join(out) + RESET


def bar(frac: float, width: int, style: Style) -> str:
    frac = max(0.0, min(1.0, frac))
    cells = frac * width
    full = int(cells)
    rem = cells - full
    partial_blocks = "▏▎▍▌▋▊▉"
    if full >= width:
        body = "█" * width
    else:
        partial = (
            partial_blocks[min(len(partial_blocks) - 1, int(rem * len(partial_blocks)))]
            if rem > 0.01
            else ""
        )
        body = "█" * full + partial + "░" * (width - full - (1 if partial else 0))
    if frac >= 0.999:
        code = C_MINT
    elif frac >= 0.75:
        code = C_CYAN
    elif frac >= 0.5:
        code = C_GOLD
    else:
        code = C_RED
    return style.paint(code, body)


def box_line(content: str, width: int, style: Style, border_color: str = C_GREY) -> str:
    inner = width - 4
    return (
        style.paint(border_color, "│")
        + " "
        + pad(content, inner)
        + " "
        + style.paint(border_color, "│")
    )


def box_top(
    width: int, style: Style, title: str = "", border_color: str = C_GREY
) -> str:
    if not title:
        return style.paint(border_color, "╭" + "─" * (width - 2) + "╮")
    plain = f"─ {title} "
    fill = max(0, width - 2 - visible_len(plain))
    return (
        style.paint(border_color, "╭─ ")
        + title
        + style.paint(border_color, " " + "─" * fill + "╮")
    )


def box_bottom(width: int, style: Style, border_color: str = C_GREY) -> str:
    return style.paint(border_color, "╰" + "─" * (width - 2) + "╯")


def badge(fit: str, strict: bool, style: Style) -> str:
    if strict:
        return style.paint(BOLD + C_MINT, "◆ drop-in")
    if fit == "byte-gap":
        return style.paint(C_GOLD, "◐ byte gap")
    if fit == "option-gap":
        return style.paint(C_GOLD, "▲ opt gap")
    if fit == "error-gap":
        return style.paint(C_GOLD, "◐ err gap")
    return style.paint(C_ROSE, "✕ diverges")


def fit_kind(candidate: dict) -> str:
    if candidate["strict_drop_in"]:
        return "strict"
    full_opts = (
        not candidate["options"]["missing"] and not candidate["options"]["conflicts"]
    )
    errors_ok = candidate["errors"]["matched"] == candidate["errors"]["total"]
    if full_opts and candidate["byte_exact"] and not errors_ok:
        return "error-gap"
    if full_opts and not candidate["byte_exact"]:
        return "byte-gap"
    if (
        not full_opts
        and candidate["byte_exact"]
        and not candidate["options"]["conflicts"]
        and errors_ok
    ):
        return "option-gap"
    return "diverges"


def fmt_options_list(items: list[str], limit: int = 6) -> str:
    if len(items) <= limit:
        return " ".join(items)
    return " ".join(items[:limit]) + f" … +{len(items) - limit} more"


def wrap_words(text: str, width: int) -> list[str]:
    words = text.split(" ")
    lines: list[str] = []
    current = ""
    for word in words:
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= width:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current or not lines:
        lines.append(current)
    return lines


def add_labeled(
    out: list[str],
    label: str,
    text: str,
    width: int,
    style: Style,
    border_color: str = C_PURPLE,
) -> None:
    prefix = f"  {label:<9} "
    avail = max(20, width - 4 - len(prefix))
    for i, part in enumerate(wrap_words(text, avail)):
        head = style.paint(C_CYAN, prefix) if i == 0 else " " * len(prefix)
        out.append(box_line(head + part, width, style, border_color))


TABLE_WIDTHS = [2, 19, 7, 16, 9, 6, 6, 10]


def table_row(cells: list[str], aligns: list[str]) -> str:
    return " ".join(
        pad(cell, width, align)
        for cell, width, align in zip(cells, TABLE_WIDTHS, aligns)
    )


def error_summary_text(panel: dict, candidate: dict) -> str:
    errors = candidate["errors"]
    matched = errors["matched"]
    total = errors["total"]
    failed = [case for case in errors["cases"] if not case["pass"]]
    parts = [f"{matched}/{total} error cases match"]
    for case in failed:
        if case["blood_rc"] != case["candidate_rc"]:
            parts.append(
                f"{case['probe']}: rc {case['blood_rc']} vs {case['candidate_rc']}"
            )
        else:
            parts.append(f"{case['probe']}: {', '.join(case['reasons'])}")
    for label, hygiene in (
        (panel["blood"]["label"], panel["blood_error_hygiene"]),
        (candidate["label"], errors["hygiene"]),
    ):
        if not hygiene["stable"]:
            parts.append(f"{label} rc unstable")
        if not hygiene["stdout_clean"]:
            parts.append(f"{label} stdout polluted")
        if not hygiene["stderr_diagnostic"]:
            parts.append(f"{label} stderr silent")
    if not any("unstable" in p or "polluted" in p or "silent" in p for p in parts):
        parts.append(f"stable ×{ERROR_REPEATS}, stdout clean, stderr diagnostic")
    if not failed:
        parts.insert(1, "usage rc 2")
    return "  ·  ".join(parts)


def title_identity(blood: dict) -> str:
    version = blood["version"].strip()
    if not version:
        return blood["label"]
    if version.startswith(blood["label"]):
        return version
    return f"{blood['label']} {version}"


def render_suite(panel: dict, style: Style, width: int) -> list[str]:
    lines: list[str] = []
    suite = panel["suite"]
    blood = panel["blood"]
    title = f"{suite.upper()}  ·  {title_identity(blood)}"
    title = (
        gradient(title, (255, 121, 198), (130, 170, 255), style)
        if style.enabled
        else title
    )
    lines.append("")
    lines.append(box_top(width, style, title, C_PURPLE))
    sub = (
        style.paint(C_GREY, f"{len(panel['probes'])} byte")
        + style.paint(C_GREY, "  ·  ")
        + style.paint(C_GREY, f"{len(panel['error_probes'])} error")
        + style.paint(C_GREY, "  ·  ")
        + style.paint(C_GREY, f"{len(panel['candidates'])} equivalents")
        + style.paint(C_GREY, "  ·  ")
        + style.paint(C_GREY, f"{blood['options']} documented flags")
    )
    hidden_blood = blood.get("accepted_undocumented", [])
    if hidden_blood:
        sub += style.paint(C_GREY, f"  ·  +{len(hidden_blood)} hidden")
    lines.append(box_line(sub, width, style, C_PURPLE))
    lines.append(box_line("", width, style, C_PURPLE))

    aligns = ["left", "left", "left", "left", "left", "left", "left", "left"]
    header = table_row(
        [
            "#",
            "equivalent",
            "options",
            "congruence",
            "conflicts",
            "bytes",
            "errors",
            "fit",
        ],
        aligns,
    )
    lines.append(box_line(style.paint(BOLD + C_GREY, header), width, style, C_PURPLE))
    lines.append(
        box_line(
            style.paint(C_GREY, "─" * min(width - 4, len(header))),
            width,
            style,
            C_PURPLE,
        )
    )

    for idx, cand in enumerate(panel["candidates"], start=1):
        opts = cand["options"]
        byt = cand["bytes"]
        errs = cand["errors"]
        kind = fit_kind(cand)
        is_top = idx == 1
        name_style = BOLD + (C_CYAN if is_top else C_WHITE)
        marker = "▸" if is_top else " "
        name = f"{marker} {cand['label']}"
        cov = opts["coverage"]
        if cov >= 0.999:
            cov_color = C_MINT
        elif cov >= 0.75:
            cov_color = C_CYAN
        elif cov >= 0.5:
            cov_color = C_GOLD
        else:
            cov_color = C_ROSE
        coverage_cell = (
            bar(cov, 8, style) + " " + style.paint(cov_color, f"{cov * 100:5.1f}%")
        )
        conflicts = (
            style.paint(BOLD + C_RED, str(len(opts["conflicts"])))
            if opts["conflicts"]
            else style.paint(C_GREY, "0")
        )
        cosmetic = cand["bytes"].get("cosmetic_diffs") or []
        bytes_suffix = "*" if cosmetic else ""
        if byt["passed"] == byt["total"]:
            bytes_cell = style.paint(
                C_MINT, f"{byt['passed']}/{byt['total']}{bytes_suffix}"
            )
        elif byt["passed"] >= byt["total"] / 2:
            bytes_cell = style.paint(
                C_GOLD, f"{byt['passed']}/{byt['total']}{bytes_suffix}"
            )
        else:
            bytes_cell = style.paint(
                C_ROSE, f"{byt['passed']}/{byt['total']}{bytes_suffix}"
            )
        if errs["matched"] == errs["total"]:
            errors_cell = style.paint(C_MINT, f"{errs['matched']}/{errs['total']}")
        elif errs["matched"] >= errs["total"] / 2:
            errors_cell = style.paint(C_GOLD, f"{errs['matched']}/{errs['total']}")
        else:
            errors_cell = style.paint(C_ROSE, f"{errs['matched']}/{errs['total']}")
        row = table_row(
            [
                style.paint(C_GREY, str(idx)),
                style.paint(name_style, name),
                style.paint(C_WHITE, f"{opts['shared']}/{opts['candidate_total']}"),
                coverage_cell,
                conflicts,
                bytes_cell,
                errors_cell,
                badge(kind, cand["strict_drop_in"], style),
            ],
            aligns,
        )
        lines.append(box_line(row, width, style, C_PURPLE))

    top = panel["candidates"][0]
    opts = top["options"]
    byt = top["bytes"]
    lines.append(box_line("", width, style, C_PURPLE))
    lines.append(
        box_line(style.paint(C_GREY, "─" * (width - 4)), width, style, C_PURPLE)
    )
    if top["strict_drop_in"]:
        head = style.paint(BOLD + C_MINT, "◆ STRICT DROP-IN  ") + style.paint(
            BOLD + C_WHITE, f"{blood['label']} replaces {top['label']}"
        )
        lines.append(box_line(head, width, style, C_PURPLE))
        opt_extra = ""
        if opts["accepted_undocumented"]:
            opt_extra = (
                f"  ·  {len(opts['accepted_undocumented'])} accepted though absent from "
                f"{blood['label']} --help"
            )
        add_labeled(
            lines,
            "options",
            f"{opts['candidate_total']}/{opts['candidate_total']} {top['label']} documented flags accepted"
            f"{opt_extra}  ·  +{len(opts['extra'])} extra flags on {blood['label']}",
            width,
            style,
        )
        add_labeled(
            lines,
            "bytes",
            f"{byt['passed']}/{byt['total']} identical-argv probes byte-identical  ·  stdout + exit code",
            width,
            style,
        )
        add_labeled(
            lines,
            "errors",
            error_summary_text(panel, top),
            width,
            style,
        )
    else:
        reason_bits = []
        if opts["missing"]:
            reason_bits.append(f"{len(opts['missing'])} missing")
        if opts["conflicts"]:
            reason_bits.append(f"{len(opts['conflicts'])} flag collisions")
        if not top["byte_exact"]:
            mismatches = byt["total"] - byt["passed"]
            reason_bits.append(
                f"{mismatches} byte mismatch{'es' if mismatches != 1 else ''}"
            )
        reason = ", ".join(reason_bits) if reason_bits else "not congruent"
        head = (
            style.paint(BOLD + C_GOLD, "◆ NEAREST MATCH  ")
            + style.paint(BOLD + C_WHITE, top["label"])
            + style.paint(C_GREY, f"  ·  {reason}")
        )
        lines.append(box_line(head, width, style, C_PURPLE))
        opt_extra = ""
        if opts["accepted_undocumented"]:
            opt_extra = (
                f"  ·  {len(opts['accepted_undocumented'])} accepted though absent from "
                f"{blood['label']} --help"
            )
        add_labeled(
            lines,
            "options",
            f"{opts['congruent']}/{opts['candidate_total']} congruent ({opts['coverage'] * 100:.1f}%)"
            f"  ·  {opts['shared']} shared tokens{opt_extra}"
            f"  ·  {len(opts['extra'])} extra on {blood['label']}",
            width,
            style,
        )
        add_labeled(
            lines,
            "bytes",
            f"{byt['passed']}/{byt['total']} identical-argv probes byte-identical  ·  stdout + exit code",
            width,
            style,
        )
        add_labeled(
            lines,
            "errors",
            error_summary_text(panel, top),
            width,
            style,
        )
        if byt["failed"]:
            add_labeled(
                lines,
                "failed",
                ", ".join(item["probe"] for item in byt["failed"]),
                width,
                style,
            )
        if opts["missing"]:
            add_labeled(
                lines,
                "missing",
                fmt_options_list(opts["missing"], 10),
                width,
                style,
            )
        if opts["conflicts"]:
            parts = [
                f"{c['flag']} {blood['label']} {','.join(c['blood'])} vs {top['label']} {','.join(c['candidate'])}"
                for c in opts["conflicts"]
            ]
            add_labeled(lines, "conflicts", "; ".join(parts), width, style)
    cosmetic = byt.get("cosmetic_diffs") or []
    if cosmetic:
        parts = [
            f"{d['probe']}: {d['reason']} ({d['raw_bytes_blood']} vs {d['raw_bytes_equivalent']} raw bytes; text identical)"
            for d in cosmetic
        ]
        add_labeled(lines, "cosmetic", "; ".join(parts), width, style)
    lines.append(box_bottom(width, style, C_PURPLE))
    return lines


def render_report(payload: dict, style: Style, verbose: bool = False) -> str:
    width = 100
    cols = shutil.get_terminal_size((width, 40)).columns
    width = max(88, min(cols, 108)) if cols > 0 else width
    lines: list[str] = []

    banner = "BLOOD CLI  ·  DROP-IN COMPATIBILITY AUDIT"
    lines.append("")
    lines.append(style.paint(C_GREY, "╭" + "─" * (width - 2) + "╮"))
    title = gradient(banner, (255, 110, 199), (88, 166, 255), style)
    if style.enabled:
        title = BOLD + title
    lines.append(box_line(title, width, style))
    sub = style.paint(
        C_GREY, "CLI option congruence  ×  byte-for-byte output equivalence"
    )
    lines.append(box_line(sub, width, style))
    suite_count = len(payload["suites"])
    meta = style.paint(
        C_GREY,
        f"{suite_count} suite{'s' if suite_count != 1 else ''}  ·  documented option surfaces  ·  deterministic corpus probes",
    )
    lines.append(box_line(meta, width, style))
    lines.append(style.paint(C_GREY, "╰" + "─" * (width - 2) + "╯"))
    lines.append("")

    strict = []
    others = []
    for suite in payload["suites"].values():
        top = suite["candidates"][0]
        if top["strict_drop_in"]:
            strict.append(f"{suite['blood']['label']} for {top['label']}")
        else:
            others.append(
                f"{suite['blood']['label']} for {top['label']} "
                f"({top['options']['coverage'] * 100:.0f}% flags, "
                f"{top['bytes']['passed']}/{top['bytes']['total']} bytes, "
                f"{top['errors']['matched']}/{top['errors']['total']} errors)"
            )
    lines.append(style.paint(C_GREY, "▌ ") + style.paint(BOLD + C_WHITE, "HEADLINE"))
    if strict:
        lines.append(
            "  "
            + style.paint(
                BOLD + C_MINT,
                f"strict drop-ins {len(strict)}/{len(payload['suites'])}  ",
            )
            + style.paint(C_WHITE, " · ".join(strict))
        )
    else:
        lines.append(
            "  "
            + style.paint(
                BOLD + C_GOLD, "strict drop-ins 0/{}".format(len(payload["suites"]))
            )
        )
    for item in others:
        lines.append(
            "  " + style.paint(C_GREY, "nearest  ") + style.paint(C_WHITE, item)
        )

    for panel in payload["suites"].values():
        lines.extend(render_suite(panel, style, width))

    if payload.get("missing_tools"):
        lines.append("")
        lines.append(
            style.paint(C_ROSE, "  missing tools  ")
            + style.paint(C_WHITE, ", ".join(payload["missing_tools"]))
        )

    if verbose:
        lines.append("")
        lines.append(
            style.paint(C_GREY, "▌ ") + style.paint(BOLD + C_WHITE, "FULL DETAIL")
        )
        for panel in payload["suites"].values():
            b = panel["blood"]
            for cand in panel["candidates"]:
                opts = cand["options"]
                bits = []
                if opts["missing"]:
                    bits.append("missing: " + " ".join(opts["missing"]))
                if opts["conflicts"]:
                    bits.append(
                        "collisions: "
                        + "; ".join(
                            f"{c['flag']} {','.join(c['blood'])} vs {','.join(c['candidate'])}"
                            for c in opts["conflicts"]
                        )
                    )
                if cand["bytes"]["failed"]:
                    bits.append(
                        "failed probes: "
                        + ", ".join(item["probe"] for item in cand["bytes"]["failed"])
                    )
                for cosmetic in cand["bytes"].get("cosmetic_diffs", []):
                    bits.append(
                        f"cosmetic: {cosmetic['probe']} {cosmetic['reason']} "
                        f"({cosmetic['raw_bytes_blood']} vs {cosmetic['raw_bytes_equivalent']} raw bytes)"
                    )
                errs = cand["errors"]
                bits.append(f"errors: {errs['matched']}/{errs['total']}")
                for case in errs["cases"]:
                    if not case["pass"]:
                        bits.append(
                            f"  {case['probe']} ({case['kind']}): "
                            + "; ".join(case["reasons"])
                        )
                if bits:
                    lines.append(
                        f"  {style.paint(C_CYAN, b['label'] + ' vs ' + cand['label'])}"
                    )
                    for bit in bits:
                        lines.append("    " + bit)

    lines.append("")
    lines.append(style.paint(C_GREY, "▌ ") + style.paint(BOLD + C_WHITE, "LEGEND"))
    legend = [
        ("options", "shared tokens / equivalent's documented options"),
        ("hidden", "accepted though absent from the Blood tool's --help (probed)"),
        ("congruence", "accepted under the same spelling, minus colliding short flags"),
        ("conflicts", "shared short flag bound to different long options"),
        (
            "bytes",
            "deterministic corpus probes, identical argv; stdout bytes + exit code (ANSI stripped for presentation probes)",
        ),
        (
            "cosmetic",
            "raw ANSI styling differs on a presentation probe; '*' marks such rows; not counted",
        ),
        (
            "errors",
            "bad-usage/error cases: rc parity, usage rc 2, stable x3, stdout empty, stderr non-empty",
        ),
        ("probes", "cwd = .bench-corpus; --json includes every argv and diff summary"),
    ]
    for key, text in legend:
        parts = wrap_words(text, max(20, width - 4 - 14))
        for i, part in enumerate(parts):
            prefix = "  " + pad(style.paint(C_CYAN, key), 12) if i == 0 else " " * 14
            lines.append(prefix + style.paint(C_GREY, part))
    lines.append("")
    return "\n".join(lines)


def build_payload(args) -> dict:
    tools, missing = bench.discover_tools()
    suites = bench.parse_suites(args.suite, SUITES)
    corpus_dir = (ROOT / ".bench-corpus").resolve()
    bench.ensure_corpus(corpus_dir, quiet=True)
    hidden_cache: dict[tuple[str, str], bool] = {}
    suite_panels = []
    for suite in suites:
        panel = evaluate_suite(suite, tools, corpus_dir, hidden_cache)
        if panel is not None:
            suite_panels.append(panel)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),  # noqa: UP017
        "corpus": ".bench-corpus",
        "tool_count": len(tools),
        "missing_tools": missing,
        "suites": {panel["suite"]: panel for panel in suite_panels},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Audit whether the Blood CLI tools are drop-in replacements for "
            "their installed equivalents: option congruence plus byte parity."
        )
    )
    parser.add_argument(
        "--suite",
        default="all",
        help="Comma-separated suites to check: grep,find,du,jq,awk or all (default: all)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print plain JSON instead of the terminal report",
    )
    parser.add_argument(
        "--color",
        choices=["auto", "always", "never"],
        default="auto",
        help="Colorize the terminal report (default: auto)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="List every missing option and failed probe",
    )
    args = parser.parse_args(argv)

    payload = build_payload(args)
    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    if args.color == "always":
        color = True
    elif args.color == "never":
        color = False
    else:
        color = (
            sys.stdout.isatty()
            and os.environ.get("TERM", "") != "dumb"
            and "NO_COLOR" not in os.environ
        )
    print(render_report(payload, Style(color), verbose=args.verbose))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
