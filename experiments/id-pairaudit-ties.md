# The answer depends on how tied pairs share a priority

[Post hoc plan](id-pairaudit-ties-plan.md) · [Code](id_pairaudit_ties.py) · [Counts and quantiles](id-pairaudit-ties.txt)

The [main comparison](id-pairaudit.md) averaged over ties. Across
20,000 concrete structural lists, **50.275%** beat the fixed uniform
expectation on both damage measures. **97.575%** beat a uniform list
using the same random priorities. Only **32.110%** also left fewer
total errors than that paired list.

| Structural queue strictly better on | Fixed uniform expectation | Paired uniform queue |
|---|---:|---:|
| New wrong names caught | 50.275% | 97.580% |
| Lost hits caught | 98.885% | 99.995% |
| Both | 50.275% | 97.575% |
| Lower final error count | 50.275% | 32.110% |
| All three | 50.275% | 32.110% |

Ties do not count as wins. Against the paired list, 25 orders tied on
new wrong names, none on lost hits and 27 on total errors. No order
tied any fixed expectation.

## Why these comparisons differ

Each draw shuffles the 37 block IDs once. Use that priority for
structural ties in every fold, and alone for the uniform list. Four
folds offer only blocks 197 and 200 at equal structural priority.
Both lists always choose the same one there. This cancels shared
variation in a paired comparison. The exact uniform expectation
averages it away on only one side.

A post hoc check found that in this simulation all 10,055 draws
placing 197 ahead of 200 beat the fixed uniform expectation on new
wrong names and final errors. None of the other 9,945 did. This
explains sensitivity on these known outcomes. It cannot justify a
preferred tie order for unseen data. An independently shuffled
competitor would be another comparison.

The paired structural minus uniform error difference averaged +0.0983
(5th to 95th percentiles −0.2228 to +0.4300). Exact expectations are
22.2015 and 22.1035 total errors respectively. Restoration can undo
incidental improvements. Even with many wins on both damage measures
the net count can be worse. Simulated means for all three quantities
are within 0.006 of their exact expectations.

Only priorities are drawn. A hypothetical exchange is still integrated
uniformly within each fold and restoration is perfect. Percentiles use
nearest ranks. These frequencies describe the chosen coupling of
random orders on a fixed table, without sampling new recordings or
estimating actual annotation uncertainty.

## Replay

Follow [the original setup and credits](id-pairaudit.md#replay).
The script checks hashes of the adjacent queues and summary and of
the original #2208 decisions in ../inputs. Python 3.11 standard library.

```sh
python3 -IB experiments/id_pairaudit_ties.py ../inputs | cmp - experiments/id-pairaudit-ties.txt
```
