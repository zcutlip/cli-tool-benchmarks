#!/usr/bin/env python3
"""Render the compat.py console report to assets/compat.png.

The report is run in a 120-column rex pane, captured as styled HTML with its
palette resolved, rasterized at 2x with headless Firefox (launched through rex,
so it runs outside any sandbox wrapping this script), then trimmed and padded
with ImageMagick.

Requires: rex, ImageMagick (`magick`), and Firefox.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent
DEFAULT_OUT = REPO / "assets" / "compat.png"
DEFAULT_FIREFOX = "/Applications/Firefox.app/Contents/MacOS/firefox"
BLOCK_COLUMNS = 120
BLOCK_ROWS = 50
BASE_FONT_PX = 13
BASE_PADDING_PX = 28


def run(args: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, **kwargs)


def rex(*args: str) -> str:
    proc = run(["rex", *args])
    if proc.returncode != 0:
        raise RuntimeError(
            f"rex {' '.join(args)} failed (rc={proc.returncode}): "
            f"{proc.stderr or proc.stdout}".strip()
        )
    return proc.stdout


def build_page(
    fragment: str,
    palette: dict[int, str],
    background: str,
    foreground: str,
    scale: float,
) -> str:
    used = sorted({int(n) for n in re.findall(r"--vt-palette-(\d+)", fragment)})
    missing = [n for n in used if n not in palette]
    if missing:
        raise RuntimeError(f"terminal palette lacks entries for: {missing}")
    css_vars = ";".join(f"--vt-palette-{n}:{palette[n]}" for n in used)
    font_px = BASE_FONT_PX * scale
    padding = BASE_PADDING_PX * scale
    return (
        '<!doctype html>\n<meta charset="utf-8">\n<style>'
        f"html,body{{margin:0;background:{background};color:{foreground}}}"
        f":root{{{css_vars}}}"
        f"body{{padding:{padding:g}px;display:inline-block;font-size:{font_px:g}px}}"
        "</style>\n" + fragment + "\n"
    )


def render_with_firefox(
    firefox: str, page_path: Path, png_path: Path, scale: float
) -> None:
    root = Path(tempfile.mkdtemp(prefix="compat-screenshot-"))
    appdata = root / "appdata"
    localappdata = root / "localappdata"
    profile = root / "profile"
    for directory in (appdata, localappdata, profile):
        directory.mkdir(parents=True)
    with (profile / "prefs.js").open("w") as fh:
        fh.write('user_pref("browser.shell.checkDefaultBrowser", false);\n')

    width = round(950 * scale)
    height = round(3000 * scale)
    args = [
        "rex",
        "run",
        "--wait",
        "--keep-open",
        "--focus=false",
        "--json",
        "-c",
        str(REPO),
        "--label",
        "Compat Render",
        "--env",
        f"MOZ_APP_DATA={appdata}",
        "--env",
        f"MOZ_LOCAL_APP_DATA={localappdata}",
        "--",
        firefox,
        "--headless",
        "--no-remote",
        "--profile",
        str(profile),
        f"--window-size={width},{height}",
        f"--screenshot={png_path}",
        page_path.as_uri(),
    ]
    block = None
    try:
        proc = run(args)
        try:
            block = json.loads(proc.stdout)["block_ids"][0]
        except (json.JSONDecodeError, KeyError, IndexError):
            block = None
        if proc.returncode != 0 or not png_path.exists():
            detail = proc.stderr.strip() or proc.stdout.strip()
            if block:
                pane = run(["rex", "capture", "-b", block, "--trim"]).stdout.strip()
                detail = "\n".join(filter(None, (detail, pane[-1500:])))
            raise RuntimeError(
                f"Firefox screenshot failed (rc={proc.returncode}):\n{detail}"
            )
    finally:
        if block:
            run(["rex", "block", "close", block])
        shutil.rmtree(root, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output PNG path")
    parser.add_argument("--firefox", default=DEFAULT_FIREFOX, help="Firefox executable")
    parser.add_argument(
        "--scale", type=float, default=2.0, help="pixel scale (default: 2)"
    )
    parser.add_argument(
        "--background", default="#0d0221", help="terminal background color"
    )
    parser.add_argument(
        "--foreground", default="#ffffff", help="terminal foreground color"
    )
    parser.add_argument(
        "--timeout", type=float, default=600.0, help="compat.py timeout in seconds"
    )
    args = parser.parse_args(argv)
    if args.scale <= 0:
        parser.error("--scale must be positive")

    for tool, hint in (("rex", "rex"), ("magick", "ImageMagick")):
        if shutil.which(tool) is None:
            raise SystemExit(f"required tool not found: {hint} ({tool})")
    if not Path(args.firefox).is_file():
        raise SystemExit(f"Firefox executable not found: {args.firefox}")
    compat = REPO / "compat.py"
    if not compat.is_file():
        raise SystemExit(f"compat.py not found at {compat}")

    block = None
    try:
        created = json.loads(
            rex(
                "run",
                "-c",
                str(REPO),
                "--label",
                "Compat",
                "--keep-open",
                "--focus=false",
                "--json",
                "--",
                "./compat.py",
                "--color",
                "always",
            )
        )
        block = created["block_ids"][0]
        # compat.py reads the terminal size when it renders at the end of its run.
        rex(
            "block",
            "call",
            "-b",
            block,
            "resize",
            json.dumps({"columns": BLOCK_COLUMNS, "rows": BLOCK_ROWS}),
        )
        size = json.loads(rex("block", "call", "-b", block, "size"))
        if size.get("columns", 0) < 108:
            raise RuntimeError(f"terminal did not reach 108 columns: {size}")

        deadline = time.monotonic() + args.timeout
        while True:
            proc_state = json.loads(rex("block", "call", "-b", block, "process"))
            last_exit = proc_state.get("last_exit")
            if last_exit:
                if last_exit.get("exit_code") != 0:
                    raise RuntimeError(f"compat.py failed: {last_exit}")
                break
            if time.monotonic() > deadline:
                raise RuntimeError(f"compat.py did not finish within {args.timeout:g}s")
            time.sleep(0.5)

        fragment = rex("capture", "-b", block, "--format=html", "--trim").rstrip("\n")
        plain = html_lib.unescape(re.sub(r"<[^>]+>", "", fragment))
        if "BLOOD CLI" not in plain or "LEGEND" not in plain:
            raise RuntimeError("captured pane does not look like the compat report")
        vt_payload = json.dumps({"format": "vt", "extra_palette": True, "trim": True})
        vt = json.loads(rex("block", "call", "-b", block, "format", vt_payload))[
            "content"
        ]
        palette = {
            int(i): f"#{r}{g}{b}"
            for i, r, g, b in re.findall(
                r"\]4;(\d+);rgb:([0-9a-fA-F]{2})/([0-9a-fA-F]{2})/([0-9a-fA-F]{2})",
                vt,
            )
        }
    finally:
        if block:
            run(["rex", "block", "close", block])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="compat-shot-") as tmp:
        tmp_dir = Path(tmp)
        page = tmp_dir / "compat.html"
        raw_png = tmp_dir / "raw.png"
        final_png = tmp_dir / "compat.png"
        page.write_text(
            build_page(fragment, palette, args.background, args.foreground, args.scale),
            encoding="utf-8",
        )
        render_with_firefox(args.firefox, page, raw_png, args.scale)
        border = round(BASE_PADDING_PX * args.scale)
        trimmed = run(
            [
                "magick",
                str(raw_png),
                "-trim",
                "+repage",
                "-bordercolor",
                args.background,
                "-border",
                str(border),
                str(final_png),
            ]
        )
        if trimmed.returncode != 0:
            raise RuntimeError(f"magick failed: {trimmed.stderr.strip()}")
        shutil.copyfile(final_png, args.out)

    dims = run(["magick", "identify", "-format", "%wx%h", str(args.out)])
    print(
        f"wrote {args.out} ({dims.stdout.strip() if dims.returncode == 0 else 'unknown size'})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
