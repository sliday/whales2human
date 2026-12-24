# Supplemental transfer to one tag deployment

[Plan](id-tagpool-plan.md) · [Frozen allocation](id-tagpool-budget.csv) · [Decisions](id-tagpool-decisions.csv) · [Cluster totals and reallocations](id-tagpool-summary.csv)

Exploratory by @alitsvin with Codex. Apply the three
[#2287 rules](https://github.com/alitsvin/whales2human/blob/9c924012f736783c8d4d262f99debf165f61591f/experiments/id-quietbudget-plan.md)
on the 139 eligible tag seconds of sw061b, March 2, 2015. The
absolute-height rule gave more matches on each channel, including
after each cluster omission. **Most extra picks still had no worksheet
match.** A proposal slot is a peak, with no measured inspection time.

## Same 139 additions on each channel

Keep the first k peaks on every second. Uniform adds rank k+1.
Pool remaining ranks k+1 through 13 across the one deployment by
absolute filtered height or relative height h_i/h_k. Earlier seconds
then earlier ranks break ties. Select without consulting flags,
counts or target offsets. Credit the nearest mark within 240 samples
(2 ms), equally dividing exact ties. The grid already uses privileged
knowledge that each second has 1–12 entries. This extension cannot
test the full unmarked grid of #2290.

|Channel and rule|Added matches|Unmatched|Mixed slots|Added Focal 0|Two each /52|Seconds used|Multiple slots|
|---|---:|---:|---:|---:|---:|---:|---:|
|1 uniform|20|119|66|20|29|139|0|
|1 absolute|44|95|97|43|36|42|36|
|1 relative|16|123|72|16|30|52|38|
|2 uniform|23|116|66|23|27|139|0|
|2 absolute|50|89|98|49|35|42|34|
|2 relative|23|116|74|23|30|52|43|

Baseline matches were 563 and 558. Only the 66 mixed seconds are
scored by role. There the starting Focal 0 credits were 90 and 85
of 188, with 221 of 226 for Focal 1 on each channel and no new
Focal 1 matches. Of 52 seconds with two or more marks of each
role, 27 and 25 initially retained that minimum. This measures
availability for further review, with no assignment of peaks to
callers. Unmatched peaks could include real clicks.

## Concentration and sensitivity

Absolute ordering allocated at most 10 slots to any one second or
clip and used 40 of 130 selected clips on each channel. Clip 1231
accounted for eight new Focal 0 credits on each channel. Cluster 0
contributed 22 of 43 and 22 of 49 new Focal 0 credits, all from 22
slots. Removing it weakens the contrast. Each row below re-ranks
all remaining candidates from scratch with one slot per remaining
second in aggregate. Entries are absolute / uniform / relative.

|Omitted cluster|Budget|All hits 1 added|All hits 2 added|Focal 0 added 1|Focal 0 added 2|
|---|---:|---|---|---|---|
|0|109|21 / 11 / 11|27 / 13 / 18|20 / 11 / 11|26 / 13 / 18|
|1|122|43 / 17 / 14|48 / 20 / 21|42 / 17 / 14|47 / 20 / 21|
|2|109|30 / 12 / 8|33 / 14 / 9|29 / 12 / 8|33 / 14 / 9|
|3|136|44 / 20 / 16|52 / 23 / 23|43 / 20 / 16|51 / 23 / 23|
|5|80|39 / 20 / 19|42 / 22 / 22|39 / 20 / 19|42 / 22 / 22|

Both channels share one recording. The same tag, earlier mixed-role
outcomes and first extra rank were known. The Focal flag can reflect
received level and annotation choices, and cannot verify identity.
Deployment-wide ranking is offline and may depend on gain, crop
mapping and local activity. Clusters offer no cross-day replication.

## Reproduce from pinned tables

Use the [#2280 ranks and tag-second worksheet offsets](https://github.com/alitsvin/whales2human/blob/fd398f0de678397e7e5a0d1396afbf8f959751a3/experiments/id-taggrid-decisions.csv)
and [#2284 role credits](https://github.com/alitsvin/whales2human/blob/f5e91bbf8ac8297d3a14f0607bf53df89bdab2da/experiments/id-rolecoverage-decisions.csv).
These derive from Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips)
and Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
via [the #914 crop mapping](stereo_caller_label.py).
The script checks SHA-256 for both tables and the frozen budget.
Python 3.11.6 with NumPy 2.3.5, from repository root.

```sh
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
a="$d/id-taggrid-decisions.csv"
b="$d/id-rolecoverage-decisions.csv"
curl -fsSL "$base/fd398f0de678397e7e5a0d1396afbf8f959751a3/experiments/id-taggrid-decisions.csv" -o "$a"
curl -fsSL "$base/f5e91bbf8ac8297d3a14f0607bf53df89bdab2da/experiments/id-rolecoverage-decisions.csv" -o "$b"
python -IB experiments/id_tagpool_freeze.py "$a"
python -IB experiments/id_tagpool.py "$a" "$b"
python -IB experiments/id_tagpool_check.py "$a" "$b"
git diff --exit-code -- experiments/id-tagpool-*.csv
```

[Allocation](id_tagpool_freeze.py) writes extension lengths. Ranks
are consecutive after k. [Scoring](id_tagpool.py) reads that freeze.
[Independent check](id_tagpool_check.py) repeatedly takes the best
next rank and checks each extension, match count, Focal 0 gain and
two-each flag for all 36 channel, omission and rule combinations.
