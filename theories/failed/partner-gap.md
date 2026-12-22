# T02 / #24 · Moving halfway toward the other caller

**Repeating the partner's last opening interval was more accurate on each of six scored dates.**

A and B are local roles in an annotated recording. After starts A, B, A,
we use the second click of the latest A to predict the first interval
of the next B. Score only if the next start is B within five seconds
and the interval can be measured. Moving B halfway toward A on the log
scale gave mean absolute log error 0.23519, versus 0.08864 for repeating B.
The same adjustment toward the previous A gave 0.26156. The current A
midpoint beat the older A midpoint but lost to repeating B on every scored date.

In [S01](../../SOURCES.md#s01-dominica-dialogues) rows 1711-1714,
A opened at 44.72 ms after B had opened at 441.77 ms. The midpoint
predicted 140.55 ms. B actually opened at 440.30 ms. The two roles
can keep very different tempos.

The first analysis used later clicks to reject some histories. The
[corrected comparison](../../experiments/partner-gap-results.md) keeps
the original scores alongside the replay restricted to marks available
at prediction. The correction added six measurable returns, all favoring
B's own pace. This retires the fixed midpoint for these selected returns.
A test of [joint changes](../current/shared-rhythm.md) still needs new
encounters, independent source assignments and an earlier prediction.

[Plan](../../experiments/partner-gap-plan.md) · [PR #24](https://github.com/DenisSergeevitch/whales2human/pull/24) · [Log](../../LOG.md)
