# Blood CLI tool benchmark results

- Generated: 2026-12-19T19:05:14+00:00
- Host: Apple M5 Max (18 cores, 64 GiB), Darwin 27.3 (arm64)
- Corpus: 25244 files, 169.6 MiB total; text/ has 5200 files (98.0 MiB), tree/ has 20040 files (623.7 KiB)
- Method: 1 warmup run(s) + 5 timed run(s) per command, stdout to /dev/null, median reported; correctness validated before timing. In result tables, >1× faster means the tool beat the Blood-written tool; <1× slower means it lost. In Summary, Blood-written / fastest equivalent <1× means the Blood-written tool was faster than every equivalent.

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

| Suite | Workload | Blood-written tool | Blood-written median | Fastest equivalent | Blood-written / fastest | Blood-written rank | Correctness |
|---|---|---|---:|---|---:|---|---|
| grep | literal_files | bgrep | 32.13 ms | ugrep (5.04 ms) | 6.37× | 2/8 | ok |
| grep | regex_files | bgrep | 31.27 ms | ugrep (4.72 ms) | 6.63× | 2/8 | ok |
| grep | icase_files | bgrep | 32.73 ms | ugrep (5.32 ms) | 6.15× | 2/8 | ok |
| grep | count_regex | bgrep | 32.83 ms | ugrep (4.73 ms) | 6.94× | 2/8 | ok |
| find | all_files | bfd | 11.05 ms | fd (15.40 ms) | 0.72× | 1/4 | ok |
| find | extension_py | bfd | 10.91 ms | fd (14.65 ms) | 0.75× | 1/4 | ok |
| find | name_glob | bfd | 10.81 ms | fd (14.04 ms) | 0.77× | 1/4 | ok |
| find | directories | bfd | 10.70 ms | fd (14.52 ms) | 0.74× | 1/4 | ok |
| find | max_depth_2 | bfd | 2.98 ms | find (BSD) (2.87 ms) | 1.04× | 2/4 | ok |
| du | summary_tree | bdu | 9.97 ms | dust (20.81 ms) | 0.48× | 1/4 | ok |
| du | summary_all | bdu | 11.86 ms | dust (24.45 ms) | 0.49× | 1/4 | ok |
| du | depth1_tree | bdu | 9.79 ms | dust (20.61 ms) | 0.47× | 1/4 | ok |
| jq | identity_compact | bjq | 25.61 ms | jaq (176.80 ms) | 0.14× | 1/5 | ok |
| jq | filter_project | bjq | 37.79 ms | jaq (194.31 ms) | 0.19× | 1/5 | ok |
| jq | group_by_category | bjq | 137.65 ms | jaq (205.82 ms) | 0.67× | 1/5 | ok |
| jq | ndjson_filter | bjq | 46.01 ms | jaq (139.84 ms) | 0.33× | 1/5 | ok |
| awk | sum_amount | bawk | 17.19 ms | mawk (54.69 ms) | 0.31× | 1/4 | ok |
| awk | filter_count | bawk | 19.27 ms | mawk (56.23 ms) | 0.34× | 1/4 | ok |
| awk | regex_count | bawk | 29.12 ms | mawk (52.80 ms) | 0.55× | 1/4 | ok |
| awk | word_freq | bawk | 43.75 ms | mawk (139.92 ms) | 0.31× | 1/4 | ok |

## Details

### grep / literal_files

List files containing a fixed literal string (-l -F)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l -F --no-config --no-ignore xylophone_needle text` | 32.13 ms | 31.43 ms | 0.63 ms | baseline | ok |
| rg (ripgrep) | `rg -l -F --no-config --no-ignore xylophone_needle text` | 39.22 ms | 37.19 ms | 1.01 ms | 1.22× slower | ok |
| ag | `ag -l -F xylophone_needle text` | 50.03 ms | 49.86 ms | 0.27 ms | 1.56× slower | ok |
| ggrep (GNU grep) | `ggrep -rlF xylophone_needle text` | 90.77 ms | 89.20 ms | 2.68 ms | 2.82× slower | ok |
| ugrep | `ugrep -rlF --no-config xylophone_needle text` | 5.04 ms | 4.74 ms | 0.16 ms | 6.37× faster | ok |
| ack | `ack --noenv -l -Q xylophone_needle text` | 243.91 ms | 242.17 ms | 5.68 ms | 7.59× slower | ok |
| pcre2grep | `pcre2grep -rlF xylophone_needle text` | 177.29 ms | 175.69 ms | 1.19 ms | 5.52× slower | ok |
| grep (BSD) | `grep -rlF xylophone_needle text` | 226.18 ms | 225.41 ms | 2.59 ms | 7.04× slower | ok |

### grep / regex_files

List files matching a regex with alternation and quantifiers (-l -E)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 31.27 ms | 31.12 ms | 0.17 ms | baseline | ok |
| rg (ripgrep) | `rg -l --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 68.82 ms | 68.06 ms | 1.35 ms | 2.20× slower | ok |
| ag | `ag -l '(quux\|zorp)[0-9]+' text` | 53.48 ms | 52.69 ms | 0.60 ms | 1.71× slower | ok |
| ggrep (GNU grep) | `ggrep -rlE '(quux\|zorp)[0-9]+' text` | 64.91 ms | 62.71 ms | 2.25 ms | 2.08× slower | ok |
| ugrep | `ugrep -rlE --no-config '(quux\|zorp)[0-9]+' text` | 4.72 ms | 4.27 ms | 0.29 ms | 6.63× faster | ok |
| ack | `ack --noenv -l '(quux\|zorp)[0-9]+' text` | 214.77 ms | 214.03 ms | 1.63 ms | 6.87× slower | ok |
| pcre2grep | `pcre2grep -rl '(quux\|zorp)[0-9]+' text` | 131.59 ms | 131.20 ms | 0.87 ms | 4.21× slower | ok |
| grep (BSD) | `grep -rlE '(quux\|zorp)[0-9]+' text` | 71.97 ms | 70.80 ms | 1.78 ms | 2.30× slower | ok |

### grep / icase_files

List files matching a fixed string case-insensitively (-l -i -F)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l -i -F --no-config --no-ignore XYLOPHONE_NEEDLE text` | 32.73 ms | 32.27 ms | 0.30 ms | baseline | ok |
| rg (ripgrep) | `rg -l -i -F --no-config --no-ignore XYLOPHONE_NEEDLE text` | 38.78 ms | 38.26 ms | 0.40 ms | 1.18× slower | ok |
| ag | `ag -l -i -F XYLOPHONE_NEEDLE text` | 50.04 ms | 49.90 ms | 0.11 ms | 1.53× slower | ok |
| ggrep (GNU grep) | `ggrep -r -l -i -F XYLOPHONE_NEEDLE text` | 93.21 ms | 90.26 ms | 1.80 ms | 2.85× slower | ok |
| ugrep | `ugrep -r -l -i -F --no-config XYLOPHONE_NEEDLE text` | 5.32 ms | 4.83 ms | 0.43 ms | 6.15× faster | ok |
| ack | `ack --noenv -l -i -Q XYLOPHONE_NEEDLE text` | 198.65 ms | 197.75 ms | 3.18 ms | 6.07× slower | ok |
| pcre2grep | `pcre2grep -r -l -i -F XYLOPHONE_NEEDLE text` | 180.38 ms | 178.59 ms | 2.10 ms | 5.51× slower | ok |
| grep (BSD) | `grep -r -l -i -F XYLOPHONE_NEEDLE text` | 1011.25 ms | 1001.24 ms | 8.54 ms | 30.86× slower | ok |

### grep / count_regex

Count matching lines per file for a regex (-c -E)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -c --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 32.83 ms | 32.74 ms | 0.40 ms | baseline | ok |
| rg (ripgrep) | `rg -c --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 69.91 ms | 68.12 ms | 1.32 ms | 2.13× slower | ok |
| ag | `ag -c '(quux\|zorp)[0-9]+' text` | 54.43 ms | 53.16 ms | 0.77 ms | 1.66× slower | ok |
| ggrep (GNU grep) | `ggrep -rcE '(quux\|zorp)[0-9]+' text` | 65.85 ms | 64.49 ms | 1.18 ms | 2.01× slower | ok |
| ugrep | `ugrep -rcE --no-config '(quux\|zorp)[0-9]+' text` | 4.73 ms | 4.42 ms | 0.24 ms | 6.94× faster | ok |
| ack | `ack --noenv -c '(quux\|zorp)[0-9]+' text` | 483.40 ms | 476.11 ms | 7.73 ms | 14.73× slower | ok |
| pcre2grep | `pcre2grep -rc '(quux\|zorp)[0-9]+' text` | 186.31 ms | 185.62 ms | 0.89 ms | 5.68× slower | ok |
| grep (BSD) | `grep -rcE '(quux\|zorp)[0-9]+' text` | 975.70 ms | 966.73 ms | 7.85 ms | 29.67× slower | ok |

### find / all_files

List every regular file under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -t f . tree` | 11.05 ms | 10.99 ms | 0.17 ms | baseline | ok |
| fd | `fd --no-ignore -t f . tree` | 15.40 ms | 13.68 ms | 1.13 ms | 1.39× slower | ok |
| gfind (GNU find) | `gfind tree -type f` | 16.11 ms | 15.42 ms | 0.53 ms | 1.46× slower | ok |
| find (BSD) | `find tree -type f` | 34.61 ms | 34.29 ms | 0.35 ms | 3.13× slower | ok |

### find / extension_py

List files with extension .py under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -e py . tree` | 10.91 ms | 10.60 ms | 0.17 ms | baseline | ok |
| fd | `fd --no-ignore -e py -t f . tree` | 14.65 ms | 12.68 ms | 0.95 ms | 1.34× slower | ok |
| gfind (GNU find) | `gfind tree -type f -name '*.py'` | 16.09 ms | 15.18 ms | 0.43 ms | 1.47× slower | ok |
| find (BSD) | `find tree -type f -name '*.py'` | 34.93 ms | 34.40 ms | 0.77 ms | 3.20× slower | ok |

### find / name_glob

List files whose basename matches the glob file_2?.* under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -g 'file_2?.*' -t f tree` | 10.81 ms | 10.45 ms | 0.19 ms | baseline | ok |
| fd | `fd --no-ignore -g 'file_2?.*' -t f tree` | 14.04 ms | 13.90 ms | 0.11 ms | 1.30× slower | ok |
| gfind (GNU find) | `gfind tree -type f -name 'file_2?.*'` | 16.19 ms | 15.68 ms | 0.35 ms | 1.50× slower | ok |
| find (BSD) | `find tree -type f -name 'file_2?.*'` | 34.22 ms | 33.42 ms | 0.53 ms | 3.17× slower | ok |

### find / directories

List subdirectories of tree/ (excluding tree/ itself)

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -t d . tree` | 10.70 ms | 10.51 ms | 0.32 ms | baseline | ok |
| fd | `fd --no-ignore -t d . tree` | 14.52 ms | 12.67 ms | 1.50 ms | 1.36× slower | ok |
| gfind (GNU find) | `gfind tree -mindepth 1 -type d` | 15.12 ms | 14.54 ms | 0.36 ms | 1.41× slower | ok |
| find (BSD) | `find tree -mindepth 1 -type d` | 28.92 ms | 28.44 ms | 0.54 ms | 2.70× slower | ok |

### find / max_depth_2

List files no deeper than two levels below tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -t f -d 2 . tree` | 2.98 ms | 2.72 ms | 0.22 ms | baseline | ok |
| fd | `fd --no-ignore -t f -d 2 . tree` | 6.90 ms | 6.13 ms | 0.82 ms | 2.32× slower | ok |
| gfind (GNU find) | `gfind tree -maxdepth 2 -type f` | 3.21 ms | 2.93 ms | 0.36 ms | 1.08× slower | ok |
| find (BSD) | `find tree -maxdepth 2 -type f` | 2.87 ms | 2.84 ms | 0.51 ms | 1.04× faster | ok |

### du / summary_tree

Total 1K-block disk usage of tree/

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -s -k tree` | 9.97 ms | 9.74 ms | 0.30 ms | baseline | ok |
| du (BSD) | `du -sk tree` | 38.57 ms | 36.12 ms | 1.48 ms | 3.87× slower | ok |
| gdu (GNU du) | `gdu -sk tree` | 37.64 ms | 36.81 ms | 1.25 ms | 3.78× slower | ok |
| dust | `dust -P -b -c -o k -d 0 tree` | 20.81 ms | 20.30 ms | 0.33 ms | 2.09× slower | ok |

### du / summary_all

Total 1K-block disk usage of the whole corpus

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -s -k .` | 11.86 ms | 11.43 ms | 2.88 ms | baseline | ok |
| du (BSD) | `du -sk .` | 45.71 ms | 44.44 ms | 1.23 ms | 3.85× slower | ok |
| gdu (GNU du) | `gdu -sk .` | 47.14 ms | 45.53 ms | 0.93 ms | 3.97× slower | ok |
| dust | `dust -P -b -c -o k -d 0 .` | 24.45 ms | 23.85 ms | 0.29 ms | 2.06× slower | ok |

### du / depth1_tree

Per-directory 1K-block disk usage one level below tree/

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -d 1 -k tree` | 9.79 ms | 9.72 ms | 3.52 ms | baseline | ok |
| du (BSD) | `du -d 1 -k tree` | 37.83 ms | 37.04 ms | 0.64 ms | 3.87× slower | ok |
| gdu (GNU du) | `gdu -d 1 -k tree` | 36.41 ms | 35.78 ms | 1.62 ms | 3.72× slower | ok |
| dust | `dust -P -b -c -o k -d 1 -p tree` | 20.61 ms | 20.36 ms | 0.23 ms | 2.11× slower | ok |

### jq / identity_compact

Parse data.json and re-serialize compactly (-c .)

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c . data.json` | 25.61 ms | 25.28 ms | 0.63 ms | baseline | ok |
| jq (Homebrew) | `jq -c . data.json` | 508.99 ms | 499.50 ms | 6.83 ms | 19.88× slower | ok |
| jq (system) | `/usr/bin/jq -c . data.json` | 506.27 ms | 503.50 ms | 6.17 ms | 19.76× slower | ok |
| gojq | `gojq -c . data.json` | 242.86 ms | 237.13 ms | 4.60 ms | 9.48× slower | ok |
| jaq | `jaq -c . data.json` | 176.80 ms | 175.53 ms | 5.89 ms | 6.90× slower | ok |

### jq / filter_project

Filter active records with score >= 500 and project three fields

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 37.79 ms | 37.13 ms | 1.52 ms | baseline | ok |
| jq (Homebrew) | `jq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 229.58 ms | 227.06 ms | 3.64 ms | 6.08× slower | ok |
| jq (system) | `/usr/bin/jq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 222.08 ms | 217.52 ms | 5.83 ms | 5.88× slower | ok |
| gojq | `gojq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 241.40 ms | 238.77 ms | 2.49 ms | 6.39× slower | ok |
| jaq | `jaq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 194.31 ms | 192.55 ms | 3.58 ms | 5.14× slower | ok |

### jq / group_by_category

Group records by category and compute count and score total

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 137.65 ms | 132.11 ms | 4.77 ms | baseline | ok |
| jq (Homebrew) | `jq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 361.72 ms | 353.23 ms | 7.10 ms | 2.63× slower | ok |
| jq (system) | `/usr/bin/jq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 321.23 ms | 314.29 ms | 5.43 ms | 2.33× slower | ok |
| gojq | `gojq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 281.96 ms | 274.07 ms | 4.70 ms | 2.05× slower | ok |
| jaq | `jaq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 205.82 ms | 200.57 ms | 4.09 ms | 1.50× slower | ok |

### jq / ndjson_filter

Stream events.ndjson, keep active score >= 500 records, emit [id, category, score]

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 46.01 ms | 45.50 ms | 0.34 ms | baseline | ok |
| jq (Homebrew) | `jq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 156.36 ms | 155.12 ms | 0.60 ms | 3.40× slower | ok |
| jq (system) | `/usr/bin/jq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 146.93 ms | 145.22 ms | 1.23 ms | 3.19× slower | ok |
| gojq | `gojq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 212.40 ms | 211.49 ms | 2.35 ms | 4.62× slower | ok |
| jaq | `jaq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 139.84 ms | 138.46 ms | 0.77 ms | 3.04× slower | ok |

### awk / sum_amount

Sum the amount column of rows.csv and print with %.2f

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 17.19 ms | 17.05 ms | 0.12 ms | baseline | ok |
| awk (BSD) | `awk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 323.64 ms | 320.14 ms | 1.73 ms | 18.83× slower | ok |
| gawk (GNU awk) | `gawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 71.20 ms | 69.79 ms | 1.73 ms | 4.14× slower | ok |
| mawk | `mawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 54.69 ms | 54.31 ms | 0.64 ms | 3.18× slower | ok |

### awk / filter_count

Count active rows in cat_7 using field equality

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 19.27 ms | 18.42 ms | 0.57 ms | baseline | ok |
| awk (BSD) | `awk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 341.86 ms | 340.19 ms | 8.59 ms | 17.73× slower | ok |
| gawk (GNU awk) | `gawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 90.89 ms | 89.06 ms | 1.18 ms | 4.72× slower | ok |
| mawk | `mawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 56.23 ms | 55.67 ms | 0.62 ms | 2.92× slower | ok |

### awk / regex_count

Count rows whose item name matches a regex

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 29.12 ms | 28.77 ms | 0.80 ms | baseline | ok |
| awk (BSD) | `awk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 354.93 ms | 349.76 ms | 10.15 ms | 12.20× slower | ok |
| gawk (GNU awk) | `gawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 77.31 ms | 75.22 ms | 1.58 ms | 2.66× slower | ok |
| mawk | `mawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 52.80 ms | 52.32 ms | 0.37 ms | 1.81× slower | ok |

### awk / word_freq

Count word frequencies in words.txt and print word count pairs

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 43.75 ms | 43.51 ms | 0.13 ms | baseline | ok |
| awk (BSD) | `awk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 442.33 ms | 434.97 ms | 13.36 ms | 10.11× slower | ok |
| gawk (GNU awk) | `gawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 242.89 ms | 240.09 ms | 5.37 ms | 5.55× slower | ok |
| mawk | `mawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 139.92 ms | 139.77 ms | 1.19 ms | 3.20× slower | ok |
