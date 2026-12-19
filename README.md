# blood-tools benchmarks

Compares the Homebrew `blood-tools` drop-ins (`bgrep`, `bfd`, `bdu`, `bjq`, `bawk`) with the equivalents installed on this machine.

| Blood tool | Equivalents compared | Suite |
|---|---|---|
| `bgrep` | `rg` (ripgrep), `ag`, `ggrep` (GNU grep), `ugrep`, `ack`, `pcre2grep`, BSD `grep` | `grep` |
| `bfd` | `fd`, `gfind` (GNU find), BSD `find` | `find` |
| `bdu` | BSD `du`, `gdu` (GNU du), `dust` | `du` |
| `bjq` | Homebrew `jq`, system `/usr/bin/jq`, `gojq`, `jaq` | `jq` |
| `bawk` | BSD `awk`, `gawk` (GNU awk), `mawk` | `awk` |

Not compared: `ncdu` (interactive TUI, not a CLI timing equivalent), `goawk`, `yq` (YAML-first).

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

Latest run: [`results/RESULTS.md`](results/RESULTS.md) (generated 2026-12-19, Apple M5 Max, 18 cores, macOS 27.3).

## Latest results

All 20 workloads passed correctness (25 tools across 5 suites). A Blood tool was fastest in 15/20; `ugrep` beat `bgrep` on all four grep workloads (4.75–5.27 ms vs 32.38–35.43 ms, 6.35–7.46× faster), so `bgrep` ranked 2/8 in each.

- `bgrep` — after `ugrep`, still 1.24–1.34× faster than the next-fastest equivalent (`rg`) and ahead of `ag`, `ggrep`, `ack`, `pcre2grep`, and BSD `grep`.
- `bfd` — fastest in all 5 find workloads; 1.38–1.53× faster than `fd`/`gfind` on full-tree walks, 2.56–3.19× faster than BSD `find`; `max_depth_2` is 3.00 ms vs 3.28 ms (BSD `find`) and 9.29 ms (`fd`).
- `bdu` — fastest in all 3 du workloads; 2.40–2.49× faster than `dust` and 5.41–5.95× faster than BSD `du`/GNU `gdu`.
- `bjq` — fastest in all 4 jq workloads; 1.48–6.89× faster than `jaq`, 2.02–9.30× vs `gojq`, 2.34–19.76× vs `jq`.
- `bawk` — fastest in all 4 awk workloads; 1.77–3.25× faster than `mawk`, 2.55–5.80× vs `gawk`, 10.00–19.31× vs BSD `awk`.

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
