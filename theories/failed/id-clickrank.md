# Ranking acoustic peaks before suppression

T-2180 · [#2180](https://github.com/DenisSergeevitch/whales2human/pull/2180) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can training on other recordings rescue the quieter row before excluding nearby peaks?

On 67 mono intervals the fit recovered 300/469 marks versus 318 by height. Quieter-row recovery was 44.29% versus 44.19%. **The fit lost louder marks and missed the quieter-row target.** Measure how often larger candidate pools contain all seven marks.

Exploratory analysis of reused recordings. Related work [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) · [#1480](https://github.com/DenisSergeevitch/whales2human/pull/1480) · [#1508](https://github.com/DenisSergeevitch/whales2human/pull/1508) · [#1561](https://github.com/DenisSergeevitch/whales2human/pull/1561) · [#1622](https://github.com/DenisSergeevitch/whales2human/pull/1622) · [#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175).

[Plan](../../experiments/id-clickrank-plan.md) · [Evidence and replay](../../experiments/id-clickrank.md)
