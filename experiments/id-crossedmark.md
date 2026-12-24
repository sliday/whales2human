# A displaced pulse mostly costs correct answers through abstention

In [the planned stress test](id-crossedmark-plan.md), replacing one query
pulse by another row's pulse led to **zero direct switches from correct to
wrong** in 4,188 initially correct single-exclusion variants (30 clips).
It led to 1,015 refusals versus 261 when deleting the same measurement.
The more specific effect of issuing the donor's catalogue label appeared
mainly when the recipient's label had been removed from training.

## New donor-label decisions

Keep only a distinct enrolled donor whose label was not issued originally.
The unmodified rate is zero by construction. The primary panel used
[#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
block_base at .80 after holding one date out and excluding one name.
Each row averages variants within clip and mask, masks within clip,
clips within day, then days equally. Raw counts therefore do not yield
the percentages below.

| Panel | Variants / clips / days | Delete | Replace | Difference (pp) |
|---|---:|---:|---:|---:|
| Primary | 6,246 / 75 / 4 | 57 (0.606%) | 262 (1.826%) | +1.220 |
| Recipient enrolled | 3,878 / 70 / 2 | 5 (0.026%) | 6 (0.031%) | +0.005 |
| Recipient excluded | 2,368 / 71 / 4 | 52 (1.750%) | 256 (5.427%) | +3.676 |
| Equal-clip fit | 6,246 / 75 / 4 | 47 (0.486%) | 257 (1.738%) | +1.252 |
| Exclude both 5560 and 5561, block fit | 881 / 18 / 3 | 0 | 0 | 0 |
| Past dates only, natural gallery | 1,204 / 54 / 5 | 7 (0.121%) | 8 (0.180%) | +0.059 |

The primary contrast passes the planned directional screen. January 23
contributed +2.822 pp, February 3 +2.059 pp and February 7 and 17 zero
(only four and one eligible clips respectively). Omitting a date leaves
+0.686 to +1.627 pp. Removing both productive dates leaves no change.
New donor answers came from 15 clips after replacement and six after
deletion. The chronological contrast disappears without February 3.
Only 5130 was naturally absent on February 1, and no new donor issue
appeared that day. These checks do not support generalizing the
single-mask increase to future unknown callers.

## All substitutions, primary fit

| Outcome | Original | Delete | Replace |
|---|---:|---:|---:|
| Enrolled correct, 78 clips | 50.501% | 47.705% | 45.637% |
| Enrolled wrong | 0.294% | 0.155% | 0.074% |
| Excluded false issue, 78 clips | 14.052% | 15.482% | 15.818% |
| Refusal given initially correct | 0 | 13.728% | 19.720% |
| Same, different labels only | 0 | 17.160% | 28.647% |

The connected recording clock identified possible donors before looking
at names. Both windows were unique, nonconstant and isolated among
annotated windows. Of 231 clips on nine dates, 104 had options, 92 on
just three dates. The 3,900 ordered substitutions include 3,046 across
different names. Single-exclusion folds cover five dates with options,
including February 18 with only same-label donors. Full counts and
transition tables are in [results](id-crossedmark-results.txt).
[Decisions](id-crossedmark-decisions.csv) repeat base and deletion per
donor for matched weighting. Empty predictions are refusals. Marks are
one-based, known and available indicate recipient and donor enrolment.

These are deliberately inconsistent measurements with unchanged timing.
The pulse could come from outside the recipient crop. The natural
frequency of such errors is unknown. A catalogue label can depend on
pulse spacing, and neither a different row nor a different label proves
a different caller. Reusing the same marks and masks supplies sensitivity
contrasts, not thousands of independent observations. A future validation
would need independent event attribution and observed assignment errors.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Prepare [#1399 audio](id-pulse.md#replay) in ../inputs/S07. Place
id-pcmfolds-edges.csv from [#2141](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments)
and id-sharedmarks-anchors.csv and id-sharedmarks-decisions.csv from
[#2144](https://github.com/alitsvin/whales2human/tree/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments)
directly in ../inputs. No external scripts required. The implementation
adapts #2141 predict to an explicit query array and checks input digests,
231 original feature vectors, 1,546 held-date decisions and chronological
totals before summarizing.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_crossedmark.py ../inputs > ../crossedmark.txt
cmp ../crossedmark.txt experiments/id-crossedmark-results.txt
git diff --exit-code -- experiments/id-crossedmark-decisions.csv
```
