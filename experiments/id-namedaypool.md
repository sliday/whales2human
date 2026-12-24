# Local coverage with four or thirteen peaks per catalogue second

[Plan a64eb1eb3](id-namedaypool-plan.md) · [Frozen ranks](id-namedaypool-peaks.csv) · [Assignments](id-namedaypool-decisions.csv) · [Date totals](id-namedaypool-summary.csv)

Of 38 seconds whose annotations could support two marks per name,
the leading four preserved that minimum in **6/38** and the leading
13 in **20/38**. Of 21 with prior dates for both names the corresponding
ceilings were **3/21 and 13/21**. Those thirteen come from ten
components. This increases the allowance to four or thirteen per
second. The original one-per-second aggregate component budget
found no past-supported opportunity.

## What the peaks actually contain

Freeze each second's candidates on its own amplitude scale before
joining names and times. No comparison across crops. Use the same
nonoverlapping 257 seconds in 173 components as namefour. A match
must be uniquely nearest within 88 frames and survive both exclusion
rules from that audit. Keep all 12 clipping flags. Every list filled.

|Depth|Picks|Clean matches|No nearby mark|Nearest tie|Excluded nearest|Mean shifted matches|
|---|---:|---:|---:|---:|---:|---:|
|4|1028|550|468|8|2|14.94|
|13|3341|861|2465|11|4|54.45|

The shift check moves the mark pattern through 100 circular offsets
per second. Chance coincidences increase with depth. This check
cannot determine which peaks are noise. The catalogue anchors
themselves were acoustically selected and may omit real signals.
Using the top 13 still loses at least one required match in 18/38
seconds, and 20 surviving opportunities span only 17 components.

Grouping the two strongest peaks against ranks three and four
gave three exact homogeneous pairs of distinct labels across 257
seconds. Taking failures in order, 194 seconds had other than two
original labels, 25 lacked sufficient clean marks, 28 had missing
or ambiguous matches, four had unequal representation, and three
had balanced marks grouped incorrectly. Component 59 had an exact
case on the first date. The two exact cases with earlier references
both involve labels 5560 and 5727 on February 7, components 276
and 277. They provide no independent day replication.

|2005 date|Seconds|Eligible / both past|Joint at 4 / 13|Joint with past at 4 / 13|Exact first four|
|---|---:|---:|---:|---:|---:|
|Jan 23|86|10 / 0|1 / 3|0 / 0|1|
|Jan 26|9|0 / 0|0 / 0|0 / 0|0|
|Feb 1|36|7 / 0|2 / 4|0 / 0|0|
|Feb 2|17|2 / 2|0 / 1|0 / 1|0|
|Feb 3|50|15 / 15|1 / 8|1 / 8|0|
|Feb 7|13|3 / 3|2 / 3|2 / 3|2|
|Feb 17|16|1 / 1|0 / 1|0 / 1|0|
|Feb 18|29|0 / 0|0 / 0|0 / 0|0|
|Mar 2|1|0 / 0|0 / 0|0 / 0|0|

These are timing and grouping diagnostics. No name was predicted.
No source or tag-wearer assumption follows. Assignment codes in
the decisions table denote no nearby mark (-), tied nearest (?),
or an excluded anchor (x). IDs appear only when evaluating a match.

## Replay

Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) and
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) via
[#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv),
[id-pooledlag](id-pooledlag-features.csv) and local namefour commit
5f9bc8a39549d41f7576087af43a87607be4a4f2. Inputs and frozen ranks
are hash checked. Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and
SoundFile 0.13.1. Independent replay uses SoundFile, repeated
maxima and scalar nearest-anchor checking on all 3341 peaks.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
a="$tmp/anchors.csv"
s=experiments/id-namefour-seconds.csv
python3 -IB experiments/id_namedaypool_freeze.py ../inputs "$a"
python3 -IB experiments/id_namedaypool.py "$a" "$s"
python3 -IB experiments/id_namedaypool_check.py ../inputs "$a"
git diff --exit-code -- experiments/id-namedaypool-*.csv
```
