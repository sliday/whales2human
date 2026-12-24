# Pulse spacing ranked paired trains but accepted missing partners

T-2226 · [#2226](https://github.com/DenisSergeevitch/whales2human/pull/2226) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can pulse spacing find an automatically linked train among competitors in the same file?

Of 37 one-to-one queries with competition, 19 retrieved the linked train versus 10.07 expected under uniform choice. **A singleton within 0.15 ms gave eight correct calls but 14 false calls when linked rows were removed.** Validate retrieval with independent links across multiple encounters.

Exploratory analysis of reused recordings. Related work [#1608](https://github.com/DenisSergeevitch/whales2human/pull/1608) · [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857).

[Plan](../../experiments/id-echoretrieve-plan.md) · [Evidence and replay](../../experiments/id-echoretrieve.md)
