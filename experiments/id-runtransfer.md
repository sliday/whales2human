# Disjoint review keeps all 26 recovered March episodes but ties after one omission

The [planned transfer](id-runtransfer-plan.md) **fails the strict
comparison**. In [#2199](https://github.com/DenisSergeevitch/whales2human/pull/2199),
disjoint alerts covered 52 Remote episodes against 36 at matched file
quotas. On March S07 the advantage over segment quotas shrinks to one
episode and disappears without cluster 0.

## Published forward 10 ms search

| Selection | Alerts | Exact windows | Nonmatches | Episodes / 45 |
|---|---:|---:|---:|---:|
| All | 235 | 56 | 179 | 26 |
| Disjoint | 111 | 30 | 81 | 26 |
| Top scores per segment | 111 | 28 | 83 | 25 |
| Top scores globally | 111 | 33 | 78 | 19 |

Disjoint review removes 124 alerts without losing any recovered
primary episode. It exchanges just 19 choices across 19 segments
relative to the segment control. Without cluster 0 each covers 12
episodes on 87 alerts versus ten globally. The gain over global ranking
ranges from two to eight across all six cluster exclusions. Cluster 4
has no targets or alerts. Cluster 1 consumes 25 disjoint slots without
recovering any of its four target episodes.

Uniform review at those same per-segment quotas expects 23.815 episodes
versus 17.970 at the global budget. Much of the contrast with a global
score list is already present in the budget allocation. For each
episode with K hitting alerts in a pool of N and quota q, sum
1 − C(N−K,q)/C(N,q) over episodes. Each target belongs to one segment.
This expectation needs no independence between targets. It is not a
significance test. An independent hypergeometric recount reproduced
both figures.

## Unit and dependence

The [#1508 suppression study](id-transfer-suppression.md) found 62 of
116 annotated positives reachable in the forward search. Connect
eligible windows with at least one shared mark from the same unordered
S19A row pair within a segment before detection matching. This gives
45 episodes in 44 segments. Requiring two shared marks gives 47
targets and the same 26/25/19 comparison. Three shared marks gives
80 targets with 30/28/25 recovered, versus 39 without capping.
Collapsing each segment and pair gives the original 45. Unthinned
and reverse searches each reached just ten positive windows. The
corresponding disjoint, segment and global counts were 5/4/2 on
139 slots and 5/5/3 on 106 slots, descriptive only.

Use all 14 Remote groups for peak training and S04 for classification.
Reproduce the original .80 TLS alert gate, exact assignment and
one-to-one alignment within 2 ms. Descend by winning score, then
segment and earlier filtered peak index. Skip any four-peak window
sharing a peak with an accepted one. Rerank survivors at the remaining
quota after excluding each cluster. No refitting. Group-only rows
use that group's budget. All [results](id-runtransfer-results.txt)
repeat the random expectations at the disjoint budget in each subset.

These 218 stereo crops come from **one day** (2 March 2015, sw061b).
Their S19A clocks and PCM overlaps yield 148 search segments with
310.26 seconds of selected audio. Recording boundaries already favor
annotated events. These are row assignments, with no verified caller
identity. Previous inspection of the same search settings and counts
limits the evidence for transfer. The [target table](id-runtransfer-targets.csv)
indexes annotation starts and the [alert table](id-runtransfer-alerts.csv)
indexes filtered peak starts, both zero-based. Join target to index
only for exact matches. The file_rank field denotes segment quotas.

## Replay

Credit DSWP and Paradise et al. [S07](../SOURCES.md#s07-wham-clips),
Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), Project
CETI, DSWP and University of Haifa annotators shared by Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings) and
[S62R](../SOURCES.md#s62r-remote-codas). Use the [#1508 inputs](id-transfer.md#replay-and-run-log)
under ../inputs. All scripts and manifests are in this checkout.
Python 3.11, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_runtransfer.py ../inputs > ../runtransfer.txt
cmp ../runtransfer.txt experiments/id-runtransfer-results.txt
git diff --exit-code -- experiments/id-runtransfer-*.csv
```
