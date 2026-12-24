# The weakest pick flagged more unmatched times than recurrent shape

[Plan 72eaa9562](id-detectionreview-plan.md) · [Code](id_detectionreview.py) · [All decisions](id-detectionreview-decisions.csv) · [File and date groups and omissions](id-detectionreview-summary.csv)

**Neither panel passed.** Given one pick to inspect in each set of
seven, checking the weakest filtered peak found 102 unmatched picks
on Remote versus 82 by shape recurrence. On S04 the difference was
two, with neither rule far from uniform expectation. An unmatched
pick is more than 2 ms from every supplied target. Such a pick may
be a real click. Recurrence itself provides no source label.

| Panel and subset | Windows | Recurrent | Weakest | Uniform expectation | Recurrent alone / weakest alone |
|---|---:|---:|---:|---:|---:|
| Remote all |391|82|102|67.43|44 / 64|
| Remote mixed |251|80|100|65.43|44 / 64|
| Remote incomplete issued |147|51|63|40.29|26 / 38|
| S04 all |146|17|19|17.14|10 / 12|
| S04 mixed |65|17|19|17.14|10 / 12|
| S04 incomplete issued |36|8|12|8.00|5 / 9|

Mixed windows have both matched and unmatched picks. Incomplete
issued windows are a retrospective subset of
[#2247](https://github.com/DenisSergeevitch/whales2human/pull/2247).
The two rules chose the same peak 58 times on Remote and 26 on S04.
Uniform expectation sums the fraction unmatched in each window.

## Coverage and dependence

Remote recurrence found 11–23 fewer unmatched picks than weakest
after dropping any one of 31 files or 23 date groups. Its advantage
over uniform expectation remained 6.86–15.57. Remote includes filename
proxies for dates. On S04, dropping each file gave a difference from
−5 to +2 versus weakest, positive once in 15 omissions. May 20 alone
contributed 141 windows including 61 mixed and all the hits for both
rules. May 23 had just four mixed windows and falls below the planned
20-window omission screen when considered alone.

Across 537 windows the features used 53 distinct Remote file ends
and 26 S04 file ends. Each end supplied two disjoint 1.05 s excerpts,
each with seven peaks. We chose the end farther from the entire
search including filtering context and left at least a 1 s gap.
A file end can supply many searches and can include events relevant
to another window. No annotations outside the target were used.
These are reused, dependent windows.

## Procedure and checks

Replay the original seven height-ordered picks and their target
matches. Apply the same 3–20 kHz forward-backward filter separately
to each outside excerpt and each search. At each peak use the signed
2 ms waveform centered on the sample. Subtract its mean and normalize
to unit length. For each search pick find the highest absolute
correlation in each excerpt and use the smaller of those two values.
Review the largest recurrence score. Compare to the smallest absolute
filtered peak height at the same one-pick budget. Resolve ties by
earlier position. The decision CSV stores both excerpt maxima in
time order, the start sample of the two-excerpt block and the
unmatched indicator for each search pick. An independent iterative
maximum and standard-deviation normalization check reproduced all
chosen positions. This checks review prioritization only.

Use the same Remote and S04 recordings as #2247 and repository
manifests. Tested with Python 3.11+, NumPy 2.3.5, SoundFile 0.13.1
and SciPy 1.17.1. Only a pinned CSV is fetched below.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-decisions.csv" -o "$tmp/decisions.csv"
python3 -IB experiments/id_detectionreview.py ../inputs "$tmp/decisions.csv"
git diff --exit-code -- experiments/id-detectionreview-*.csv
```
