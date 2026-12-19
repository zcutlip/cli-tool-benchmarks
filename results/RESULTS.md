# Blood CLI tool benchmark results

- Generated: 2026-12-19T07:05:32+00:00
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
| grep | literal_files | bgrep | 32.96 ms | ugrep (5.28 ms) | 6.24× | 2/8 | ok |
| grep | regex_files | bgrep | 32.23 ms | ugrep (5.14 ms) | 6.27× | 2/8 | ok |
| grep | icase_files | bgrep | 33.07 ms | ugrep (5.53 ms) | 5.98× | 2/8 | ok |
| grep | count_regex | bgrep | 33.44 ms | ugrep (4.80 ms) | 6.97× | 2/8 | ok |
| find | all_files | bfd | 11.19 ms | fd (14.35 ms) | 0.78× | 1/4 | ok |
| find | extension_py | bfd | 10.92 ms | fd (14.76 ms) | 0.74× | 1/4 | ok |
| find | name_glob | bfd | 10.95 ms | fd (14.13 ms) | 0.77× | 1/4 | ok |
| find | directories | bfd | 11.08 ms | fd (14.71 ms) | 0.75× | 1/4 | ok |
| find | max_depth_2 | bfd | 3.21 ms | find (BSD) (3.58 ms) | 0.90× | 1/4 | ok |
| du | summary_tree | bdu | 10.18 ms | dust (24.30 ms) | 0.42× | 1/4 | ok |
| du | summary_all | bdu | 11.83 ms | dust (29.02 ms) | 0.41× | 1/4 | ok |
| du | depth1_tree | bdu | 10.08 ms | dust (24.50 ms) | 0.41× | 1/4 | ok |
| jq | identity_compact | bjq | 26.17 ms | jaq (177.94 ms) | 0.15× | 1/5 | ok |
| jq | filter_project | bjq | 36.97 ms | jaq (191.65 ms) | 0.19× | 1/5 | ok |
| jq | group_by_category | bjq | 140.94 ms | jaq (209.37 ms) | 0.67× | 1/5 | ok |
| jq | ndjson_filter | bjq | 46.76 ms | jaq (142.14 ms) | 0.33× | 1/5 | ok |
| awk | sum_amount | bawk | 17.72 ms | mawk (56.18 ms) | 0.32× | 1/4 | ok |
| awk | filter_count | bawk | 19.30 ms | mawk (56.68 ms) | 0.34× | 1/4 | ok |
| awk | regex_count | bawk | 28.78 ms | mawk (52.40 ms) | 0.55× | 1/4 | ok |
| awk | word_freq | bawk | 44.14 ms | mawk (144.55 ms) | 0.31× | 1/4 | ok |

## Details

### grep / literal_files

List files containing a fixed literal string (-l -F)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l -F --no-config --no-ignore xylophone_needle text` | 32.96 ms | 32.35 ms | 0.37 ms | baseline | ok |
| rg (ripgrep) | `rg -l -F --no-config --no-ignore xylophone_needle text` | 40.00 ms | 39.05 ms | 1.30 ms | 1.21× slower | ok |
| ag | `ag -l -F xylophone_needle text` | 54.03 ms | 53.60 ms | 0.29 ms | 1.64× slower | ok |
| ggrep (GNU grep) | `ggrep -rlF xylophone_needle text` | 94.44 ms | 92.83 ms | 1.40 ms | 2.87× slower | ok |
| ugrep | `ugrep -rlF --no-config xylophone_needle text` | 5.28 ms | 5.21 ms | 0.11 ms | 6.24× faster | ok |
| ack | `ack --noenv -l -Q xylophone_needle text` | 273.51 ms | 272.40 ms | 2.82 ms | 8.30× slower | ok |
| pcre2grep | `pcre2grep -rlF xylophone_needle text` | 225.67 ms | 223.80 ms | 1.84 ms | 6.84× slower | ok |
| grep (BSD) | `grep -rlF xylophone_needle text` | 235.01 ms | 232.08 ms | 2.62 ms | 7.13× slower | ok |

### grep / regex_files

List files matching a regex with alternation and quantifiers (-l -E)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 32.23 ms | 31.95 ms | 0.27 ms | baseline | ok |
| rg (ripgrep) | `rg -l --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 74.61 ms | 73.41 ms | 0.64 ms | 2.31× slower | ok |
| ag | `ag -l '(quux\|zorp)[0-9]+' text` | 56.27 ms | 56.22 ms | 0.16 ms | 1.75× slower | ok |
| ggrep (GNU grep) | `ggrep -rlE '(quux\|zorp)[0-9]+' text` | 67.18 ms | 66.47 ms | 0.86 ms | 2.08× slower | ok |
| ugrep | `ugrep -rlE --no-config '(quux\|zorp)[0-9]+' text` | 5.14 ms | 4.84 ms | 0.19 ms | 6.27× faster | ok |
| ack | `ack --noenv -l '(quux\|zorp)[0-9]+' text` | 236.17 ms | 234.78 ms | 0.70 ms | 7.33× slower | ok |
| pcre2grep | `pcre2grep -rl '(quux\|zorp)[0-9]+' text` | 175.57 ms | 175.25 ms | 0.49 ms | 5.45× slower | ok |
| grep (BSD) | `grep -rlE '(quux\|zorp)[0-9]+' text` | 74.64 ms | 73.94 ms | 0.55 ms | 2.32× slower | ok |

### grep / icase_files

List files matching a fixed string case-insensitively (-l -i -F)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -l -i -F --no-config --no-ignore XYLOPHONE_NEEDLE text` | 33.07 ms | 32.76 ms | 0.21 ms | baseline | ok |
| rg (ripgrep) | `rg -l -i -F --no-config --no-ignore XYLOPHONE_NEEDLE text` | 40.69 ms | 40.65 ms | 0.63 ms | 1.23× slower | ok |
| ag | `ag -l -i -F XYLOPHONE_NEEDLE text` | 54.36 ms | 54.01 ms | 0.38 ms | 1.64× slower | ok |
| ggrep (GNU grep) | `ggrep -r -l -i -F XYLOPHONE_NEEDLE text` | 94.78 ms | 93.74 ms | 2.73 ms | 2.87× slower | ok |
| ugrep | `ugrep -r -l -i -F --no-config XYLOPHONE_NEEDLE text` | 5.53 ms | 5.24 ms | 0.32 ms | 5.98× faster | ok |
| ack | `ack --noenv -l -i -Q XYLOPHONE_NEEDLE text` | 222.24 ms | 221.82 ms | 0.53 ms | 6.72× slower | ok |
| pcre2grep | `pcre2grep -r -l -i -F XYLOPHONE_NEEDLE text` | 225.29 ms | 224.41 ms | 5.63 ms | 6.81× slower | ok |
| grep (BSD) | `grep -r -l -i -F XYLOPHONE_NEEDLE text` | 1029.70 ms | 1004.90 ms | 25.34 ms | 31.15× slower | ok |

### grep / count_regex

Count matching lines per file for a regex (-c -E)

Reference output: `bgrep`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bgrep | `bgrep -c --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 33.44 ms | 33.33 ms | 0.20 ms | baseline | ok |
| rg (ripgrep) | `rg -c --no-config --no-ignore '(quux\|zorp)[0-9]+' text` | 75.93 ms | 75.45 ms | 0.92 ms | 2.27× slower | ok |
| ag | `ag -c '(quux\|zorp)[0-9]+' text` | 57.03 ms | 56.19 ms | 0.56 ms | 1.71× slower | ok |
| ggrep (GNU grep) | `ggrep -rcE '(quux\|zorp)[0-9]+' text` | 67.77 ms | 67.00 ms | 0.49 ms | 2.03× slower | ok |
| ugrep | `ugrep -rcE --no-config '(quux\|zorp)[0-9]+' text` | 4.80 ms | 4.46 ms | 0.29 ms | 6.97× faster | ok |
| ack | `ack --noenv -c '(quux\|zorp)[0-9]+' text` | 505.39 ms | 502.44 ms | 9.08 ms | 15.11× slower | ok |
| pcre2grep | `pcre2grep -rc '(quux\|zorp)[0-9]+' text` | 230.80 ms | 230.01 ms | 0.80 ms | 6.90× slower | ok |
| grep (BSD) | `grep -rcE '(quux\|zorp)[0-9]+' text` | 995.84 ms | 982.51 ms | 8.38 ms | 29.76× slower | ok |

### find / all_files

List every regular file under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -t f . tree` | 11.19 ms | 10.60 ms | 0.34 ms | baseline | ok |
| fd | `fd --no-ignore -t f . tree` | 14.35 ms | 14.28 ms | 0.20 ms | 1.28× slower | ok |
| gfind (GNU find) | `gfind tree -type f` | 16.90 ms | 16.36 ms | 0.51 ms | 1.51× slower | ok |
| find (BSD) | `find tree -type f` | 32.80 ms | 32.33 ms | 0.49 ms | 2.93× slower | ok |

### find / extension_py

List files with extension .py under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -e py . tree` | 10.92 ms | 10.58 ms | 0.28 ms | baseline | ok |
| fd | `fd --no-ignore -e py -t f . tree` | 14.76 ms | 14.54 ms | 0.61 ms | 1.35× slower | ok |
| gfind (GNU find) | `gfind tree -type f -name '*.py'` | 17.60 ms | 16.69 ms | 0.45 ms | 1.61× slower | ok |
| find (BSD) | `find tree -type f -name '*.py'` | 33.70 ms | 33.25 ms | 0.69 ms | 3.09× slower | ok |

### find / name_glob

List files whose basename matches the glob file_2?.* under tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -g 'file_2?.*' -t f tree` | 10.95 ms | 10.64 ms | 0.25 ms | baseline | ok |
| fd | `fd --no-ignore -g 'file_2?.*' -t f tree` | 14.13 ms | 12.84 ms | 0.69 ms | 1.29× slower | ok |
| gfind (GNU find) | `gfind tree -type f -name 'file_2?.*'` | 17.44 ms | 16.78 ms | 0.37 ms | 1.59× slower | ok |
| find (BSD) | `find tree -type f -name 'file_2?.*'` | 33.05 ms | 32.79 ms | 0.19 ms | 3.02× slower | ok |

### find / directories

List subdirectories of tree/ (excluding tree/ itself)

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -t d . tree` | 11.08 ms | 10.61 ms | 0.25 ms | baseline | ok |
| fd | `fd --no-ignore -t d . tree` | 14.71 ms | 14.47 ms | 0.29 ms | 1.33× slower | ok |
| gfind (GNU find) | `gfind tree -mindepth 1 -type d` | 16.15 ms | 15.79 ms | 0.33 ms | 1.46× slower | ok |
| find (BSD) | `find tree -mindepth 1 -type d` | 27.46 ms | 27.45 ms | 0.85 ms | 2.48× slower | ok |

### find / max_depth_2

List files no deeper than two levels below tree/

Reference output: `bfd`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bfd | `bfd --no-ignore -t f -d 2 . tree` | 3.21 ms | 3.06 ms | 0.14 ms | baseline | ok |
| fd | `fd --no-ignore -t f -d 2 . tree` | 7.19 ms | 6.71 ms | 0.30 ms | 2.24× slower | ok |
| gfind (GNU find) | `gfind tree -maxdepth 2 -type f` | 4.07 ms | 4.01 ms | 0.18 ms | 1.27× slower | ok |
| find (BSD) | `find tree -maxdepth 2 -type f` | 3.58 ms | 3.09 ms | 0.23 ms | 1.12× slower | ok |

### du / summary_tree

Total 1K-block disk usage of tree/

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -s -k tree` | 10.18 ms | 10.15 ms | 0.20 ms | baseline | ok |
| du (BSD) | `du -sk tree` | 60.51 ms | 60.17 ms | 0.40 ms | 5.95× slower | ok |
| gdu (GNU du) | `gdu -sk tree` | 58.98 ms | 58.77 ms | 0.80 ms | 5.79× slower | ok |
| dust | `dust -P -b -c -o k -d 0 tree` | 24.30 ms | 23.77 ms | 0.36 ms | 2.39× slower | ok |

### du / summary_all

Total 1K-block disk usage of the whole corpus

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -s -k .` | 11.83 ms | 11.70 ms | 2.63 ms | baseline | ok |
| du (BSD) | `du -sk .` | 74.66 ms | 74.38 ms | 0.34 ms | 6.31× slower | ok |
| gdu (GNU du) | `gdu -sk .` | 72.63 ms | 72.40 ms | 1.24 ms | 6.14× slower | ok |
| dust | `dust -P -b -c -o k -d 0 .` | 29.02 ms | 28.78 ms | 0.14 ms | 2.45× slower | ok |

### du / depth1_tree

Per-directory 1K-block disk usage one level below tree/

Reference output: `bdu`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bdu | `bdu -d 1 -k tree` | 10.08 ms | 9.81 ms | 3.51 ms | baseline | ok |
| du (BSD) | `du -d 1 -k tree` | 60.16 ms | 59.10 ms | 0.60 ms | 5.97× slower | ok |
| gdu (GNU du) | `gdu -d 1 -k tree` | 59.50 ms | 58.18 ms | 1.12 ms | 5.90× slower | ok |
| dust | `dust -P -b -c -o k -d 1 -p tree` | 24.50 ms | 24.10 ms | 0.29 ms | 2.43× slower | ok |

### jq / identity_compact

Parse data.json and re-serialize compactly (-c .)

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c . data.json` | 26.17 ms | 25.57 ms | 0.31 ms | baseline | ok |
| jq (Homebrew) | `jq -c . data.json` | 510.18 ms | 503.68 ms | 7.16 ms | 19.49× slower | ok |
| jq (system) | `/usr/bin/jq -c . data.json` | 513.34 ms | 503.90 ms | 10.47 ms | 19.61× slower | ok |
| gojq | `gojq -c . data.json` | 239.91 ms | 237.39 ms | 2.65 ms | 9.17× slower | ok |
| jaq | `jaq -c . data.json` | 177.94 ms | 173.56 ms | 2.79 ms | 6.80× slower | ok |

### jq / filter_project

Filter active records with score >= 500 and project three fields

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 36.97 ms | 36.80 ms | 0.24 ms | baseline | ok |
| jq (Homebrew) | `jq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 230.56 ms | 220.53 ms | 5.55 ms | 6.23× slower | ok |
| jq (system) | `/usr/bin/jq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 220.55 ms | 219.96 ms | 1.63 ms | 5.97× slower | ok |
| gojq | `gojq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 239.94 ms | 237.45 ms | 2.20 ms | 6.49× slower | ok |
| jaq | `jaq -c '.[] \| select(.active and .score >= 500) \| {id: .id, name: .name, score: .score}' data.json` | 191.65 ms | 190.91 ms | 0.72 ms | 5.18× slower | ok |

### jq / group_by_category

Group records by category and compute count and score total

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 140.94 ms | 137.02 ms | 2.09 ms | baseline | ok |
| jq (Homebrew) | `jq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 377.41 ms | 374.83 ms | 1.33 ms | 2.68× slower | ok |
| jq (system) | `/usr/bin/jq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 333.42 ms | 332.72 ms | 1.03 ms | 2.37× slower | ok |
| gojq | `gojq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 285.88 ms | 285.16 ms | 1.17 ms | 2.03× slower | ok |
| jaq | `jaq -c 'group_by(.category) \| map({category: .[0].category, count: length, total: (map(.score) \| add)})' data.json` | 209.37 ms | 206.48 ms | 2.63 ms | 1.49× slower | ok |

### jq / ndjson_filter

Stream events.ndjson, keep active score >= 500 records, emit [id, category, score]

Reference output: `bjq`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bjq | `bjq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 46.76 ms | 46.07 ms | 0.34 ms | baseline | ok |
| jq (Homebrew) | `jq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 157.37 ms | 155.56 ms | 1.72 ms | 3.37× slower | ok |
| jq (system) | `/usr/bin/jq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 150.92 ms | 147.98 ms | 2.18 ms | 3.23× slower | ok |
| gojq | `gojq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 217.84 ms | 217.17 ms | 1.42 ms | 4.66× slower | ok |
| jaq | `jaq -c 'select(.active and .score >= 500) \| [.id, .category, .score]' events.ndjson` | 142.14 ms | 141.60 ms | 0.36 ms | 3.04× slower | ok |

### awk / sum_amount

Sum the amount column of rows.csv and print with %.2f

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 17.72 ms | 17.17 ms | 0.37 ms | baseline | ok |
| awk (BSD) | `awk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 337.94 ms | 336.88 ms | 1.62 ms | 19.08× slower | ok |
| gawk (GNU awk) | `gawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 72.67 ms | 71.17 ms | 1.00 ms | 4.10× slower | ok |
| mawk | `mawk -F, '{s += $4} END {printf "%.2f\n", s}' rows.csv` | 56.18 ms | 55.07 ms | 0.60 ms | 3.17× slower | ok |

### awk / filter_count

Count active rows in cat_7 using field equality

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 19.30 ms | 19.09 ms | 0.15 ms | baseline | ok |
| awk (BSD) | `awk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 352.82 ms | 345.43 ms | 3.31 ms | 18.28× slower | ok |
| gawk (GNU awk) | `gawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 92.03 ms | 88.93 ms | 1.81 ms | 4.77× slower | ok |
| mawk | `mawk -F, '$5 == "active" && $3 == "cat_7" {n++} END {print n}' rows.csv` | 56.68 ms | 55.31 ms | 0.75 ms | 2.94× slower | ok |

### awk / regex_count

Count rows whose item name matches a regex

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 28.78 ms | 28.20 ms | 0.31 ms | baseline | ok |
| awk (BSD) | `awk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 355.64 ms | 352.25 ms | 5.92 ms | 12.36× slower | ok |
| gawk (GNU awk) | `gawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 77.66 ms | 76.43 ms | 0.87 ms | 2.70× slower | ok |
| mawk | `mawk -F, '$2 ~ /^item_00[0-9]+$/ {n++} END {print n}' rows.csv` | 52.40 ms | 51.53 ms | 0.60 ms | 1.82× slower | ok |

### awk / word_freq

Count word frequencies in words.txt and print word count pairs

Reference output: `bawk`

| Tool | Command | Median | Min | Stdev | vs Blood baseline | Check |
|---|---|---:|---:|---:|---:|---|
| bawk | `bawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 44.14 ms | 43.99 ms | 0.33 ms | baseline | ok |
| awk (BSD) | `awk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 451.16 ms | 444.27 ms | 3.65 ms | 10.22× slower | ok |
| gawk (GNU awk) | `gawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 253.50 ms | 241.10 ms | 9.36 ms | 5.74× slower | ok |
| mawk | `mawk '{for (i = 1; i <= NF; i++) c[$i]++} END {for (w in c) print w, c[w]}' words.txt` | 144.55 ms | 142.94 ms | 1.59 ms | 3.27× slower | ok |
