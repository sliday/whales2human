# The cost of losing an assigned pulse did not reliably flag bad matches

[Plan](id-edgecost-plan.md) · [Trial totals](id-edgecost-trials.csv)
· [All dates and omissions](id-edgecost-results.csv)

Ranking by the increase in total assignment cost after forbidding
one chosen pair passed the intact criterion on the four interior
dates only. **It failed rejection on both panels.** These are timing
correspondences on previously studied recordings. The cost increase
measures dependence on an assignment, without verified source labels.

## Fixed call budget

Start with [#2228](https://github.com/DenisSergeevitch/whales2human/pull/2228)
minimum squared spectral distance assignments. For each assigned edge
solve again without it at the same cardinality. Retain the k edges
with greatest cost increase from the original solution. Compare
ranking those edges by lowest distance or largest margin (best other
B cost minus assigned cost for that A). Also compare #2228's direct
partial assignment of size k and the k reciprocal first choices that
set the budget. No threshold was fitted.

For intact blocks the budget was 278 calls on 793 transfer queries
and 913 on 2,705 interior queries. Percentages average trial precision
equally by block, file and date. Parentheses are total correct calls.
Fractional counts average ties at the cutoff after rounding scores
to eight decimals. The exclusion method tied in 19/77 and 63/230
blocks. Several edges can be replaced by the same reassignment.

| Method | Transfer | Interior |
|---|---:|---:|
| Exclusion cost | 36.45% (97.75) | 29.74% (269.08) |
| Distance | 36.59% (100) | 23.90% (201) |
| Margin | 39.88% (111) | 25.60% (222) |
| Direct partial | 28.93% (86) | 22.26% (189) |
| Reciprocal | 29.61% (91) | 23.44% (203) |

Relative to distance the exclusion method gained 61.17 correct
choices and lost 63.42 on transfer, gaining 176.50 and losing 108.42
on interior. Interior retained its advantage over every comparator
on each date omission. Transfer lost to margin on each omission.

| Date in 2019 | Exclusion % | Distance % | Margin % |
|---|---:|---:|---:|
| Oct 28 | 43.67 | 41.60 | 52.11 |
| Oct 29 | 56.25 | 51.39 | 50.00 |
| Oct 30 | 33.58 | 22.97 | 27.69 |
| Oct 31 | 15.14 | 41.67 | 31.11 |
| Nov 2 | 34.20 | 27.55 | 40.84 |
| Nov 5 | 35.83 | 34.35 | 37.50 |
| Interior Nov 1 | 29.43 | 27.23 | 24.78 |
| Interior Nov 4 | 32.71 | 24.77 | 29.87 |
| Interior Nov 6 | 30.51 | 25.37 | 31.02 |
| Interior Nov 11 | 26.33 | 18.24 | 16.73 |

## One B removed at a time

All A queries remain. Reoptimization may leave a different A free.
The experiment imposes a known imbalance, which real peak streams
need not have. Recovery counts correct choices among represented
queries. False calls are assignments on the sole missing query.
Average trials within each block before weighting as above. Masks
are dependent. The budgets were 3,126 and 12,022 calls.

| Method | Transfer recovery | Transfer false | Interior recovery | Interior false |
|---|---:|---:|---:|---:|
| Exclusion cost | 15.28% | 35.31% | 11.27% | 35.22% |
| Distance | 15.88% | 33.08% | 10.14% | 32.90% |
| Margin | 16.43% | 34.91% | 10.51% | 33.86% |
| Direct partial | 13.63% | 32.33% | 9.55% | 32.14% |
| Reciprocal | 14.05% | 32.70% | 9.89% | 31.72% |

Expected missing calls for exclusion totaled 251.02/793 and
866.13/2,705, with cutoff ties in 176 and 621 trials. Compared
with distance it gained 567.48 correct represented calls and lost
649.90 on transfer, gaining 1,995.92 and losing 1,240.52 on interior.
Three additional two-peak interior blocks had no local row alternative
after removal. Reoptimization was still feasible, with three missing
calls in six masked trials. These blocks are reported separately.

## Replay

Credit [UNH and JASCO ADEON](https://doi.org/10.25921/0ysj-0c90),
[Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2)
and #2216 and #2228. From the repository root with Python 3.11,
NumPy 2.3.5 and SciPy 1.17.1, recompute summaries without audio.

```sh
python3 -IB experiments/id_edgecost.py --replay
git diff --exit-code -- experiments/id-edgecost-results.csv
```

For full scoring obtain #2228's
[input](https://github.com/alitsvin/whales2human/blob/9b150aef23c3adafb6f481fe8fbb8f28436897cf/experiments/id-pulseassign-input.csv)
and [decisions](https://github.com/alitsvin/whales2human/blob/9b150aef23c3adafb6f481fe8fbb8f28436897cf/experiments/id-pulseassign-decisions.csv)
in ../inputs/paired2228. Both digests are checked. Follow the
[pinned extraction instructions](https://github.com/alitsvin/whales2human/blob/9b150aef23c3adafb6f481fe8fbb8f28436897cf/experiments/id-pulseassign.md#reproduction)
to create ../cache2228 using the stated source FLACs, then run

```sh
python3 -IB experiments/id_edgecost.py ../inputs/paired2228 ../cache2228
```

The two caches used in #2228 reproduced identical output. All 689
individual edge prohibitions for blocks of size ≤5 matched exhaustive
permutation minima. Trial fields gained and lost compare exclusion
with distance. Missing −1 denotes an intact trial.
