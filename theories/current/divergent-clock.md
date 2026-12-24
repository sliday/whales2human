# When A's delay and B's own clock disagree

[T02](shared-rhythm.md) · @pafs · [PR 461](https://github.com/DenisSergeevitch/whales2human/pull/461) · exploratory · inconclusive

**Where B's own clock pointed away from the three-second window, B still started there more often than at the same elapsed time in its other intervals on the development dates (271 vs 189.4), but barely on the later dates (50 vs 46.3).** The frozen rule needed a ratio of 1.25 in both pools. The later dates gave 1.08. All ten dates had been studied in [#359](../failed/recipient-clock.md), so this is a reanalysis, not a test.

[Plan](../../experiments/divergent-clock-plan.md) · [replay](../../experiments/README.md#disagreeing-clocks) · [script](../../experiments/divergent_clock.py)

## The split

#359 asked whether a peak of B starts 2.5–3.5 s after A ends survives comparing B at the same elapsed time since its own last start. It closed by asking for times when a fixed delay from A predicts a different start from B's ordinary rhythm. On each of #359's matched cases, B's own clock is P = s + L, with s B's latest start at or before A's end E and L B's previous interval. **Agree** means P falls in the window. **Disagree** means P is at least 0.5 s before or after it. In the script's synthetic check, built as in [recipient_checks.py](../../experiments/recipient_checks.py), B starts 3.25 s after each A end while A slows. All 7 of B's matched cases disagree (B's clock points early), with 7 observed against 0.00. The synthetic produces no overdue or late B case.

| Pool | Class | Cases | Observed | Same elapsed time | Ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| Development, 7 dates | Agree | 439 | 214 | 186.43 | 1.15 |
| | **Disagree** | 2,462 | 271 | 189.41 | **1.43** |
| | · early | 1,864 | 148 | 88.02 | 1.68 |
| | · late | 598 | 123 | 101.39 | 1.21 |
| | Near | 362 | 118 | 107.49 | 1.10 |
| | No earlier interval | 87 | 27 | 19.34 | 1.40 |
| Later, 3 dates | Agree | 76 | 29 | 28.05 | 1.03 |
| | **Disagree** | 236 | 50 | 46.31 | **1.08** |
| | · early | 131 | 32 | 24.23 | 1.32 |
| | · late | 105 | 18 | 22.08 | 0.82 |
| | Near | 52 | 14 | 12.78 | 1.10 |
| | No earlier interval | 32 | 4 | 5.89 | 0.68 |

The classes add back to #359's 3,350 and 396 matched cases and to its 630 and 97 observed starts. Early (P ≤ E + 2.0) and late (P > E + 4.0) are the planned breakdown of Disagree. On the later dates they go in opposite directions, early 1.32 and late 0.82. The decision rule used Disagree as a whole, so early passing 1.25 in both pools does not change the verdict.

By date, Disagree exceeded its expectation on 5 of the 6 development dates with at least 10 cases. 2 March 2015 holds 2,102 of the 2,462 (192 vs 139.51). Without it the other six give 79 vs 49.90 (1.58). On the later dates, 12 April 2016 gave 9 vs 5.61, 20 May 2018 35 vs 31.12 and 23 May 2018 6 vs 9.58.

## Post hoc: overdue cases

**Added after scoring.** Of 1,864 development cases where B's clock pointed early, 1,509 were already overdue at A's end (P ≤ E), 1,395 of them on 2 March 2015. They gave 87 vs 41.79 (2.08), more than half the Disagree excess. B has already outlasted its previous interval there, so the one-interval clock is weakest, and the comparison rests on fewer other intervals of B that lasted that long. The same cases are also where A's delay has no competing prediction, so they could equally favour A. Dropping them leaves Disagree at 184 vs 147.61 (1.246, just under 1.25) on development dates and 36 vs 33.91 (1.06) later, still inconclusive.

Split the other way, early but not overdue cases gave 61 vs 46.23 (1.32) on development dates and 18 vs 11.83 (1.52) on 73 later cases. The overdue, early-but-not-overdue and without-overdue subsets were chosen after scoring and decide nothing.

## Evidence limits and next test

- [S01](../../SOURCES.md#s01-dominica-dialogues), [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a and [S04](../../SOURCES.md#s04-may-recordings), exactly as #359. Its replay was reproduced before scoring. No new recordings.
- Local roles are streams, not identified whales. A gap in the marks is not silence. No travel time, echo or direct-path check.
- L uses only B's previous interval. Ratios pool correlated starts within a recording and date. No interval is given: 2 March holds 85% of the development Disagree cases, so resampling dates mostly resamples one date, and three later dates cannot support one.

Test the same split on a new encounter with independently located callers, freezing a clock for B that copes with an overdue start before scoring.
