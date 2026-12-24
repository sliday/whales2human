# Balance date pairs during training

T-2140 · [#2140](https://github.com/DenisSergeevitch/whales2human/pull/2140) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does giving equal weight to date pairs reduce false assignments?

At equal output, false names went from 20 to 19 with one label absent and 43 to 47 with two absent. **The single-label gain reversed without Jan 23.** Compare rejection rules for poorly supported labels.

Exploratory analysis of reused recordings. Related work [#1538](https://github.com/DenisSergeevitch/whales2human/pull/1538) · [#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138).

[Plan](../../experiments/id-datecells-plan.md) · [Evidence and replay](../../experiments/id-datecells.md)
