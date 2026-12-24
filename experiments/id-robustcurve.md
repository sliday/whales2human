# A median pulse curve helps under substitution but misses the intact-data screen

Replacing the query mean by a pointwise median reduced false issues on
artificially perturbed queries at matched volume. It also **increased
wrong answers to enrolled queries** there. On unchanged data, the
median gave one extra false issue and one fewer hit at matched volume.
It fails the [planned protection test](id-robustcurve-plan.md).

## Intact queries

| Method | Missing false / 190 | Enrolled hits / 393 | Enrolled wrong / 393 | Issued |
|---|---:|---:|---:|---:|
| Mean, .80 | 18 | 139 | 4 | 161 |
| Median, .80 | 19 | 135 | 3 | 157 |
| Mean, matched | 14 | 134 | 3 | 151 |
| Median, matched | 15 | 133 | 3 | 151 |

At the original cutoff, 17 correct answers became refusals, none
became wrong names and 13 new correct answers offset part of that loss.
Seven new wrong names appeared for missing queries and one for enrolled
queries. These transitions count dependent masks, including switches
between wrong names. Nine of 15 folds differed after matching.

## One pulse from another annotated row

Use all 3,322 missing and 8,594 enrolled variants of #2193 block_one.
Each clip and exclusion gets one unit across its variants, giving
78 missing and 184 enrolled units over five dates.

| Method | Missing false | Enrolled hits | Enrolled wrong | Newly issued donor | Issued |
|---|---:|---:|---:|---:|---:|
| Mean, .80 | 11.228 | 44.092 | 0.327 | 5.564 | 55.646 |
| Median, .80 | 9.612 | 51.465 | 0.958 | 1.817 | 62.036 |
| Mean, matched | 9.763 | 43.217 | 0.327 | 4.819 | 53.307 |
| Median, matched | 7.097 | 45.744 | 0.466 | 1.278 | 53.307 |

At matched volume the median reduced missing issues after every
single-date deletion. Removing January 23 shrank the difference
from 2.666 to 0.141 units and reversed the hit advantage (9.1725
mean vs 9.0483 median). Ten of 13 folds differed. A new donor answer
is a distinct donor label absent from that method's intact prediction
at .80. It overlaps the error columns. Each method uses its own
intact reference, so the eligible sets can differ.

Compared with each method's intact decisions on these same clips at
.80, substitutions turned 16.491 mean hits into refusals and zero
into wrong names. For the median those losses were 6.580 and 0.025.
Across all starting decisions the corresponding new wrong answers
for enrolled clips were 0.287 and 0.678 units.

## Method and limits

Take the median across normalized absolute mark curves independently
at each sample lag 89–220, before peak selection and bin maxima.
The #2144 training and reference curves still use means, so a change
in score scale is possible. Hold timing fixed. For the matched
comparison retain the lower issued mass within each date and exclusion
using each method's own highest accepted scores. Split cutoff ties
proportionally. This comparison uses complete batches. The fixed rule
requires a unique top score of at least .80.

[Results by date](id-robustcurve-results.txt) include transitions
and leave-one-date-out checks. [Decisions](id-robustcurve-decisions.csv)
use empty answers for refusals and keep fractions for matched volume.
All 28 fold budgets were checked. Masks and variants reuse recordings,
gallery dates may be in the future, and catalogue labels may depend
on pulse spacing. The experiment cannot measure natural label errors,
independent animal identity or whether a real source changed.

## Does changing the reference representation help?

After seeing the primary outcome, we [crossed training and query pooling](id-matchedcurve.md) under a separate [plan](id-matchedcurve-plan.md). At a common 133 answers on unchanged data, training with medians added four errors for either query representation. Matching the two representations did not repair the loss.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use [#1399 audio](id-pulse.md#replay) in ../inputs/S07. Place
id-pcmfolds-edges.csv from [#2141](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments),
id-sharedmarks-anchors.csv and id-sharedmarks-decisions.csv from
[#2144](https://github.com/alitsvin/whales2human/tree/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments)
and id-crossedmark-decisions.csv from
[#2193](https://github.com/alitsvin/whales2human/tree/6619dd3d35f34ec426b1e8e0a1d41019c152fdcf/experiments)
directly in ../inputs. The local code adapts #2193 extraction and
#2141 fitting, with digest checks and batched predictions.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_robustcurve.py ../inputs > ../robustcurve.txt
cmp ../robustcurve.txt experiments/id-robustcurve-results.txt
git diff --exit-code -- experiments/id-robustcurve-decisions.csv
```
