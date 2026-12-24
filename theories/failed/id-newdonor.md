# Train descriptors failed to predict fragmentation consistently on unseen dates

T-2238 · [#2238](https://github.com/DenisSergeevitch/whales2human/pull/2238) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Do source descriptors improve fragmentation forecasts for new donor files?

Across 141 insertions the Brier score fell from 0.1733 to 0.1660 under donor-date weighting. **Under background-date weighting the score worsened from 0.1841 to 0.1886.** Collect more independent donor and background combinations.

Exploratory analysis of reused recordings. Related work [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857) · [#2234](https://github.com/DenisSergeevitch/whales2human/pull/2234) · [#2236](https://github.com/DenisSergeevitch/whales2human/pull/2236).

[Plan](../../experiments/id-newdonor-plan.md) · [Evidence and replay](../../experiments/id-newdonor.md)
