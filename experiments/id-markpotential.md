# Seven additional historical blocks could cover all 132 enrolled queries

[Plan](id-markpotential-plan.md) · [Every date and label](id-markpotential-cells.csv) · [Earliest required histories](id-markpotential-panels.csv) · [Panel totals](id-markpotential-summary.csv)

This is a **minimum acquisition bound** for two available earlier
dates after removing any single PCM component. Each new block must
be independently sourced, correctly labelled and usable. Meeting
the bound says nothing about whether daily scores will pass .80.
[Markdays](id-markdays.md)
showed how scores can change even when both dates remain.

## Enrolled queries

Currently 104/132 have two earlier dates and 77 retain two after
any one block loss. One extra date per label with a single new
block raises the latter ceiling to 104. With two separate new blocks
on that date it rises to 132, or 128 if we exclude every original
component containing multiple labels. Requiring a unique optimal
detection set in addition has no further effect on these totals.

| Label | First enrolled test | Ordinary history additions | Also exclude mixed PCM and tied detector sets |
|---|---|---|---|
| 5560 | Feb 1 | Two blocks on one date | Same |
| 5561 | Feb 2 | Two blocks on one date | Same |
| 5130 | Feb 2 | Two blocks on one date | One block on each of two dates |
| 5727 | Feb 3 | None | None |
| 5703 | Feb 18 | One block on one date | Same |

These seven blocks require four label-date sessions in the full
history and five under both exclusions. In the optimistic case a
single calendar day could cover four separate labels, using distinct
recordings. Under both exclusions two calendar days are necessary.
For 5130 only one uncontested block remains from Feb 1. Adding a
second independent Feb 1 block from an archive plus two on one new
day would also suffice. For 5703 another Jan 26 block alone would
remove the structural dependence on 161. Archive availability has
not been demonstrated.

## First appearances and earlier dates

No number of clips from just one new day suffices at first
appearance. Two new dates with two blocks each, or three with one
each, do. Giving a newcomer historical support changes the question
from open-set rejection to identification of an enrolled label.

| Target panel | Queries | Current robust | One new day × one block | One new day × two blocks | Minimum label-date sessions / blocks |
|---|---:|---:|---:|---:|---:|
| Original chronological queries |144|77|104|132|5 / 9|
| Enrolled chronological queries |132|77|104|132|4 / 7|
| Earlier dates without a usable original fit |87|0|0|9|8 / 16|
| All observed returns |141|77|104|141|5 / 10|
| All first appearances |90|0|0|0|10 / 20|
| All gallery queries |231|77|104|141|10 / 20|

This table uses the original components. Panels overlap. The
chronological panel includes twelve first appearances of 5130.
Starting all five labels by Feb 1 has the same minimum as covering
all 144, five label-date sessions with nine independent blocks on
at least two new dates. Minimizing blocks instead takes eight on
six sessions spread over at least three dates. The all-231 panel
could instead use 15 blocks across 15 sessions on three dates.
Giving every label two new dates only requires ten sessions but
20 blocks.

## Counting and replay

First and returning status is frozen from the original catalogue.
Each label's earliest required query constrains the whole panel
because earlier material persists. Coverage is monotone. With
no cross-date components, two surviving dates require three
dates or two with at least two blocks apiece. The script enumerates
single losses and all additions up to three new dates and two
blocks per date. Additional blocks beyond two cannot affect this
criterion. The cells file reports non-dominated pairs as new dates
/ added blocks, including the archive alternative. Query components
can include several labels. Summing their per-label counts would
double-count joint audio. A distinct historical PCM block does
not establish an independent encounter or biological identity.

Use Python 3.11 with [markambiguity](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity.md)
in ../research-id-markambiguity at 4db5d7aeb and [markcoverage](id-markcoverage.md)
from this checkout. The script verifies table hashes and all comparable
natural rosters. No prediction scores are required.

```sh
PYTHON=python3 sh experiments/id-markpotential-run.sh | cmp - experiments/id-markpotential-results.txt
git diff --exit-code -- 'experiments/id-markpotential-*.csv'
```
