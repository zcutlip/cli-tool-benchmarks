# Blood CLI tool benchmarks

[Blood](https://blood-lang.org) is a new systems programming language from Anomaly (the people behind OpenCode). To show what it can do, they built five drop-in Unix utilities in it — `bgrep` (grep), `bfd` (find), `bdu` (du), `bjq` (jq), and `bawk` (awk). This project benchmarks those tools against the established equivalents they replace; it is not a pitch for Blood.

Live report: https://shadowfile.inode.link/cli-tool-benchmarks/

The latest run is recorded in [`results/RESULTS.md`](results/RESULTS.md), and `index.html` is a static report viewer that loads [`results/results.json`](results/results.json).

| Tool written in Blood | Equivalents compared | Suite |
|---|---|---|
| `bgrep` | `rg` (ripgrep), `ag`, `ggrep` (GNU grep), `ugrep`, `ack`, `pcre2grep`, BSD `grep` | `grep` |
| `bfd` | `fd`, `gfind` (GNU find), BSD `find` | `find` |
| `bdu` | BSD `du`, `gdu` (GNU du), `dust` | `du` |
| `bjq` | Homebrew `jq`, system `/usr/bin/jq`, `gojq`, `jaq` | `jq` |
| `bawk` | BSD `awk`, `gawk` (GNU awk), `mawk` | `awk` |

Not compared: `ncdu` (interactive TUI, not a CLI timing equivalent), `goawk`, `yq` (YAML-first).

## Requirements

- macOS (the tool registry targets `/usr/bin` BSD tools and equivalents installed on `PATH`, including via Homebrew).
- Python 3.10+ (standard library only).
- `blood-tools` and whichever equivalents you want on `PATH`; missing tools are skipped and listed under `missing_tools` in `results.json`. Homebrew is one way to obtain them, not a requirement.

On macOS, one way to install the comparison set is Homebrew:

```sh
brew install anomalyco/tap/blood-tools ripgrep the_silver_searcher grep coreutils ugrep ack pcre2 jq fd findutils dust gojq jaq gawk mawk
```

## Run

```sh
./bench.py                 # all suites, 1 warmup + 5 timed runs per command
./bench.py --suite grep,jq # subset: grep,find,du,jq,awk or all
./bench.py --list          # list workloads without running
./bench.py --runs 10 --warmup 2
./bench.py --regen-corpus  # rebuild the deterministic corpus
```

On first run `./bench.py` builds `.bench-corpus/` (~170 MiB, deterministic seeds) and reuses it afterward. Results are written to `results/results.json` and `results/RESULTS.md` (override with `--out-dir`).

## View the report

```sh
./serve.py                  # serves the report on http://127.0.0.1:8000/ and opens it
./serve.py --no-open --port 9000
```

`index.html` + `assets/app.js` + `assets/style.css` fetch `results/results.json` live, so re-running `./bench.py` and reloading shows the new numbers. The page can filter by suite, compare per-workload bars, expand the exact command/timing stats, and lists tool paths/versions. Opening `index.html` directly from `file://` will not work because browsers block `fetch()` there; use `./serve.py`.

The report is fully static: uploading `index.html`, `assets/`, and `results/` to any HTTP host works with no server-side component. `make` incrementally stages those files under `site/` (override with `make SITE_DIR=...`); `make clean` removes it.

Latest run: [`results/RESULTS.md`](results/RESULTS.md).

## Latest results

<!-- BEGIN GENERATED:results -->
All 20 workloads passed correctness (25 tools across 5 suites). A Blood-written tool was fastest in 15/20, and the Blood tools beat 18 of 20 established equivalents across Rust, Go, C/C++, Perl, and BSD implementations. Exceptions: `ugrep` beat `bgrep` on all four grep workloads (4.72–5.32 ms vs 31.27–32.83 ms, 6.15–6.94× faster); BSD `find` beat `bfd` on 1 of 5 find workloads (2.87 ms vs 2.98 ms, 1.04× faster).

- `bgrep` — after `ugrep`, still 1.18–1.71× faster than the next-fastest equivalent (`rg` or `ag`) and ahead of the remaining equivalents across the four workloads (up to 30.90× faster than BSD `grep` on `icase_files`).
- `bfd` — fastest in 4/5 find workloads; 1.30–1.39× faster than the fastest equivalent on the four full-tree walks and 2.70–3.20× faster than BSD `find` there; `max_depth_2` is 2.98 ms vs 2.87 ms (BSD `find`), with `gfind` at 3.21 ms and `fd` at 6.90 ms.
- `bdu` — fastest in all 3 du workloads; 2.06–2.11× faster than `dust` and 3.72–3.97× faster than BSD `du`/GNU `gdu`.
- `bjq` — fastest in all 4 jq workloads; 1.50–6.90× faster than `jaq`, 2.05–9.48× vs `gojq`, and 2.33–19.87× vs the two `jq` builds.
- `bawk` — fastest in all 4 awk workloads; 1.81–3.20× faster than `mawk`, 2.66–5.55× vs `gawk`, and 10.11–18.82× vs BSD `awk`.
<!-- END GENERATED:results -->

## Corpus

Generated deterministically by `bench.py` (`CORPUS_VERSION` bumps rebuild it):

- `text/` — 5,200 text files (~98 MiB) in nested directories, used by `grep`; every file contains regex tokens and every 12th file contains the literal marker.
- `tree/` — 20,040 tiny files in 8×50 leaf directories, used by `find` and `du`.
- `data.json` — 100,000 records for `jq`; `events.ndjson` — 120,000 records; `rows.csv` — 600,000 rows and `words.txt` — 240,000 lines for `awk`; all included in whole-corpus `du`.

## Method and fairness

- **Correctness before speed**: each tool runs once with captured stdout; outputs are normalized per workload (`file_list`, `path_counts`, `du_table`, `json_stream`, `int`, `float`, `sorted_lines`) and compared to the majority reference. Any mismatch or non-zero exit marks the workload as an issue and makes `./bench.py` exit 1; timing still runs for tools that passed.
- **Timing**: default 1 warmup + 5 timed runs per command, tool order rotated each round, stdout to `/dev/null`, median + min + stdev recorded.
- **Aligned inputs**: the corpus has no hidden files, ignore files, symlinks, or binaries, so filtering defaults all scan the same files. `LC_ALL=C`, `NO_COLOR=1`, `TERM=dumb`, `--no-config` for `bgrep`/`rg`/`ugrep`, `--no-ignore` for `bgrep`/`rg`/`fd`/`bfd` so the repo's `.gitignore` does not apply to `.bench-corpus/`, and `--noenv` for `ack`; `RIPGREP_CONFIG_PATH`, `BGREP_CACHE`, and `AG_OPTIONS` are cleared.
- **Defaults otherwise**: threading is not pinned, so multi-threaded tools (`bgrep`, `rg`, `bfd`, `bdu`, `fd`, `ugrep`, `dust`) use their automatic worker counts while the remaining tools stay single-threaded. Commands are shown verbatim next to every timing in `results/RESULTS.md`.
- **`du_table` normalization**: accepts both `du`-style `SIZE PATH` lines in KiB (`-k`) and `dust` tree lines (`-P -b -c -o k`, `-d 0` for totals or `-d 1 -p` for depth 1); Dust reports the same KiB values as the `du` family.
- **`bfd` / `fd` usage note**: one bare positional is a pattern, not a path, so listing all files uses `bfd -t f . tree` / `fd -t f . tree` (`find tree -type f`).
- **`pcre2grep` note**: uses its default PCRE regexes; its `-E` flag means case-restrict, not extended regex.
- **New equivalents**: add an entry in `TOOL_SPECS` and commands in `build_workloads()` in `bench.py`.

## Development

Regenerate the compatibility audit screenshot [`assets/compat.png`](assets/compat.png) with `./compat_screenshot.py` (requires `rex`, Firefox, and ImageMagick).

Pre-commit hooks (`.pre-commit-config.yaml`) run flake8, ruff, shellcheck, and formatting checks. Install once with `pip install pre-commit && pre-commit install`.

## License

MIT — see [`LICENSE`](LICENSE).
