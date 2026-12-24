# Restoring scales and training mass leaves most crossings in place

[Post hoc plan 8ad49485a](id-competitionload-scale-plan.md) after the [main result](id-competitionload.md).
For every refit keep the same purged gallery, retained training differences,
pair balance and .80 threshold. Scale uses intact weighted training means
and SDs for fit and prediction. Mass additionally multiplies every retained
weight by original / retained clip count, restoring total weight at fixed
C=1. The original transformations and count use deleted data. These are
diagnostics only. Changing scales also changes the effective L2 penalty
per feature. This sequence cannot isolate independent causes.

Restrict to deletions that leave the intact first choice in the roster.
Count wrong calls following a hold by the frozen verifier with the same
purged gallery (327 holds among 488 natural trials, 669 among 837 masked).
Same means the top name also stayed fixed relative to that verifier.
Persist and added split those same-leader events by membership in the
original refit's same-leader event set.

|Panel|Fit|New wrong|Same|Distinct clips in same|Persist|Added|Hits|Wrong enrolled|Wrong hidden|Wrong naturally absent|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Natural|Refit|18|10|10|10|0|134|18|–|23|
|Natural|Scale|11|5|5|5|0|133|11|–|19|
|Natural|Mass|17|8|8|7|1|139|16|–|20|
|Masked|Refit|74|64|49|64|0|174|10|87|17|
|Masked|Scale|63|53|43|45|8|151|11|78|15|
|Masked|Mass|75|64|52|49|15|168|11|93|15|

The last four columns cover all trials. Natural contains 452 enrolled and
36 absent trials. Masked contains 434 enrolled, 379 hidden and 24 naturally
absent trials. Both reuse the same 144 clips. Against the intact gallery
instead, same-leader crossings are 11 → 6 → 10 and 63 → 53 → 64.

Four of the five fewer natural same-leader events under scale occur on
February 1. Dropping that day leaves 3 → 2 → 3. Masked mass ties refit
overall, but removing February 1 leaves 55 vs 58 (refit vs mass) and
removing February 18 leaves 58 vs 54. On the masked panel the scale-only
reduction also costs 23 net hits. The result supports sensitivity to
normalization, with no stable remedy here.

## Replay

Follow the [main replay](id-competitionload.md#replay) first.
The [script](id_competitionload_scale.py) checks all 1,589 ordinary
refit top scores and calls. See [trials](id-competitionload-scale-decisions.csv)
and [summaries](id-competitionload-scale-summary.csv) for each date and
omission, including the separate removed-winner subset.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_competitionload_scale.py ../inputs | cmp - experiments/id-competitionload-scale-results.txt
git diff --exit-code -- 'experiments/id-competitionload-*.csv'
```
