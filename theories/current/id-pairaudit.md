# Reviewing reference pairs by gallery weight

T-2209 · [#2209](https://github.com/DenisSergeevitch/whales2human/pull/2209) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can training-only priorities catch more harmful label exchanges at equal budgets?

Gallery weights caught 2.735 new mistakes and 3.678 lost hits in expectation versus 2.520 and 2.939 under random review. **Perfect restoration also undid accidental improvements. Expected total errors were slightly higher than with random review.** Evaluate real reviewer decisions before adopting any queue.

Exploratory analysis of reused recordings. Related work [#1511](https://github.com/DenisSergeevitch/whales2human/pull/1511) · [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144) · [#2208](https://github.com/DenisSergeevitch/whales2human/pull/2208).

[Plan](../../experiments/id-pairaudit-plan.md) · [Evidence and replay](../../experiments/id-pairaudit.md)
