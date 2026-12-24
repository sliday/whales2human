# Selecting peaks by partition confidence

T-2186 · [#2186](https://github.com/DenisSergeevitch/whales2human/pull/2186) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can the highest partition score choose the correct set among ten alternatives?

Complete seven-click matches fell from 17/67 to 1/67. Both models split 18/31 single rows instead of 2/31. **Maximizing confidence introduced false splits.** Keep peak selection separate from partition scoring.

Exploratory analysis of reused recordings. Related work [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167) · [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172) · [#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175) · [#2180](https://github.com/DenisSergeevitch/whales2human/pull/2180) · [#2183](https://github.com/DenisSergeevitch/whales2human/pull/2183).

[Plan](../../experiments/id-setconsistency-plan.md) · [Evidence and replay](../../experiments/id-setconsistency.md)
