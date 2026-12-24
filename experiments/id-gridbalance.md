# The quieter row lost more marks even at the supplied count

[Plan 5f822a37c](id-gridbalance-plan.md) · [Code](id_gridbalance.py) · [Seconds](id-gridbalance-seconds.csv) · [Strata, files, dates and omissions](id-gridbalance-summary.csv)

**Both planned comparisons passed.** In fixed one-second bins
containing two worksheet rows, the original automatic rule recovered
a smaller share of the quieter row's marks. Supplying the total
number of marks reduced the deficit, but 12.65 percentage points
remained on Remote and 23.14 on S04. This is a property of the
recorded levels, peak selection and annotation. Rows do not identify
animals.

| Test and count | Seconds | Quieter recovery | Louder recovery | Difference, points |
|---|---:|---:|---:|---:|
| Remote automatic |316|67.28%|89.93%|22.65|
| Remote supplied |316|79.78%|92.43%|12.65|
| S04 automatic |257|51.69%|92.22%|40.53|
| S04 supplied |257|68.79%|91.93%|23.14|

Each second gets equal weight. Sort the two rows separately inside
each second by median raw demeaned RMS on [-2,8) ms reference cuts.
Four Remote seconds had tied medians and were excluded from both
comparisons. The CSV retains these with arbitrary order by row
number. Use the same height-ranked candidates of
[#2262](https://github.com/alitsvin/whales2human/blob/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount.md)
up to the automatic or supplied count. Each selected peak contributes
one unit to the nearest target within 2 ms, split on a distance tie.

## Too few picks and replacements

| Undercounts only | Seconds | Missing slots | Quieter auto → supplied | Louder auto → supplied | Unmatched at supplied count |
|---|---:|---:|---:|---:|---:|
| Remote |93|363|4.04% → 68.31%|77.07% → 90.29%|123|
| S04 |115|319|2.84% → 47.97%|92.06% → 92.06%|199|

Across all paired seconds at supplied count, 248 Remote and 276 S04
selected peaks lacked a target match. Each such pick leaves one unit
of target credit missing. A non-target peak can be a real sound.
Supplying the total also **shortens** overcounts. In 99 Remote
overcounts the difference rose from 1.86 to 17.90 points and in 45
S04 overcounts from −4.81 to 11.19 points. When the automatic count
already matched, differences were 1.45 and 3.85 points (124 and 97
seconds). These are retrospective subsets.

## Dependence and ambiguity

| Subset | Remote seconds | Remote auto / supplied, points | S04 seconds | S04 auto / supplied, points |
|---|---:|---:|---:|---:|
| Equal row sizes, all gaps >10 ms |82|26.04 / 16.61|48|42.15 / 22.26|
| Any internal gap ≤10 ms |19|40.04 / 7.19|12|62.50 / 37.78|
| No clipping in second or cuts |316|22.65 / 12.65|119|26.75 / 18.82|

At supplied count, 19 Remote peaks and one S04 peak had multiple
targets in tolerance. All 19 Remote ties shared credit. The S04
case had a unique nearest mark. At automatic count, ten Remote
and one S04 peak had multiple nearby targets. The separation rule
prevents two selected peaks competing for one target.

After dropping one Remote date group, the automatic difference
ranged from 20.87 to 26.04 points and the supplied difference from
11.65 to 14.75. With equal file weight the two gaps were 28.76 and
12.76. Remote includes filename date proxies. S04 May 20 (205 seconds)
gave 41.22 and 27.17 points and May 23 (52 seconds) 37.82 and 7.24.
Equal file weight gave 44.30 and 29.68 points. These panels were
reused. The level measure shares audio with the detector and may
include another impulse. Neither source strength nor an independent
listener effect follows.

## Replay

The script checks worksheet and #2262 table hashes, verifies the
target samples and audio format, and reads only intervals covering
relevant cuts. A second calculation using individual reference cuts
and scalar allocation reproduced all row medians and recovery rates.
Use #2262 sources with Python 3.11+, NumPy 2.3.5, SoundFile 0.13.1
and xlrd 2.0.2.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount-decisions.csv" -o "$tmp/count.csv"
python3 -IB experiments/id_gridbalance.py ../inputs "$tmp/count.csv"
git diff --exit-code -- experiments/id-gridbalance-*.csv
```
