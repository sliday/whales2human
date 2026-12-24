# Shape distance fails to beat duration for detecting absent templates

T-2529 · [#2529](https://github.com/DenisSergeevitch/whales2human/pull/2529) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can a large normalized shape distance flag a missing name better than duration within the same historical roster?

Post-score correction after 2 ms screening gives AUC .582 for shape and .649 for duration by date, .526 and .572 by ID pair. **Only 36 of 952 missing-template calls have enrolled peers in the same competitive cell on seven dates.** Seek new and enrolled callers recorded together on additional dates.

The [post-score correction](../../experiments/id-newcaller-correction-plan.md) removes both sides of a same-date match with equal click count and every gap differing by less than 2 ms. Neither disputed label receives credit. Four analyses were rerun.

Exploratory analysis of reused recordings. Related work [#2133](https://github.com/DenisSergeevitch/whales2human/pull/2133) · [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333) · [#2510](https://github.com/DenisSergeevitch/whales2human/pull/2510) · [#2527](https://github.com/DenisSergeevitch/whales2human/pull/2527).

[Plan](../../experiments/id-newcaller-plan.md) · [Evidence and replay](../../experiments/id-newcaller.md)
