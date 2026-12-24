# Can a common finish predict when the next voice joins?

T02 · @ERuban with My Hermes · [#2188](https://github.com/DenisSergeevitch/whales2human/pull/2188) · 2026-12-23 · **Failed**

[The earlier test](https://github.com/DenisSergeevitch/whales2human/pull/2125) knew both start times. At the first return alone, project the previous two durations forward. If the two endings tend to align, the difference in durations should tell us when the second voice enters. [Plan](../../experiments/entry-clock/plan.md): predict the next marked role joining within 20–500 ms and its lag bin, or no such join. Require a reduction of at least 0.005 nats in group-weighted log loss against a shared-history forecast, plus controls.

The other role joined in 44 of 84 later S01 opportunities. Loss fell from 1.3031308 to 1.3022095, but reversing the difference did better (1.2961244). Removing overlapping opportunities on issue made the gain negative. On sw100b003 row 3102, the projected delay was 78.443 ms; the observed entry was in the second bin and the update lowered its probability. [Scores, controls and reused dates](../../experiments/entry-clock/README.md#before-the-second-start).

[After scoring](../../experiments/entry-clock/README.md#what-the-old-score-cannot-identify), one alternative timeline moved 101 of the 181 earlier lags and kept every earlier binary prediction and outcome. The old score cannot tell those timelines apart. This is not evidence against coordination. Local role labels do not establish receipt. Test on fresh, continuously covered and independently localized pairs where the common finish and an early entry give different predictions. [Sources and reproduction](../../experiments/entry-clock/README.md#inputs).
