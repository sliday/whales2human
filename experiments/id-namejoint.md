# Joint lag assignment tied a level split at eight exact quartets

Local follow-up to [#2296](https://github.com/alitsvin/whales2human/blob/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-nameref.md).
[Plan](id-namejoint-plan.md) · [Code](id_namejoint.py) · [Assignment costs](id-namejoint-decisions.csv) · [Dates, pairs and omissions](id-namejoint-summary.csv)

**The planned advantage failed.** With both names and four positions
supplied, minimizing lag cost over all six balanced assignments got
8/20 completely right. Splitting by RMS and then minimizing lag cost
also got 8/20. Seven successes coincided. Joint alone got 277:1
right and level alone got 226:0 right. Under the original supplied
partition the correct name order was unique on 14/20.

| Inputs | Rule | Exact partition | Wrong partition | Partition tie | Name-only tie | Both names exact | Wrong issued | Refused |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Original 20 | Joint |8|4|8|1|8|3|9|
| Original 20 | Level |14|6|0|8|8|4|8|
| Shared 10 original | Joint |3|2|5|0|3|2|5|
| Shared 10 original | Level |7|3|0|5|3|2|5|
| Shared 10 recentered | Joint |5|1|4|2|3|1|6|
| Shared 10 recentered | Level |7|3|0|4|3|3|4|

A partition is determinate when every minimum selects the same
two groups ignoring orientation. Name-only ties are included in
these determinate groups but require refusal of the assignment.
All issued errors except one used the wrong partition. The exception
was a reversed name order after recentering under the level rule.

| February 2005 | Seconds | Joint exact / wrong / refused | Level exact / wrong / refused | Recentered exact, joint / level |
|---|---:|---:|---:|---:|
|2|2|2 / 0 / 0|2 / 0 / 0|1 / 1 of 1|
|3|14|5 / 2 / 7|6 / 2 / 6|1 / 2 of 5|
|7|3|1 / 1 / 1|0 / 2 / 1|1 / 0 of 3|
|17|1|0 / 0 / 1|0 / 0 / 1|0 / 0 of 1|

Dropping February 3 favored joint 3 to 2 on original inputs.
Dropping February 7 favored level 8 to 7. Other dates left ties.
Only 10 seconds across eight components retained all four chosen
positions within 88 samples in the frozen 13-peak search. The other
ten lack inputs and cannot issue. Even the recentered cases require
annotations to select the four peaks. These are reused catalogue
labels, without physical source verification or a deployment test.

## Method and replay

Use two supplied names and their #2296 strictly earlier reference
medians. Enumerate each way to assign two anonymous marks to the
smaller ID and the rest to the larger. Compare group peaks of mean
absolute normalized autocorrelation at lags 89–220 with reference
medians by summed absolute distance. The comparator groups the two
highest demeaned RMS cuts and the two lowest, leaving two orientations.
Use the same 441-sample cuts for both. In the table a key such as
02 specifies which zero-based input indices receive the smaller ID.
The program verifies source lags and checks every cost under all 24
input permutations. Separately reading the stored minima reproduced
all 60 partition and exact decisions.

Python 3.11+, NumPy 2.3.5 and the original S07 1–362 mono WAV files.
Input hashes are checked.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments
for table in id-nameref-decisions id-namechain-decisions id-namechain-marks
do
  curl -fsSL "$base/$table.csv" -o "$tmp/$table.csv"
done
python3 -IB experiments/id_namejoint.py ../inputs "$tmp"
git diff --exit-code -- experiments/id-namejoint-*.csv
```

## Removing the remaining hints

The [two-by-two comparison](id-namefree.md) retained the four true
mark positions but varied whether names and memberships were given.
Joint search returned six exact quartets, three errors and eleven
refusals when neither was given. Grouping by RMS before naming
returned the same six successes with seven errors.

On [all 257 full seconds](id-namepipeline.md) the four highest peaks
replaced the supplied positions. Only six quartets had two clean
matches per name and only three also had both earlier references.
Joint search issued 69 assignments. Of these, 68 lacked the required
support and one split the marks incorrectly. Neither method produced
an exact quartet. These are selected catalogue crops. Unmatched peaks
may still be genuine clicks.
