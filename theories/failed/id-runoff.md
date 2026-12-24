# Restricting two-name reranking to shared dates fell behind all earlier dates

T-2221 · [#2221](https://github.com/DenisSergeevitch/whales2human/pull/2221) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can a classifier trained on dates shared by the leading two labels improve chronological ranking?

Of 132 enrolled queries, 73 first choices were correct, 88 after shared-date reranking and 92 with all prior dates. **All changes in correctness involved 5560 and 5561. Reranking left all eight original false calls on new arrivals.** Test direct comparisons across the complete gallery.

Exploratory analysis of reused recordings. Related work [#1414](https://github.com/DenisSergeevitch/whales2human/pull/1414) · [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198) · [#2215](https://github.com/DenisSergeevitch/whales2human/pull/2215) · [#2218](https://github.com/DenisSergeevitch/whales2human/pull/2218).

[Plan](../../experiments/id-runoff-plan.md) · [Evidence and replay](../../experiments/id-runoff.md)
