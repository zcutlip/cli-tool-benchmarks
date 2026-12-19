# blood-tools benchmark results

- Generated: 2026-12-19T04:56:37+00:00
- Host: Apple M5 Max (18 cores, 64 GiB), Darwin 27.3 (arm64)
- Corpus: 25244 files, 169.6 MiB total; text/ has 5200 files (98.0 MiB), tree/ has 20040 files (623.7 KiB)
- Method: 1 warmup run(s) + 5 timed run(s) per command, stdout to /dev/null, median reported; correctness validated before timing. In result tables, >1× faster means the tool beat the Blood tool; <1× slower means it lost. In Summary, Blood / fastest equivalent <1× means the Blood tool was faster than every equivalent.

## Tools

| Suite | Tool | Path | Version |
|---|---|---|---|
| grep | bgrep | `/opt/homebrew/bin/bgrep` | bgrep 0.1.9 |
| grep | rg (ripgrep) | `/opt/homebrew/bin/rg` | ripgrep 16.0.0 |
| grep | ag | `/opt/homebrew/bin/ag` | ag version 2.2.0 |
| grep | ggrep (GNU grep) | `/opt/homebrew/bin/ggrep` | ggrep (GNU grep) 3.12 |
| grep | ugrep | `/opt/homebrew/bin/ugrep` | ugrep 7.8.5 aarch64-apple-darwin27.0.0 +neon/AArch64; -P:pcre2jit; -z:zlib,bzip2,lzma,lz4,zstd,brotli,7z,tar/pax/cpio/zip |
| grep | ack | `/opt/homebrew/bin/ack` | ack v3.10.0 (standalone version) |
| grep | pcre2grep | `/opt/homebrew/bin/pcre2grep` | pcre2grep version 10.49 2026-09-28 |
| grep | grep (BSD) | `/usr/bin/grep` | grep (BSD grep, GNU compatible) 2.6.0-FreeBSD |
| find | bfd | `/opt/homebrew/bin/bfd` | bfd 0.1.5 |
| find | fd | `/opt/homebrew/bin/fd` | fd 10.5.2 |
| find | gfind (GNU find) | `/opt/homebrew/bin/gfind` | find (GNU findutils) 4.11.0 |
| find | find (BSD) | `/usr/bin/find` | — |
| du | bdu | `/opt/homebrew/bin/bdu` | bdu 0.1.3 |
| du | du (BSD) | `/usr/bin/du` | — |
| du | gdu (GNU du) | `/opt/homebrew/bin/gdu` | du (GNU coreutils) 9.12 |
| du | dust | `/opt/homebrew/bin/dust` | Dust 1.2.8 |
| jq | bjq | `/opt/homebrew/bin/bjq` | bjq 0.1.2 |
| jq | jq (Homebrew) | `/opt/homebrew/bin/jq` | jq-1.8.2 |
| jq | jq (system) | `/usr/bin/jq` | jq-1.7.1-apple |
| jq | gojq | `/opt/homebrew/bin/gojq` | gojq 0.12.21 (rev: d12562d/go1.27.5) |
| jq | jaq | `/opt/homebrew/bin/jaq` | jaq 3.2.0 |
| awk | bawk | `/opt/homebrew/bin/bawk` | bawk 0.1.3 |
| awk | awk (BSD) | `/usr/bin/awk` | awk version 20200816 |
| awk | gawk (GNU awk) | `/opt/homebrew/bin/gawk` | GNU Awk 5.4.2, API 4.1, PMA Avon 8-g1, (GNU MPFR 4.2.2, GNU MP 6.3.0) |
| awk | mawk | `/opt/homebrew/bin/mawk` | mawk 1.3.4 20260302 |

## Summary

| Suite | Workload | Blood tool | Blood median | Fastest equivalent | Blood / fastest | Blood rank | Correctness |
|---|---|---|---:|---|---:|---|---|
| grep | literal_files | bgrep | 32.87 ms | ugrep (4.47 ms) | 7.35× | 2/8 | ok |
| grep | regex_files | bgrep | 32.37 ms | ugrep (4.40 ms) | 7.36× | 2/8 | ok |
| grep | icase_files | bgrep | 33.29 ms | ugrep (4.62 ms) | 7.21× | 2/8 | ok |
| grep | count_regex | bgrep | 34.28 ms | ugrep (4.45 ms) | 7.70× | 2/8 | ok |
| find | all_files | bfd | 10.47 ms | gfind (GNU find) (15.05 ms) | 0.70× | 1/4 | ok |
| find | extension_py | bfd | 10.24 ms | fd (15.38 ms) | 0.67× | 1/4 | ok |
| find | name_glob | bfd | 10.34 ms | gfind (GNU find) (15.50 ms) | 0.67× | 1/4 | ok |
| find | directories | bfd | 10.25 ms | gfind (GNU find) (13.92 ms) | 0.74× | 1/4 | ok |
| find | max_depth_2 | bfd | 2.83 ms | find (BSD) (2.54 ms) | 1.11× | 2/4 | ok |
| du | summary_tree | bdu | 9.59 ms | dust (20.18 ms) | 0.48× | 1/4 | ok |
| du | summary_all | bdu | 11.42 ms | dust (24.15 ms) | 0.47× | 1/4 | ok |
| du | depth1_tree | bdu | 9.56 ms | dust (20.33 ms) | 0.47× | 1/4 | ok |
| jq | identity_compact | bjq | 24.31 ms | jaq (170.43 ms) | 0.14× | 1/5 | ok |
| jq | filter_project | bjq | 35.99 ms | jaq (188.84 ms) | 0.19× | 1/5 | ok |
| jq | group_by_category | bjq | 136.46 ms | jaq (201.06 ms) | 0.68× | 1/5 | ok |
| jq | ndjson_filter | bjq | 44.19 ms | jaq (137.35 ms) | 0.32× | 1/5 | ok |
| awk | sum_amount | bawk | 15.96 ms | mawk (54.04 ms) | 0.30× | 1/4 | ok |
| awk | filter_count | bawk | 17.39 ms | mawk (54.17 ms) | 0.32× | 1/4 | ok |
| awk | regex_count | bawk | 27.63 ms | mawk (49.81 ms) | 0.55× | 1/4 | ok |
| awk | word_freq | bawk | 41.74 ms | mawk (137.98 ms) | 0.30× | 1/4 | ok |

## Details

### grep / literal_files

List files containing a fixed literal string (-l -F)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l -F --no-config xylophone_needle text` | 32.87 ms | 32.41 ms | 0.25 ms | baseline | ok |
| rg (ripgrep) | `rg -l -F --no-config xylophone_needle text` | 41.97 ms | 41.23 ms | 1.20 ms | 1.28× slower | ok |
| ag | `ag -l -F xylophone_needle text` | 49.26 ms | 48.69 ms | 0.59 ms | 1.50× slower | ok |
| ggrep (GNU grep) | `ggrep -rlF xylophone_needle text` | 83.80 ms | 83.44 ms | 0.77 ms | 2.55× slower | ok |
| ugrep | `ugrep -rlF --no-config xylophone_needle text` | 4.47 ms | 4.37 ms | 0.19 ms | 7.35× faster | ok |
| ack | `ack --noenv -l -Q xylophone_needle text` | 239.94 ms | 237.77 ms | 1.82 ms | 7.30× slower | ok |
| pcre2grep | `pcre2grep -rlF xylophone_needle text` | 173.85 ms | 173.26 ms | 1.48 ms | 5.29× slower | ok |
| grep (BSD) | `grep -rlF xylophone_needle text` | 224.29 ms | 220.61 ms | 2.37 ms | 6.83× slower | ok |

### grep / regex_files

List files matching a regex with alternation and quantifiers (-l -E)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l --no-config '(quux\|zorp)[0-9]+' text` | 32.37 ms | 32.24 ms | 0.13 ms | baseline | ok |
| rg (ripgrep) | `rg -l --no-config '(quux\|zorp)[0-9]+' text` | 72.82 ms | 71.86 ms | 0.80 ms | 2.25× slower | ok |
| ag | `ag -l '(quux\|zorp)[0-9]+' text` | 53.22 ms | 52.90 ms | 0.28 ms | 1.64× slower | ok |
| ggrep (GNU grep) | `ggrep -rlE '(quux\|zorp)[0-9]+' text` | 58.70 ms | 58.45 ms | 0.49 ms | 1.81× slower | ok |
| ugrep | `ugrep -rlE --no-config '(quux\|zorp)[0-9]+' text` | 4.40 ms | 4.29 ms | 0.06 ms | 7.36× faster | ok |
| ack | `ack --noenv -l '(quux\|zorp)[0-9]+' text` | 205.66 ms | 204.10 ms | 1.21 ms | 6.35× slower | ok |
| pcre2grep | `pcre2grep -rl '(quux\|zorp)[0-9]+' text` | 126.82 ms | 125.36 ms | 1.23 ms | 3.92× slower | ok |
| grep (BSD) | `grep -rlE '(quux\|zorp)[0-9]+' text` | 67.20 ms | 65.08 ms | 1.32 ms | 2.08× slower | ok |

### grep / icase_files

List files matching a fixed string case-insensitively (-l -i -F)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l -i -F --no-config XYLOPHONE_NEEDLE text` | 33.29 ms | 33.15 ms | 0.29 ms | baseline | ok |
| rg (ripgrep) | `rg -l -i -F --no-config XYLOPHONE_NEEDLE text` | 42.35 ms | 40.99 ms | 1.05 ms | 1.27× slower | ok |
| ag | `ag -l -i -F XYLOPHONE_NEEDLE text` | 49.97 ms | 48.73 ms | 0.70 ms | 1.50× slower | ok |
| ggrep (GNU grep) | `ggrep -r -l -i -F XYLOPHONE_NEEDLE text` | 87.42 ms | 85.29 ms | 1.16 ms | 2.63× slower | ok |
| ugrep | `ugrep -r -l -i -F --no-config XYLOPHONE_NEEDLE text` | 4.62 ms | 4.43 ms | 0.25 ms | 7.21× faster | ok |
| ack | `ack --noenv -l -i -Q XYLOPHONE_NEEDLE text` | 190.35 ms | 189.87 ms | 6.46 ms | 5.72× slower | ok |
| pcre2grep | `pcre2grep -r -l -i -F XYLOPHONE_NEEDLE text` | 174.29 ms | 170.57 ms | 5.33 ms | 5.24× slower | ok |
| grep (BSD) | `grep -r -l -i -F XYLOPHONE_NEEDLE text` | 975.65 ms | 963.18 ms | 7.38 ms | 29.33× slower | ok |

### grep / count_regex

Count matching lines per file for a regex (-c -E)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -c --no-config '(quux\|zorp)[0-9]+' text` | 34.28 ms | 33.74 ms | 0.49 ms | baseline | ok |
| rg (ripgrep) | `rg -c --no-config '(quux\|zorp)[0-9]+' text` | 73.64 ms | 71.66 ms | 1.15 ms | 2.15× slower | ok |
| ag | `ag -c '(quux\|zorp)[0-9]+' text` | 53.54 ms | 53.35 ms | 0.21 ms | 1.56× slower | ok |
| ggrep (GNU grep) | `ggrep -rcE '(quux\|zorp)[0-9]+' text` | 59.33 ms | 59.08 ms | 0.73 ms | 1.73× slower | ok |
| ugrep | `ugrep -rcE --no-config '(quux\|zorp)[0-9]+' text` | 4.45 ms | 4.03 ms | 0.26 ms | 7.70× faster | ok |
| ack | `ack --noenv -c '(quux\|zorp)[0-9]+' text` | 459.46 ms | 458.46 ms | 7.79 ms | 13.40× slower | ok |
| pcre2grep | `pcre2grep -rc '(quux\|zorp)[0-9]+' text` | 177.67 ms | 177.52 ms | 0.78 ms | 5.18× slower | ok |
| grep (BSD) | `grep -rcE '(quux\|zorp)[0-9]+' text` | 940.42 ms | 934.87 ms | 3.55 ms | 27.40× slower | ok |

### find / all_files

List every regular file under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd -t f . tree` | 10.47 ms | 10.15 ms | 0.33 ms | baseline | ok |
| fd | `fd -t f . tree` | 15.48 ms | 14.95 ms | 0.61 ms | 1.48× slower | ok |
| gfind (GNU find) | `gfind tree -type f` | 15.05 ms | 14.51 ms | 0.35 ms | 1.44× slower | ok |
| find (BSD) | `find tree -type f` | 28.10 ms | 25.46 ms | 1.77 ms | 2.68× slower | ok |

### find / extension_py

List files with extension .py under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd -e py . tree` | 10.24 ms | 10.03 ms | 0.29 ms | baseline | ok |
| fd | `fd -e py -t f . tree` | 15.38 ms | 15.04 ms | 1.12 ms | 1.50× slower | ok |
| gfind (GNU find) | `gfind tree -type f -name '*.py'` | 15.49 ms | 14.86 ms | 0.38 ms | 1.51× slower | ok |
| find (BSD) | `find tree -type f -name '*.py'` | 29.45 ms | 26.71 ms | 1.65 ms | 2.88× slower | ok |

### find / name_glob

List files whose basename matches the glob file_2?.* under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd -g 'file_2?.*' -t f tree` | 10.34 ms | 10.15 ms | 0.39 ms | baseline | ok |
| fd | `fd -g 'file_2?.*' -t f tree` | 15.64 ms | 14.57 ms | 0.84 ms | 1.51× slower | ok |
| gfind (GNU find) | `gfind tree -type f -name 'file_2?.*'` | 15.50 ms | 14.63 ms | 0.44 ms | 1.50× slower | ok |
| find (BSD) | `find tree -type f -name 'file_2?.*'` | 29.27 ms | 25.84 ms | 1.93 ms | 2.83× slower | ok |

### find / directories

List subdirectories of tree/ (excluding tree/ itself)

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd -t d . tree` | 10.25 ms | 10.01 ms | 0.13 ms | baseline | ok |
| fd | `fd -t d . tree` | 16.48 ms | 15.50 ms | 0.49 ms | 1.61× slower | ok |
| gfind (GNU find) | `gfind tree -mindepth 1 -type d` | 13.92 ms | 13.36 ms | 0.56 ms | 1.36× slower | ok |
| find (BSD) | `find tree -mindepth 1 -type d` | 23.44 ms | 22.28 ms | 1.04 ms | 2.29× slower | ok |

### find / max_depth_2

List files no deeper than two levels below tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd -t f -d 2 . tree` | 2.83 ms | 2.64 ms | 0.15 ms | baseline | ok |
| fd | `fd -t f -d 2 . tree` | 7.71 ms | 7.36 ms | 0.63 ms | 2.73× slower | ok |
| gfind (GNU find) | `gfind tree -maxdepth 2 -type f` | 3.16 ms | 2.99 ms | 0.10 ms | 1.12× slower | ok |
| find (BSD) | `find tree -maxdepth 2 -type f` | 2.54 ms | 2.38 ms | 0.20 ms | 1.11× faster | ok |

### du / summary_tree

Total 1K-block disk usage of tree/

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -s -k tree` | 9.59 ms | 9.49 ms | 0.20 ms | baseline | ok |
| du (BSD) | `du -sk tree` | 32.68 ms | 32.40 ms | 0.38 ms | 3.41× slower | ok |
| gdu (GNU du) | `gdu -sk tree` | 30.30 ms | 29.59 ms | 1.54 ms | 3.16× slower | ok |
| dust | `dust -P -b -c -o k -d 0 tree` | 20.18 ms | 19.79 ms | 0.70 ms | 2.11× slower | ok |

### du / summary_all

Total 1K-block disk usage of the whole corpus

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -s -k .` | 11.42 ms | 11.05 ms | 3.25 ms | baseline | ok |
| du (BSD) | `du -sk .` | 40.67 ms | 40.03 ms | 0.44 ms | 3.56× slower | ok |
| gdu (GNU du) | `gdu -sk .` | 38.26 ms | 37.77 ms | 2.82 ms | 3.35× slower | ok |
| dust | `dust -P -b -c -o k -d 0 .` | 24.15 ms | 23.94 ms | 0.38 ms | 2.12× slower | ok |

### du / depth1_tree

Per-directory 1K-block disk usage one level below tree/

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -d 1 -k tree` | 9.56 ms | 9.04 ms | 0.28 ms | baseline | ok |
| du (BSD) | `du -d 1 -k tree` | 32.66 ms | 32.03 ms | 2.37 ms | 3.42× slower | ok |
| gdu (GNU du) | `gdu -d 1 -k tree` | 31.39 ms | 30.66 ms | 1.38 ms | 3.28× slower | ok |
| dust | `dust -P -b -c -o k -d 1 -p tree` | 20.33 ms | 20.02 ms | 0.28 ms | 2.13× slower | ok |

### jq / identity_compact

Parse data.json and re-serialize compactly (-c .)

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c . data.json` | 24.31 ms | 24.04 ms | 0.44 ms | baseline | ok |
| jq (Homebrew) | `jq -c . data.json` | 486.16 ms | 484.56 ms | 1.82 ms | 20.00× slower | ok |
| jq (system) | `jq-system -c . data.json` | 496.38 ms | 493.07 ms | 14.81 ms | 20.41× slower | ok |
| gojq | `gojq -c . data.json` | 230.76 ms | 228.90 ms | 1.41 ms | 9.50× slower | ok |
| jaq | `jaq -c . data.json` | 170.43 ms | 169.17 ms | 1.11 ms | 7.01× slower | ok |

### jq / filter_project

Filter active records with score >= 500 and project three fields

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 35.99 ms | 35.64 ms | 0.37 ms | baseline | ok |
| jq (Homebrew) | `jq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 218.56 ms | 216.89 ms | 1.81 ms | 6.07× slower | ok |
| jq (system) | `jq-system -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 213.06 ms | 207.71 ms | 3.78 ms | 5.92× slower | ok |
| gojq | `gojq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 235.74 ms | 234.06 ms | 0.94 ms | 6.55× slower | ok |
| jaq | `jaq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 188.84 ms | 187.49 ms | 0.82 ms | 5.25× slower | ok |

### jq / group_by_category

Group records by category and compute count and score total

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 136.46 ms | 134.40 ms | 1.98 ms | baseline | ok |
| jq (Homebrew) | `jq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 336.44 ms | 334.16 ms | 4.28 ms | 2.47× slower | ok |
| jq (system) | `jq-system -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 300.03 ms | 298.78 ms | 4.07 ms | 2.20× slower | ok |
| gojq | `gojq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 266.21 ms | 259.26 ms | 3.32 ms | 1.95× slower | ok |
| jaq | `jaq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 201.06 ms | 195.93 ms | 4.83 ms | 1.47× slower | ok |

### jq / ndjson_filter

Stream events.ndjson, keep active score >= 500 records, emit [id, category, score]

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 44.19 ms | 43.69 ms | 0.59 ms | baseline | ok |
| jq (Homebrew) | `jq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 148.56 ms | 148.36 ms | 0.58 ms | 3.36× slower | ok |
| jq (system) | `jq-system -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 144.72 ms | 141.86 ms | 2.60 ms | 3.27× slower | ok |
| gojq | `gojq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 206.02 ms | 205.25 ms | 1.55 ms | 4.66× slower | ok |
| jaq | `jaq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 137.35 ms | 137.12 ms | 0.55 ms | 3.11× slower | ok |

### awk / sum_amount

Sum the amount column of rows.csv and print with %.2f

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 15.96 ms | 15.94 ms | 0.27 ms | baseline | ok |
| awk (BSD) | `awk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 365.19 ms | 330.51 ms | 23.73 ms | 22.88× slower | ok |
| gawk (GNU awk) | `gawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 69.43 ms | 67.40 ms | 1.38 ms | 4.35× slower | ok |
| mawk | `mawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 54.04 ms | 52.60 ms | 1.13 ms | 3.39× slower | ok |

### awk / filter_count

Count active rows in cat_7 using field equality

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 17.39 ms | 17.08 ms | 0.79 ms | baseline | ok |
| awk (BSD) | `awk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 345.07 ms | 333.92 ms | 20.96 ms | 19.84× slower | ok |
| gawk (GNU awk) | `gawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 86.42 ms | 85.39 ms | 1.07 ms | 4.97× slower | ok |
| mawk | `mawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 54.17 ms | 52.38 ms | 0.97 ms | 3.12× slower | ok |

### awk / regex_count

Count rows whose item name matches a regex

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 27.63 ms | 26.94 ms | 1.11 ms | baseline | ok |
| awk (BSD) | `awk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 351.70 ms | 333.18 ms | 23.17 ms | 12.72× slower | ok |
| gawk (GNU awk) | `gawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 74.12 ms | 73.08 ms | 0.83 ms | 2.68× slower | ok |
| mawk | `mawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 49.81 ms | 49.15 ms | 0.44 ms | 1.80× slower | ok |

### awk / word_freq

Count word frequencies in words.txt and print word count pairs

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs blood | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 41.74 ms | 41.13 ms | 0.41 ms | baseline | ok |
| awk (BSD) | `awk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 441.30 ms | 431.92 ms | 20.52 ms | 10.57× slower | ok |
| gawk (GNU awk) | `gawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 240.14 ms | 235.44 ms | 6.14 ms | 5.75× slower | ok |
| mawk | `mawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 137.98 ms | 137.37 ms | 1.14 ms | 3.31× slower | ok |
