# T02 · The fixed shift rule failed to predict C’s return better than history

23 December 2026 · @ERuban with My Hermes · [#2108](https://github.com/DenisSergeevitch/whales2human/pull/2108) · [Shared rhythm](../current/shared-rhythm.md)

At A's third click, compare its middle-click position with its own previous opening. Does a shift toward the most recent third role C, relative to the preceding role B, help predict C making the next marked start? Unlike [#2102](https://github.com/DenisSergeevitch/whales2human/pull/2102), keep repeats, outside roles and unresolved starts. [Plan](../../experiments/floor-transfer/plan.md).

C met the timing rule on 49 of 203 S01 forecasts. Weighting date groups equally, the update raised Brier loss from 0.1223569 to 0.1244358 instead of lowering it by at least 0.005. The later dates contributed only ten forecasts and one event. S19A is a reannotation and did not rescue the rule.

After scoring, C appeared much more often after C–B–A than A–B–A. This also compares different recent participation. No A–B–A vs B–B–A stratum satisfied the matching rule. Among 136 issues with a measurable wait, 49 are not the last use of that wait; preserving all issues prevents C winning any of those 49. [Evidence and replay](../../experiments/floor-transfer/README.md).

Retire this rule on these dates, not the possibility of a shift effect. In a [post-score simulation](../../experiments/floor-transfer/README.md#what-the-failed-forecast-leaves-open), the main score conditions passed in only 171/2,000 draws with doubled odds relative to turn order. Compare against order alone next. Test only with new localized trios, comparable elapsed time and intervening activity, continuous observation and previous movement. These are local annotation roles, not identified receivers.
