# blood-tools benchmarks

Compares the Homebrew `blood-tools` drop-ins (`bgrep`, `bfd`, `bdu`, `bjq`, `bawk`) with equivalent grep, find, du, jq, and awk tools.

The latest run is recorded in [`results/RESULTS.md`](results/RESULTS.md), and `index.html` is a static report viewer that loads [`results/results.json`](results/results.json).

| Blood tool | Equivalents compared | Suite |
|---|---|---|
| `bgrep` | `rg` (ripgrep), `ag`, `ggrep` (GNU grep), `ugrep`, `ack`, `pcre2grep`, BSD `grep` | `grep` |
| `bfd` | `fd`, `gfind` (GNU find), BSD `find` | `find` |
| `bdu` | BSD `du`, `gdu` (GNU du), `dust` | `du` |
| `bjq` | Homebrew `jq`, system `/usr/bin/jq`, `gojq`, `jaq` | `jq` |
| `bawk` | BSD `awk`, `gawk` (GNU awk), `mawk` | `awk` |

Not compared: `ncdu` (interactive TUI, not a CLI timing equivalent), `goawk`, `yq` (YAML-first).

## Requirements

- macOS (the tool registry targets `/usr/bin` BSD tools and Homebrew-installed equivalents).
- Python 3.10+ (standard library only).
- `blood-tools` and whichever equivalents you want on `PATH`; missing tools are skipped and listed under `missing_tools` in `results.json`.

On macOS with Homebrew, the comparison set is:

```sh
brew install blood-tools ripgrep the_silver_searcher grep coreutils ugrep ack pcre2 jq fd findutils dust gojq jaq gawk mawk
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

The report is fully static: uploading `index.html`, `assets/`, and `results/` to any HTTP host works with no server-side component.

Latest run: [`results/RESULTS.md`](results/RESULTS.md) (generated 2026-12-19, Apple M5 Max, 18 cores, macOS 27.3).

## Latest results

All 20 workloads passed correctness (25 tools across 5 suites). A Blood tool was fastest in 15/20; `ugrep` beat `bgrep` on all four grep workloads (4.40–4.62 ms vs 32.37–34.28 ms, 7.21–7.70× faster), so `bgrep` ranked 2/8 in each.

- `bgrep` — after `ugrep`, still 1.27–1.64× faster than the next-fastest equivalent (`rg` or `ag`) and ahead of `ggrep`, `pcre2grep`, `ack`, and BSD `grep` across the four workloads (up to 29.31× faster than BSD `grep` on `icase_files`).
- `bfd` — fastest in 4/5 find workloads; 1.36–1.61× faster than the fastest equivalent (`fd`/`gfind`) on full-tree walks and 2.29–2.88× faster than BSD `find`; `max_depth_2` is 2.83 ms vs 2.54 ms (BSD `find`), with `gfind` at 3.16 ms and `fd` at 7.71 ms.
- `bdu` — fastest in all 3 du workloads; 2.11–2.13× faster than `dust` and 3.16–3.56× faster than BSD `du`/GNU `gdu`.
- `bjq` — fastest in all 4 jq workloads; 1.47–7.01× faster than `jaq`, 1.95–9.49× vs `gojq`, and 2.20–20.42× vs the two `jq` builds.
- `bawk` — fastest in all 4 awk workloads; 1.80–3.39× faster than `mawk`, 2.68–5.75× vs `gawk`, and 10.57–22.88× vs BSD `awk`.

## Corpus

Generated deterministically by `bench.py` (`CORPUS_VERSION` bumps rebuild it):

- `text/` — 5,200 text files (~98 MiB) in nested directories, used by `grep`; every file contains regex tokens and every 12th file contains the literal marker.
- `tree/` — 20,040 tiny files in 8×50 leaf directories, used by `find` and `du`.
- `data.json` — 100,000 records for `jq`; `events.ndjson` — 120,000 records; `rows.csv` — 600,000 rows and `words.txt` — 240,000 lines for `awk`; all included in whole-corpus `du`.

## Method and fairness

- **Correctness before speed**: each tool runs once with captured stdout; outputs are normalized per workload (`file_list`, `path_counts`, `du_table`, `json_stream`, `int`, `float`, `sorted_lines`) and compared to the majority reference. Any mismatch or non-zero exit marks the workload as an issue and makes `./bench.py` exit 1; timing still runs for tools that passed.
- **Timing**: default 1 warmup + 5 timed runs per command, tool order rotated each round, stdout to `/dev/null`, median + min + stdev recorded.
- **Aligned inputs**: the corpus has no hidden files, ignore files, symlinks, or binaries, so filtering defaults all scan the same files. `LC_ALL=C`, `NO_COLOR=1`, `TERM=dumb`, `--no-config` for `bgrep`/`rg`/`ugrep`, and `--noenv` for `ack`; `RIPGREP_CONFIG_PATH`, `BGREP_CACHE`, and `AG_OPTIONS` are cleared.
- **Defaults otherwise**: threading is not pinned, so multi-threaded tools (`bgrep`, `rg`, `bfd`, `bdu`, `fd`, `ugrep`, `dust`) use their automatic worker counts while the remaining tools stay single-threaded. Commands are shown verbatim next to every timing in `results/RESULTS.md`.
- **`du_table` normalization**: accepts both `du`-style `SIZE PATH` lines in KiB (`-k`) and `dust` tree lines (`-P -b -c -o k`, `-d 0` for totals or `-d 1 -p` for depth 1); Dust reports the same KiB values as the `du` family.
- **`bfd` / `fd` usage note**: one bare positional is a pattern, not a path, so listing all files uses `bfd -t f . tree` / `fd -t f . tree` (`find tree -type f`).
- **`pcre2grep` note**: uses its default PCRE regexes; its `-E` flag means case-restrict, not extended regex.
- **New equivalents**: add an entry in `TOOL_SPECS` and commands in `build_workloads()` in `bench.py`.

## Development

Pre-commit hooks (`.pre-commit-config.yaml`) run flake8, ruff, shellcheck, and formatting checks. Install once with `pip install pre-commit && pre-commit install`.

## License

MIT — see [`LICENSE`](LICENSE).
