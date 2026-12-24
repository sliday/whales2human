# A shared monotone veto can retain at most eight of ten correct pairs

Post hoc [plan](id-nameambiguity-plan.md) · [Code](id_nameambiguity.py) · [Unique winners](id-nameambiguity-winners.csv) · [Forced errors per correct answer](id-nameambiguity-forced.csv) · [Bounds and omissions](id-nameambiguity-summary.csv)

The [nameblind](id-nameblind.md) result permits **at most eight
correct intact answers out of 20 trials** under a common monotone
rule rejecting every incorrect assignment after label deletion.
This is a hindsight ceiling on these observations. It gives no
calibrated threshold or guarantee on future queries.

## Two answers force the same six errors

For the fixed unique winner, prefer lower total cost, larger
runner-up gap and lower worst individual absolute distance. Use
samples throughout. A deterministic rule accepting any correct
case must accept every case at least as favorable on all three.
Conversely, take all correct vectors with no dominating deletion
error and accept the union of their more favorable regions, including
the vectors themselves. This attains the ceiling. It also rejected
all five intact errors. Enumerating all 1024 subsets of the ten
correct answers independently gave the same maximum.

On February 3 components 217 and 237, second 1, each correct answer
had cost 5, gap 4 and worst residual 4. Each forces the **same**
six single-removal errors. The eight other correct cases each force
zero. None of the blockers comes from the same component as its
blocked correct answer. No error exactly tied a blocked triple.

| February date | Component, second | Removed group | Cost | Gap | Worst residual |
|---|---|---|---:|---:|---:|
|2|197, 1|first|2|16|2|
|2|200, 1|second|3|16|3|
|7|276, 1|second|4|8|3|
|7|277, 1|first|4|8|2|
|17|304, 1|first|1.5|8|1.5|
|17|304, 1|second|5|5|3|

Forbidding only nine double-removal errors leaves all ten correct
answers possible. Forbidding only the 22 single-removal errors leaves
eight. The 31 combined errors reuse 16 seconds and 15 components,
with 26 distinct confidence triples and 27 distinct unordered query
lag pairs paired with a specific named gallery. Collapsing duplicates
within each outcome class gives ceilings 4/5 by confidence triple and
5/6 by input. Equal triples cannot receive different decisions. The
ten correct observations come from distinct components.

## Recomputing the ceiling within and outside each day

| February date | Correct retained on that day alone | Correct retained after dropping that day |
|---|---:|---:|
|2|2/2|6/8|
|3|7/7|3/3|
|7|1/1|7/9|
|17|0 correct available|8/10|

Every conflict spans dates. These are recalculated sample bounds,
not held-out forecasts. The masks simulate unavailable names on
known examples. True grouping is supplied, and labels can depend
on the acoustics. No conclusions about physical caller identity.

## Replay

Run nameblind first. Python 3.11 standard library only. Recompute
all ordered distinct assignments from the two query lags and saved
reference medians. Verify the input digest, minimum cost and every
unique winner. Tied minima cannot issue. The gap uses the second
cheapest ordered assignment.

```bash
python3 -IB experiments/id_nameambiguity.py experiments/id-nameblind-decisions.csv
git diff --exit-code -- experiments/id-nameambiguity-*.csv
```
