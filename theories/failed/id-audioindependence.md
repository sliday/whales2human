# Rank resolution alone reproduces the apparent rejection gain after removing shared audio

T-2534 · [#2534](https://github.com/DenisSergeevitch/whales2human/pull/2534) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does removing shared audio improve rejection beyond the loss of calibration support?

On #1802 hidden-name errors fall from 66 to one but known hits from 256 to 41 across the same mask trials. Only two of 12 winner/mask cells can pass. **Suppressing impossible ranks alone reproduces all 548 decisions.** Test with enough independent negative recordings per candidate to retain rank resolution.

Exploratory analysis of reused recordings. Related work [#1802](https://github.com/DenisSergeevitch/whales2human/pull/1802) · [#2128](https://github.com/DenisSergeevitch/whales2human/pull/2128) · [#2130](https://github.com/DenisSergeevitch/whales2human/pull/2130) · [#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141) · [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144).

[Plan](../../experiments/id-audioindependence-plan.md) · [Evidence and replay](../../experiments/id-audioindependence.md)
