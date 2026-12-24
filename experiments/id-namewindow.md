# Extending the search to whole components lost both usable quartets

[Plan](id-namewindow-plan.md) · [Frozen proposals](id-namewindow-proposals.csv) · [Support](id-namewindow-decisions.csv) · [Boundary accounting](id-namewindow-boundary.csv) · [Dates, pairs and omissions](id-namewindow-summary.csv)

One proposal per merged component, four peaks each, across 173 S07
components. All 692 cuts were available in each search. Earlier
support requires both catalogue labels on previous dates among clips
without repeated anchor windows. No assignment was attempted.

| Scope | Annotation ceiling | With history | Peak hits | Balanced top four | With history |
|---|---:|---:|---:|---:|---:|
| Full second with highest fourth peak | 29 | 16 | 396 | 4 | 2 |
| Entire prefix of full seconds | 38 | 18 | 418 | 2 | 1 |
| Whole including tail | 42 | 19 | 416 | 1 | 0 |

All 42 components with exactly two labels throughout could supply
a balanced quartet given true marks. Among these 42, 33 had a
suitable full second. Four of those were missed by choosing the
second with the highest fourth peak. Five more required crossing
a full-second boundary and four needed tail marks. Of those nine
only 225 (February 3, 5560/5561) had both earlier labels. Its four
whole-component peaks matched three 5560 marks and one unresolved
peak. An additional component, 64, had a suitable full second but
three labels over the whole span. Thus any full second supported
34 components, 18 with history.

The best-second rule retained 174 and 179 (February 1, 5130/5560)
without both earlier references, plus 232 (February 3, 5560/5561)
and 277 (February 7, 5560/5727) with both. Extending to the prefix
turned 174 and 277 into three-to-one matches. Tail peaks displaced
two positions in 232, leaving three clean matches. Only 179
survived. No omission of one evaluation date reversed the loss
of usable support. More clean hits overall therefore do not justify
changing the unit for this search. The wider windows can combine
separate events. Counts describe catalogue labels on reused clips
without verifying physical sources.

## Replay

Python 3.11+, NumPy 2.3.5 and SciPy 1.17.1. Supply S07 mono WAV
1–362. The script verifies source hashes and all 257 original
top fours. A second implementation using sorted peaks checks
every selection. Positions are component samples from zero.
Summary gains and losses use the selected second as baseline.
The names field follows each search scope.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
for table in peaks decisions
do
  curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namedaypool-$table.csv" -o "$tmp/id-namedaypool-$table.csv"
done
python3 -IB experiments/id_namewindow.py ../inputs "$tmp/anchors.csv" "$tmp"
git diff --exit-code -- experiments/id-namewindow-*.csv
```

## What remains below rank four?

The [overlap audit](id-nameoverlap.md) finds that 18 of 19 components
with balanced marks and both earlier labels permit overlapping rows.
Among 13 peaks, nine retain such an overlap. The [contiguous scan](id-interleavepool.md)
retains five of those nine, all alternating and supplied by just two
label pairs. This measures annotation support after search. It cannot
establish who called or whether a whale responded.
