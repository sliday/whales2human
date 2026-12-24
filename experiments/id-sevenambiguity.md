# A wrong ordered assignment survives deleting any one mark or reference day

[T-2179](https://github.com/DenisSergeevitch/whales2human/pull/2179) · [Plan e3cf8e8de](id-sevenambiguity-plan.md) · [Decisions](id-sevenambiguity-decisions.csv) · [Results and omissions](id-sevenambiguity-results.txt)

**Retire the joint veto.** It keeps only 5/34 and 3/34 correct
assignments on held dates, both below the 20% recall requirement.
Every natural success is a 5560/5561 pair on Jan 23 or Feb 3.
Both rules keep the same wrong answer on Feb 17. On component 304
the reference labels are 5560 and 5561. The assignment is 5703 and
5561, surviving removal of any single query mark and, separately,
any single reference day. Both single masks also produce stable
errors on this component. Stability cannot certify correctness.

## Original attempts

Reproduced [#2173](https://github.com/DenisSergeevitch/whales2human/pull/2173)
on all 948 all-mark trials, including masks, chronological attempts and
oracle groups. Freeze the partition. Each deletion must preserve the
ordered answer under the original 4.41-sample gate. Query perturbations
recompute mean autocorrelation peaks. Gallery perturbations recompute
reference medians. A lost group or assigned name vetoes the answer.

| Held-date rule | S04 exact / issued | S04 one missing / 46 | Remote exact / issued | Remote one missing / 32 |
|---|---:|---:|---:|---:|
| Original | 13/17 | 10 | 7/11 | 7 |
| Two marks per group and two dates per proposed name | 9/10 | 3 | 4/5 | 2 |
| Mark deletion only | 7/10 | 7 | 5/8 | 6 |
| Day deletion only | 9/11 | 5 | 4/6 | 3 |
| Both checks | 5/6 | 2 | 3/4 | 2 |

There are 34 positives and 33 negatives. The two gates pass 23 and
16 positives to naming. Each positive has two single-mask attempts.
No double removal yields an assignment. Perfect supplied partitions
still give just 6/7 correct after the veto and 3/68 single-mask errors.
The simple support check alone retains four more S04 hits and one
more Remote hit at the cost of one additional S04 masked error.

## Same number of decisions

Each enrolled name was separately deleted for every component on a
date. This includes unaffected controls, making a comparison at the
same volume possible. For the 335 dependent held-date trials per
model, 68 hide a positive's name. Match the retained count within each
date and deletion by largest runner-up margin or smallest total distance.
Share boundary ties. Only 9/35 S04 and 6/35 Remote strata retained
some but fewer than all original issues.

| Model | Issued | Rule | Exact | Hidden errors | Other errors |
|---|---:|---|---:|---:|---:|
| S04 | 19 | Stability | 15 | 2 | 2 |
| S04 | 19 | Margin | 15 | 2 | 2 |
| S04 | 19 | Minimum sum | 15 | 0 | 4 |
| Remote | 13 | Stability | 9 | 2 | 2 |
| Remote | 13 | Margin | 9 | 2 | 2 |
| Remote | 13 | Minimum sum | 9 | 0 | 4 |

The margin comparison ties in totals on every date omission, even
though individual choices differ. The minimum sum trades error types.
All retained errors disappear on omitting Feb 17. Matching only global
volume gives the minimum sum 16.5 and 11.6 exact respectively, compared
with 11 and 8 by margin. These comparisons use retrospective budgets.

## Past only

With strictly earlier references, both names were enrolled for 17/34
positives. S04 retains 3/4 correct assignments across the full sample
and Remote 1/2. All correct answers come from supported positives.
There are 2/24 and 2/14 single-mask issues among supported positives
reaching naming. On the extended 199 trials with prospective galleries,
S04 gets 9/13 correct and Remote 3/7, with two hidden errors each.
Within date and deletion, minimum sum keeps the same number correct
with zero hidden errors and four other errors each. These reused
components and catalogue labels cannot establish physical identity.

## Replay

Python 3.11 and NumPy 2.3.5. Supply all 362 mono S07 WAV files under
../inputs/S07 via [#1399](id-pulse.md), S01/S07 by Sharma et al.,
Paradise et al. and DSWP, CC BY 4.0. All inputs are digest checked.
The CSV flags base for original attempts and extended for deletions
applied across the day. Exact is evaluated before the veto. Multiply
by stable or a matched control weight to obtain retained credit.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
mono=$base/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
curl -fsSL "$mono/id-riskmono-support.csv" -o "$tmp/support.csv"
curl -fsSL "$mono/id-riskmono-decisions.csv" -o "$tmp/decisions.csv"
curl -fsSL "$base/30db1d37e4a9c4bad8a2e71b97b005bff5573a6b/experiments/id-sevennames-decisions.csv" -o "$tmp/seven.csv"
python3 -IB experiments/id_sevenambiguity.py ../inputs "$tmp/anchors.csv" "$tmp/support.csv" "$tmp/decisions.csv" "$tmp/seven.csv" | cmp - experiments/id-sevenambiguity-results.txt
git diff --exit-code -- experiments/id-sevenambiguity-decisions.csv
```
