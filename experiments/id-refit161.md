# Removing positive pairs reproduced all 53 losses where 5703 lost its second date

T-2207 supplement · [Post hoc plan f30a06480](id-refit161-plan.md) · [Code](id_refit161.py) · [Decisions](id-refit161-decisions.csv) · [Each fold](id-refit161-results.txt)

**The training pairs account for much of the observed sensitivity.**
In four held-date exclusions, removing component 161 left no positive
cross-date training pairs for 5703. Removing only those positive
pairs while keeping the whole gallery and all negative pairs reproduced
every one of the 53 lost hits. It also lost seven additional hits.
Removing 161 only from the gallery with the fitted model frozen lost
three. The full deletion and the positive-only intervention gave
identical decisions on 254 of 262 queries in these folds.

## Where the last pairs disappeared

The only 5703 clip on January 26 formed one cross-date pair with
each remaining clip of 5703 in the folds below. Counts refer to raw
pairs before component weighting. A held-out date can recur with
different omitted labels.

| Held date | Omitted label | Positive pairs before → after | Baseline hits | Hits lost, full / gallery only / positive only |
|---|---|---:|---:|---:|
| Jan 23 |5560|27 → 0|34|5 / 0 / 10|
| Jan 23 |5561|27 → 0|35|4 / 0 / 6|
| Jan 23 |5727|27 → 0|19|18 / 1 / 18|
| Feb 18 |5727|21 → 0|27|26 / 2 / 26|

In these four folds, full deletion gained eight new hits and
positive-only deletion gained seven. Both raised missing issues from
6 to 15 of 58 and wrong known names from zero to three of 204.
On January 23, removal left 27 examples from February 18. On
February 18, it left 21 from January 23. Having many clips
from one date did not supply the required same-label pairs.

## Other seven folds

All three 5703 dates were originally available, so removing 161
left 567 of 615 pairs. Full deletion lost one hit and gained none.
Removing all 615 positive pairs lost two different hits and gained
four. Removing just the 48 positives touching 161 lost two hits,
including the original loss, and gained none. These interventions
are different when two supporting dates remain.

| All eleven folds | Hits / 326 | Known wrong | Missing named / 133 | Lost / gained hits | Shared losses with full deletion |
|---|---:|---:|---:|---:|---:|
| Intact |136|4|16|0 / 0|0|
| Gallery only |134|4|14|3 / 1|3|
| Full deletion |90|6|24|54 / 8|54|
| Drop all 5703 positives |85|8|29|62 / 11|53|
| Drop positives touching 161 |81|7|26|62 / 7|54|

The [main analysis](id-blockinfluence.md) identified 161 before
this check. This comparison selected a large observed effect.
Repeated masks share clips. The pair interventions retain the
original fit-size normalization and rebalance remaining positive
cells, recomputing standardization. The resulting changes can mix
loss of positive evidence, redistributed weight and rescaling.
The experiment does not isolate a unique acoustic cause or certify
identity. No deletion policy follows from it.

## Replay

Use the [main environment, credits and inputs](id-blockinfluence.md#design-and-replay).
The optional second argument is the experiments directory containing
the original baseline, support and changes tables. The script checks
all three hashes and reproduces all three original decision columns.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_refit161.py ../inputs | cmp - experiments/id-refit161-results.txt
git diff --exit-code -- experiments/id-refit161-decisions.csv
```
