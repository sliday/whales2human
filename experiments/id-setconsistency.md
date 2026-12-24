# Maximizing confidence over ten candidate sets split 18 of 31 single rows

T-2186 · @alitsvin with Codex · [Plan f97518945](id-setconsistency-plan.md) · [Code](id_setconsistency.py) · [Candidates](id-setconsistency-candidates.csv) · [Decisions](id-setconsistency-decisions.csv) · [Dates and omissions](id-setconsistency-results.txt)

**Both models failed.** Using the highest partition confidence among
ten seven-peak sets increased single-row calls from 2/31 to 18/31 for
each frozen model. Both lost all but one previously correct proposal
and gained none. With one correct proposal each, error reached
49/50 and 48/49.

| Selection | Marks / 469 | Complete sets / 67 | Complete doubles / 35 | Correct masks before threshold | Correct / issued | Single splits |
|---|---:|---:|---:|---:|---:|---:|
| First, S04 |304|17|5|5|4/28|2|
| Maximum, S04 |280|1|1|1|1/50|18|
| First, Remote |304|17|5|5|3/23|2|
| Maximum, Remote |282|1|1|1|1/49|18|

Either maximum rule could only add proposals since the first choice
also competed. It could change their contents. At the original issue
counts of 28 and 23, taking the highest maxima globally left one
correct and ten single-row calls for each. Matching each date's
original issue count separately left one correct and four single-row
calls each. The loss of correct proposals persisted under every date
omission. Dropping February 3 left zero correct for either maximum.

| 2005 date | Cases | S04 first → maximum, correct / issued | Remote first → maximum, correct / issued |
|---|---:|---:|---:|
| Jan 23 |26|0/7 → 0/18|0/7 → 0/16|
| Feb 1 |6|1/6 → 0/6|1/6 → 0/6|
| Feb 2 |2|0/1 → 0/2|0/1 → 0/2|
| Feb 3 |13|2/12 → 1/13|1/7 → 1/13|
| Feb 7 |7|0/1 → 0/3|0/1 → 0/4|
| Feb 17 |4|1/1 → 0/1|1/1 → 0/1|
| Feb 18 |9|0/0 → 0/7|0/0 → 0/7|

## Selection and masking

Rebuild [#2183](https://github.com/DenisSergeevitch/whales2human/pull/2183)
height pools of 14 candidates separated by >88 samples. Sort every
seven-subset with >441 samples between picks by the published past
penalty, breaking ties by the earlier last differing pick. Use the
first ten on 65 trials. Two trials had no feasible sets and remain
in every overall denominator. The code checks the first fully matched
rank and the original first choice's positions, masks, credit,
probabilities and decisions. A rank-zero CSV row represents no input.

Maximize each #2167 model independently, preserving the earlier rank
on ties and using unchanged inclusive cutoffs (S04 0.6386461593711293,
Remote 0.7195215232941661). The models learned partition agreement on
given marks. The search gives them additional ways to find well-separated
spectra even when the selected peaks differ from the reference.

Only 11/35 two-row cases had a complete set in the ten choices. This
ceiling was known before scoring. A correct call requires seven
matches within 88 samples, two reference rows and an exact partition
up to label exchange. Remove every complete set in those 11 cases
without replenishment. All 11 retain alternatives. Both models issue
a substitute on 10/11. This diagnostic uses reference timing to
remove candidates. It cannot determine which sounds were real clicks.

## Uniform selection diagnostic

[Plan f31f87803](id-setconsistency-control-plan.md) · [Code](id_setconsistency_control.py) · [Counts](id-setconsistency-control.txt).
Picking uniformly from each available list would yield an expected
4.1 complete sets, 1.5 complete doubles and 279.7 matched marks.
Expected single splits were 10.6 and 10.3, expected correct proposals
1.3 and 1.1. Independent random picks conditional on these lists
have probability 0.05751 of at most one full recovery, by exact
Bernoulli convolution. This is a random-selection comparison only.
The choices share peaks and dates, bounds and count were supplied,
and the reference anchors already depended on acoustic detection.
Nothing here verifies caller identity or estimates the error rate on
arbitrary continuous audio.

## Replay

Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1. Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and
DSWP [S07](../SOURCES.md#s07-wham-clips). Use pinned
[#2183 decisions and control](https://github.com/alitsvin/whales2human/tree/6decb3afc4b042612c31d889598c4f3ab07ba1f4/experiments),
[#2175 files](https://github.com/alitsvin/whales2human/tree/9ed763a6e2335ceb5fbc5f98d492003c69e3ca56/experiments),
[#2172 files](https://github.com/alitsvin/whales2human/tree/9fc34e28d83dadafe42cc740570a792a81a4836a/experiments),
[#2167 table](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv)
and [#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv).

```sh
set -eo pipefail
anchors=../research-id-sharedmarks/experiments/id-sharedmarks-anchors.csv
ref=../research-id-partitionrisk/experiments/id-partitionrisk-decisions.csv
mono=../research-id-riskmono/experiments
seven=../research-id-sevensearch/experiments
pool=../research-id-peakset/experiments
python3 -IB experiments/id_setconsistency.py ../inputs "$ref" "$anchors" "$mono" "$seven" "$pool" | cmp - experiments/id-setconsistency-results.txt
python3 -IB experiments/id_setconsistency_control.py | cmp - experiments/id-setconsistency-control.txt
git diff --exit-code -- 'experiments/id-setconsistency-*.csv'
```
