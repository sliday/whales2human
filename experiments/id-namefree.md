# Removing both hints recovered six of twenty supplied quartets

Post hoc [plan](id-namefree-plan.md) · [Code](id_namefree.py) · [Decisions](id-namefree-decisions.csv) · [Breakdowns and omissions](id-namefree-summary.csv)

**Joint search did not improve exact recovery over an RMS split.**
Both rules solved the same six seconds. Joint search issued four
fewer wrong assignments and four more refusals. Even here the four
true mark locations, existence of two distinct names and two marks
per name are supplied. This is a retrospective catalogue comparison.

## Assistance removed one step at a time

All cells count a tied assignment as a refusal. Each entry is
**exact / wrong / refused**. The second panel uses only the ten
namechain seconds on which four corresponding peaks were recovered,
at the recovered centers. The other ten lacked inputs.

| Partition | Candidate names | Original 20 | Recentered 10 |
|---|---|---:|---:|
| Supplied | True pair |14 / 0 / 6|6 / 1 / 3|
| Supplied | All earlier |10 / 5 / 5|2 / 5 / 3|
| Joint | True pair |8 / 3 / 9|3 / 1 / 6|
| Joint | All earlier |6 / 3 / 11|1 / 1 / 8|
| RMS | True pair |8 / 4 / 8|3 / 3 / 4|
| RMS | All earlier |6 / 7 / 7|1 / 5 / 4|

Without either hint, on the same ten before recentering joint
search had 1 / 2 / 7 and RMS 1 / 5 / 4. Only eight components
support this paired comparison. Selection of corresponding peaks
still uses the annotations.

Joint search on the original intact cases determined six correct
partitions and five wrong partitions, leaving nine partition ties.
All three wrong issues split the marks incorrectly. Two of those
still found the unordered pair of names. RMS grouped 14 correctly
and six incorrectly. Of seven wrong issues, three used an incorrect
partition and four misnamed a correct one.

## Deleting reference labels

Any assignment after a deletion is wrong. Remaining trials abstained.
First and second refer to the first mark of the true groups as in
[#2297](https://github.com/alitsvin/whales2human/blob/5e17ff217a6cc90cbe95e9b33d4283aaab3114e1/experiments/id-nameblind.md).

| Inputs | Rule | Single deletion false / trials | Both deleted false / trials |
|---|---|---:|---:|
| Original | Joint |18 / 40|5 / 20|
| Original | RMS |20 / 40|8 / 20|
| Recentered | Joint |7 / 20|3 / 10|
| Recentered | RMS |12 / 20|6 / 10|

On original positions first vs second removals gave 10 vs 8 wrong
joint and 9 vs 11 wrong RMS assignments. On the intact gallery both
rules recovered two 5130/5561 cases on February 2, four of fourteen
5560/5561 and zero of four 5560/5727. The latter two pairs together
account for four successes on February 3 and none on February 7 or
17. Removing any query day left exact counts tied. Artificial masks
reuse recordings and groups. No caller identity is established.

## Method and replay

For each of three balanced partitions compute the two #1399 lag
peaks and minimize summed absolute distance over ordered distinct
earlier names, jointly across partitions. This gives 60 assignments
with five labels, 36 with four and 18 with three. Require one unique
minimum. RMS uses only the partition from [namejoint](id-namejoint.md).
The script verifies #2296 and #2297 inputs, earlier controls and all
24 orders of the anonymous cuts. Python 3.11+, NumPy 2.3.5 and
S07 audio 1–362. Run namejoint first. The first three CSVs are the
same source tables used there.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
for table in id-nameref-decisions id-namechain-decisions id-namechain-marks
do
  curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/$table.csv" -o "$tmp/$table.csv"
done
curl -fsSL "$base/5e17ff217a6cc90cbe95e9b33d4283aaab3114e1/experiments/id-nameblind-decisions.csv" -o "$tmp/blind.csv"
python3 -IB experiments/id_namefree.py ../inputs "$tmp" "$tmp/blind.csv" experiments/id-namejoint-decisions.csv
git diff --exit-code -- experiments/id-namefree-*.csv
```
