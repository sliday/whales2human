# Even a perfect selector can recover only three seconds with joint lag naming

[Post hoc plan](id-nameceiling-plan.md) · [Code](id_nameceiling.py) · [Grid](id-nameceiling-support.csv) · [Every quartet](id-nameceiling-decisions.csv) · [Seconds](id-nameceiling-seconds.csv) · [Dates and pairs](id-nameceiling-summary.csv)

Among 257 catalogue seconds, 20 contained at least one admissible
four-peak subset and only 13 had both names in the earlier gallery.
**Joint naming could succeed on at most 3/13 of these seconds and
RMS-first on 2/13.** That is 3/257 and 2/257 on the full grid.
This limit uses the annotations twice, first to supply genuinely
balanced subsets and then to choose the best outcome in hindsight.
It bounds the fixed methods on this list of peaks only.

## Sensitivity within seconds

Both methods succeeded on the sole quartet in 197:1 and all three
in 219:1. Joint naming alone could also recover 276:1, where one
of 18 choices was exact, 11 wrong and six refused. It never solved
any remaining supported second. The apparent advantage therefore
depends on selecting a single specific quartet from one second.

| Rule | Any exact | Any wrong | Any refusal | Uniform exact | Uniform wrong | Uniform refusal |
|---|---:|---:|---:|---:|---:|---:|
| Joint |3/13|4/13|10/13|15.81%|24.19%|60.00%|
| RMS-first |2/13|5/13|7/13|15.38%|35.04%|49.57%|

The first three columns can overlap. Uniform rates average the
within-second fractions, treating each second equally. Giving the
ten components equal weight yields 30% and 20% oracle opportunities
and 20.56% and 20.00% uniform exact outcomes. Across 110 dependent
choices, joint had five exact, 11 wrong splits, 13 wrong names on
correct splits and 81 refusals. RMS-first had four, seven, 23 and
76. Component 226 alone supplied 34 choices across three seconds.

| February 2005 | Seconds supported | Any joint exact | Any RMS exact |
|---|---:|---:|---:|
|2|1|1|1|
|3|8|1|1|
|7|3|1|0|
|17|1|0|0|

Seven other seconds had 112 quartets but lacked one or both earlier
labels. The three January 23 seconds had no prior labels at all.
On the four February 1 seconds with 5130 unavailable, joint naming
issued false assignments on at least one choice in three seconds and
RMS-first in two. None of the 222 admissible quartets lacked real
audio samples. The same recordings recur across prior tests, and
catalogue labels do not establish physical identity.

## Method and replay

Use [#2296](https://github.com/alitsvin/whales2human/blob/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namedaypool.md)
clean hits from exactly two original names. Enumerate every combination
of two distinct hits of each name among the frozen 13 peaks. Give
the algorithm only height-ordered real cuts and the entire earlier
catalogue, with no supplied names or grouping. Keep the two rules of
[#2299](https://github.com/alitsvin/whales2human/blob/810dab587807a9b5a89d00f16a27b741ff3a1be1/experiments/id-namepipeline.md),
including tied refusals. A separate enumeration of all four-element
subsets and their label counts reproduced the admissible rank sets.
Use Python 3.11+, NumPy 2.3.5 and S07 mono WAV files 1–362.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
for table in id-namedaypool-peaks id-namedaypool-decisions
do
  curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/$table.csv" -o "$tmp/$table.csv"
done
python3 -IB experiments/id_nameceiling.py ../inputs "$tmp/anchors.csv" "$tmp"
git diff --exit-code -- experiments/id-nameceiling-*.csv
```

## Why did five earlier successes disappear?

A [separate trace](id-nameattrition.md) held the four original
annotations fixed instead of searching for another quartet. All six
previously correct joint assignments survived local recentering.
Only one of those six had all four marks represented in the detected
list. Of 25 missing marks across the 20 original examples, 24 lost
their nearby peaks during the 10 ms exclusion step. Extending the
list alone restored no complete quartet. The annotations guided
recentering and unmatched signals may still be real clicks.
