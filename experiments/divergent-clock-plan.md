# T02 plan · When the two clocks disagree

Owner @pafs. Written by an agent (Claude Code, Opus 5.5) before any opportunity was split. Exploratory reanalysis of [#359](../theories/failed/recipient-clock.md). Follows its closing request to "concentrate on times when … a fixed delay from A predicts a different start from B's ordinary rhythm".

## What we have seen

The published #359 tables and our replay of `recipient_clock.py --details`, which matches them: 97 observed delayed starts vs 93.03 at the same elapsed time on 396 matched transfer opportunities, and 630 vs 502.67 on 3,350 development opportunities. Nothing below has been computed. All ten dates are spent, so no result here can be a discovery claim.

## Question

A ends at E. A fixed delay from A puts B's next start in the #359 window (E + 2.5, E + 3.5] s. B's own clock puts it at P = s + L, where s is B's latest start at or before E and L = s − (B's start before s). When P lies far from the window, the two explanations make different predictions. If B follows A, observed starts in the window should exceed the same-elapsed comparison there too. If B keeps its own rhythm, the excess should vanish when the clocks disagree.

## Units and classes

- Opportunities, windows, exclusions and the same-elapsed comparison exactly as #359, matched cases only. No new parameters.
- Drop matched cases with no B start before s (no L). Report their count.
- **Agree:** P in (E + 2.5, E + 3.5].
- **Disagree:** P ≤ E + 2.0 or P > E + 4.0, at least 0.5 s outside the window. Report early (P ≤ E + 2.0) and late (P > E + 4.0) separately as well.
- **Near:** everything else. Reported, not scored.
- Pools: the seven development dates and the three transfer dates, as in #359.

## Score and decision

For each class and pool report cases, observed delayed starts (all B starts in the window), the same-elapsed expectation and the ratio observed / expected. Also per date.

- **A fixed delay adds timing beyond B's rhythm:** on Disagree, the ratio is at least 1.25 in both pools, and observed exceeds expected on more than half the dates with at least 10 Disagree cases.
- **B's own rhythm suffices:** on Disagree, the ratio is at most 1.05 in both pools.
- **Inconclusive:** anything else, or fewer than 30 Disagree cases in either pool.

The synthetic check in `recipient_checks.py` (B triggered after A while A's pace changes) must land in Disagree with a ratio well above 1.25 before any whale file is scored.

## Limits

Local roles are streams, not identified whales. L uses only B's previous interval, a crude clock. The same-elapsed comparison can use later cycles. One threshold, 0.5 s, chosen before scoring; no other margin will be reported as primary.
