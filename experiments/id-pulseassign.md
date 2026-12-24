# Joint assignment helps complete pulse sets but rarely locates a missing partner

[Plan](id-pulseassign-plan.md) · [Input](id-pulseassign-input.csv)
· [Decisions](id-pulseassign-decisions.csv) · [All date omissions](id-pulseassign-results.csv)

**Full assignment met the ranking criterion on both panels. Rejection
failed on both.** Matching each peak at most once improved recovery
by 6.24 and 4.78 percentage points on complete sets. When one expected
partner was removed, the method usually left a different query
unanswered. These are agreements with automatic timing links, without
verified source or identity labels.

## Complete sets

Use #2216's exact timing-matched peak sets. Each A query has one
reference B candidate in its own block by construction. The independent
rule chooses nearest 12-band spectrum. The joint rule minimizes total
squared spectral distance using every B once. Neither sees time or
original order. Mean recovery weights queries equally in each block,
then blocks per file, files per day and days equally.

| Panel | Queries | Uniform | Independent | Joint | Gained / lost |
|---|---:|---:|---:|---:|---:|
| Transfer, 77 blocks | 793 | 13.16% | 26.79% | 33.03% | 129 / 76 |
| Interior, 233 blocks | 2,711 | 12.02% | 20.38% | 25.16% | 386 / 222 |

Raw agreement rose from 201 to 254 and 478 to 642. Independent
choice produced 376 and 1,375 assignments beyond the first use of
each chosen B. Removing collisions can help but also displaces correct
choices. Every date omission retained the gain (4.57–7.60 points
transfer and 4.30–5.82 interior). Excluding three size-two blocks
affected only interior, with 20.07% independent vs 24.90% joint.

| 2019 date | Independent | Joint |
|---|---:|---:|
| Oct 28 | 34.66% | 40.95% |
| Oct 29 | 27.55% | 42.13% |
| Oct 30 | 18.28% | 26.58% |
| Oct 31 | 25.41% | 24.84% |
| Nov 2 | 29.91% | 31.81% |
| Nov 5 | 24.94% | 31.85% |
| Interior Nov 1 | 21.70% | 23.38% |
| Interior Nov 4 | 21.75% | 27.96% |
| Interior Nov 6 | 22.30% | 28.19% |
| Interior Nov 11 | 15.75% | 21.09% |

## Remove every B once, keep all A

Average masked trials within each original block. With n−1 calls
both methods know the true missing count. Independent choice drops
the row with highest nearest cost. Joint assignment leaves one A free.
At lower budget k equals the number of reciprocal nearest choices per
trial. Independent keeps k smallest row minima. Partial joint minimizes
total cost for exactly k distinct pairs. Recovery is correct calls
divided by n−1 represented queries. Missing is the fraction of trials
issuing an answer on the one query without its partner. Counts are raw,
percentages balanced as above.

| Panel | Rule | Calls | Correct | Recovery | Missing calls | Missing |
|---|---|---:|---:|---:|---:|---:|
| Transfer | Independent | 9,040 | 2,131 | 26.92% | 699/793 | 83.90% |
| | Joint | 9,040 | 2,776 | 32.38% | 682/793 | 82.05% |
| | Independent k | 3,126 | 815 | 11.98% | 237/793 | 33.14% |
| | Joint k | 3,126 | 914 | 13.63% | 233/793 | 32.33% |
| | Reciprocal | 3,126 | 987 | 14.05% | 228/793 | 32.70% |
| Interior | Independent | 35,136 | 5,675 | 21.01% | 2,442/2,711 | 86.19% |
| | Joint | 35,136 | 7,524 | 24.74% | 2,419/2,711 | 85.71% |
| | Independent k | 12,028 | 2,119 | 9.41% | 832/2,711 | 33.21% |
| | Joint k | 12,028 | 2,338 | 10.26% | 807/2,711 | 32.25% |
| | Reciprocal | 12,028 | 2,542 | 10.60% | 813/2,711 | 31.82% |

The full joint rule located the missing query in 17.95% and 14.29%
of balanced trials against uniform 13.16% and 12.02%. At budget k,
joint recovery trailed reciprocal on both panels. On complete sets
with the same budget rule, raw correct counts for independent,
joint and reciprocal were 74, 86 and 91 of 278 calls on transfer and
175, 191 and 205 of 918 on interior. Masked trials reuse peaks and
are dependent. Real peak streams need not have balanced candidate
counts, single omissions or unique counterparts.

## Reproduction

Use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1. From repository root
recompute the summary with no audio.

```sh
python3 -IB experiments/id_pulseassign.py --replay
git diff --exit-code -- experiments/id-pulseassign-results.csv
```

The decisions use zero-based input order within stamp and block.
Missing −1 is intact. Each vector gives original B indices in A order
with −1 for rejection. The solver receives spectral lexicographic
order on each side. Tied counts trials with a tied nearest cost on
either side. There were none. Simultaneous reversal of both inputs
preserved all decisions. Exhaustive search verified all 426 joint
and partial costs for n≤5. Gains and losses compare with independent
choice at the same budget. Uniform reports 1/n, a reference for
intact forced choice and for leaving the correct query unanswered
at n−1 calls.

Credit [UNH and JASCO ADEON](https://doi.org/10.25921/0ysj-0c90),
[Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2),
the #1060 listener, #1600, #1615, #1622 and #1631. To rebuild with
soundfile 0.13.1 supply both FLACs for each input stamp from the
[main](id-twoarrays.csv) and [interior](id-lagtag-interior.csv)
manifests in ../inputs/dual-audio and ../inputs/dual-interior,
respectively. Archive paths use bucket and path(name) from
[the fetch helper](id_twoarrays_fetch.py). The first command checks
file digests and builds sparse channel 2 cache files. The second
also works with #2219's cache. Two separately built caches reproduced
the same decisions and summaries.

```sh
python3 -IB experiments/id_pulseassign.py --prepare ../inputs ../cache2228
python3 -IB experiments/id_pulseassign.py ../cache2228
```

To audit input extraction place the
[original](https://github.com/alitsvin/whales2human/blob/b3f9953079fab0594a0899737a50ddd6808a7261/experiments/id-crosspulse-pairs.csv)
and [interior](https://github.com/alitsvin/whales2human/blob/b3f9953079fab0594a0899737a50ddd6808a7261/experiments/id-crosspulse-interior-pairs.csv)
#2216 tables in ../inputs/paired2216 and run
`python3 -IB experiments/id_pulseassign.py --import ../inputs/paired2216`.
Both SHA-256 values are checked. Every intact independent choice
reproduced the recorded top-one credit.
