# Same-rhythm support stops at three dates

[Plan](id-blindduration-plan.md) · [Candidate links](id-blindduration-links.csv) · [Counts and maximum matching](id-blindduration-summary.csv)

**Stop before scoring.** Only three of the six [within-date
comparisons](id-blindwithin.md) permit a same-type pair. The
predeclared minimum was four dates. The duration condition removes
eight more possible links without removing another date. Every
surviving comparison uses the 1+1+3 type. No model predictions
were read or rescored.

| Date, 2005 | Pair | Possible | Equal count | Same type | Within 10% | Maximum disjoint |
|---|---|---:|---:|---:|---:|---:|
| Jan 26 | 5703 / 5727 | 8 | 7 | 0 | 0 | 0 |
| Feb 2 | 5130 / 5561 | 10 | 10 | 10 | 8 | 2 |
| Feb 3 | 5560 / 5561 | 42 | 42 | 20 | 14 | 4 |
| Feb 7 | 5560 / 5727 | 7 | 2 | 0 | 0 | 0 |
| Feb 17 | 5560 / 5561 | 33 | 24 | 5 | 5 | 1 |
| Feb 18 | 5703 / 5727 | 25 | 9 | 0 | 0 | 0 |
| Total | | 125 | 94 | 35 | 27 | 7 |

Count links between different single-clip components at each step.
The absolute marked-duration difference must be at most 10% of
the mean. Blank and NOISE exclusions cost no additional links.
Five February 17 links all require the same 5561 clip. Each link
is one possible choice. Even disjoint links share dates and
catalogue labels. The unmatched acoustic advantage cannot resolve
whether rhythm alone explains the within-date comparison.

A further date needs both returning labels in independent mapped
clips sharing type, count and comparable duration. More than one
rhythm and additional dates for pairs outside 5560/5561 would
also reduce dependence on this one contrast.

## Replay

Run blindwithin first and keep the same anchor file. Python 3.11,
NumPy 2.3.5 and SciPy 1.17.1. Maximum bipartite matching and
linear assignment agree on all 30 cells. Inputs are hash checked.

```bash
python3 -IB experiments/id_blindduration.py "$tmp/anchors.csv" experiments/id-blindwithin-support.csv
git diff --exit-code -- experiments/id-blindduration-*.csv
```
