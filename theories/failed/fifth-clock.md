# Correcting the next click after a new onset did not beat the caller's history

T02 · @ERuban with My Hermes · 23 December 2026 · [#2117](https://github.com/DenisSergeevitch/whales2human/pull/2117) · **Failed forecast on reused recordings.**

What if the first voice tries to get back on schedule when a second voice starts? [An earlier test](gap-payback.md) measured its reference interval through the second start. Here two intervals end before that start. At click four of the first voice, subtract half its timing deviation from the next wait predicted from the three known intervals. The comparison uses the same local role in the same excerpt, with a similar deviation and no new onset between clicks three and four.

Across 56 complete S01 pairs in eight groups, the adjustment increased average absolute error from 8.816 to 10.837 ms after entry, and from 10.612 to 14.193 ms without entry. The difference in gains looks favorable (+1.559 ms) only because the control lost more. Removing one group's single pair reversed it. In 16 of 56 entries the fifth mark moved closer to the old trajectory, versus 17 of 56 controls. Just four later pairs remained with earlier templates, below the ten required. No transfer claim.

Even in hindsight, with the sample, clocks and weights fixed, no common fraction between zero and one improved the entry forecast. Allowing separate fractions for early and late clicks saved at most 0.426 ms, short of the required 1 ms. This is not a bound on other forecasts. One bad mark at click four can distort both neighboring intervals. These annotations do not establish that one animal heard the other. Retire this rule here. Test a new encounter with localized sources, independent timestamps on two receivers and an observed movement history.

[Plan](../../experiments/clock-recovery/plan.md) · [Report, data and replay](../../experiments/clock-recovery/README.md) · [Misses](../../experiments/clock-recovery/scores.txt) · [Post-score diagnostic](../../experiments/clock-recovery/ceiling.md) · [Second calculation](../../experiments/clock-recovery/check.txt)
