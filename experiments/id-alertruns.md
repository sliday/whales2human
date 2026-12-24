# Disjoint alerts cover 52 worksheet episodes at a budget that finds 36 by score

The [planned comparison](id-alertruns-plan.md) passes for episode
coverage, with a cost in individual window accuracy. Greedily keeping
high-scoring alerts that share no detected peaks preserves **52 of the
56 episodes** found by all 426 alerts while reducing review to 238
alerts. Ranking by score alone finds 36 episodes at that budget.

| Selection | Alerts | Exact windows | Nonmatches | Distinct episodes / 177 |
|---|---:|---:|---:|---:|
| Original #1480 | 426 | 131 | 295 | 56 |
| Disjoint | 238 | 58 | 180 | 52 |
| Same number per file by score | 238 | 78 | 160 | 36 |
| Top scores across files | 238 | 73 | 165 | 36 |

Against the file control, disjoint selection adds 16 episodes and loses
none. Of 78 hits under that control, 42 revisit an episode already
counted. Disjoint selection spends only six hits on revisits, but
its exact-window precision drops from 32.77% to 24.37%. The limited
benefit is for a reviewer seeking distinct annotated interactions.
It does not improve the underlying detector or identify animals.

## Would a random subset also beat score ranking?

Yes, in expectation. After seeing the primary result we [specified](id-alertruns-uniform-plan.md)
a [uniform sampling check](id_alertruns_uniform.py). For each episode with
m exact alerts among n, the chance of missing all of them in k draws
without replacement is C(n−m,k) / C(n,k). Sum the complementary
probabilities within the file quotas or across the whole pool.

At 238 alerts the expected counts were 43.03 episodes within files
and 43.18 globally, between 36 by ranking and 52 by disjoint selection.
Expected exact windows were 68.28 and 73.19, both above 58. Without
CETI23-203, 77 alerts gave 25 episodes by disjoint selection versus
expectations of 19.15 and 19.45. These are descriptive expectations
on fixed recordings. Replay with `python3 -IB experiments/id_alertruns_uniform.py`.

## Dependence and definition checks

Group CETI23-203 contributes 297 alerts and 104 target episodes.
Without it, disjoint selection recovers 25 of 73 episodes on 77 alerts
versus 15 by file and 16 globally. Omitting each of 14 groups leaves
a gain of 9–16 episodes against either comparator. These are sensitivity
checks on overlapping data and shared training sets.

| Link successive windows of the same row pair | Targets | All | Disjoint | By file | Global |
|---|---:|---:|---:|---:|---:|
| At least one shared mark, primary | 177 | 56 | 52 | 36 | 36 |
| At least two | 183 | 59 | 53 | 37 | 37 |
| At least three | 263 | 75 | 56 | 43 | 44 |
| Collapse entire file and pair | 176 | 56 | 52 | 36 | 36 |

Even under the three-mark rule each group omission leaves a positive
gain, at least seven versus file quotas and four versus global ranking.
Under that definition five episodes recovered by file ranking are
lost. The primary target nearly coincides with [#1486](id-window.md)'s
distinct row pairs. This test changes which existing predictions are
reviewed, without retraining. A separate collection is needed to test
whether the savings transfer.

## What counts as an episode?

Follow the [frozen plan](id-alertruns-plan.md). An episode connects
positive four-mark windows from the same unordered worksheet row pair
in the same file whenever their original mark indices overlap. There
are 177 components, 48 of them single windows. A hit requires an exact
partition on four consecutive worksheet marks after the original
one-to-one alignment within 2 ms. Only the first hit per episode adds
coverage. Unmatched predictions still occupy review slots. They may
include unlisted events.

The rule processes the 426 original predictions in descending TLS
winning score, breaking ties by file and then start. Keep a window if
none of its four filtered peak indices in that file has been used.
No labels enter this step. File ranking uses exactly that many top
scores in each file without the overlap restriction. Global ranking
uses the pooled count. Group exclusions retain the original fits and
rerank surviving predictions at the surviving budget. Group-only rows
also rerank within the indicated group. See [all results](id-alertruns-results.txt).

The [targets](id-alertruns-targets.csv) use zero-based worksheet
**mark** starts after deduplication. The [alerts](id-alertruns-alerts.csv)
use zero-based filtered **peak** starts. Join target to index for
exact hits only. Empty target denotes no exact match. Each gap column
identifies an episode by the index of its first eligible window.

## Replay

Credit Project CETI, DSWP and University of Haifa annotators, shared by
Gubnitsky et al., [S62R](../SOURCES.md#s62r-remote-codas) and
[S04](../SOURCES.md#s04-may-recordings). Follow the [#1480 replay](id-clutter.md#replay)
with Remote and S04 under ../inputs. Use Python 3.11, NumPy 2.3.5,
SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2. The local script
checks its #1472 and #1477 code pins and verifies every TLS prediction
against the original classifier. The event filter holds out each Remote
group in turn. S04 supplies the four-mark training windows. Detection
uses whole files and recordings were examined in previous studies.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_alertruns.py ../inputs > ../alertruns.txt
cmp ../alertruns.txt experiments/id-alertruns-results.txt
git diff --exit-code -- experiments/id-alertruns-*.csv
```
