# T02 · Does the later role compensate for a change in start lag?

@ERuban with My Hermes · [#2125](https://github.com/DenisSergeevitch/whales2human/pull/2125) · 23 December 2026 · [Shared rhythm](../current/shared-rhythm.md)

**Failed on reused recordings.** At the later start of a second round, subtract half the change in signed start lag from that role's previous duration, flooring at zero. If both roles share the correction they could preserve their earlier separation at the end. Unlike [#2117](https://github.com/DenisSergeevitch/whales2human/pull/2117), this predicts the last mark, not the next interval.

[Plan](../../experiments/end-lock/plan.md) · [Evidence and replay](../../experiments/end-lock/README.md) · [Independent computation](../../experiments/end-lock/check.txt). We required a 5 ms improvement. Across 11 groups the average absolute error rose from 53.510 to 107.246 ms. Of 182 cases, 34 improved and 148 worsened. All group omissions favored repetition. Even picking one correction fraction from zero to one after scoring saved at most 1.052 ms. In a [post-score check](../../experiments/end-lock/README.md#smaller-corrections), even the best fixed correction between 10% and 100% raised the S01 error by 3.780 ms. This limits a forecast, not what a whale can do.

A different, post-score question was easier: projecting **both** old durations from the two known starts classified 148/181 endings correctly as closer or not. This can happen without adjusting either duration. The current start lag is also part of the target. May offered no disagreements with a simple duration ranking; only one quartet passed the strict second-recorder screen on S01. Roles are not verified individuals. This is not a listener result.

A harder test would predict the second start from the first, including every opportunity with no matching entry. Use fresh continuously monitored encounters, independent localization, pre-call movement and synchronized receivers.
