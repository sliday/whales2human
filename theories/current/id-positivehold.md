# Verification depended on same-name training pairs

T-2210 · [#2210](https://github.com/DenisSergeevitch/whales2human/pull/2210) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does removing a label’s positive training pairs hurt its own queries more than removing other labels’ pairs?

On 302 trials the intact verifier gave 59 hits. Removing the query label’s positive pairs gave three versus 64.5 on average after removing another label’s pairs. **Removing both positive and negative pairs instead produced 66 hits and 83 errors. This diagnostic uses known query labels.** Evaluate candidate-specific training without access to the true query label.

Exploratory analysis of reused recordings. Related work [#1729](https://github.com/DenisSergeevitch/whales2human/pull/1729) · [#1754](https://github.com/DenisSergeevitch/whales2human/pull/1754) · [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144) · [#2207](https://github.com/DenisSergeevitch/whales2human/pull/2207).

[Plan](../../experiments/id-positivehold-plan.md) · [Evidence and replay](../../experiments/id-positivehold.md)
