# Deleting gallery dates did not beat the score gap

T-2320 · [#2320](https://github.com/DenisSergeevitch/whales2human/pull/2320) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does requiring survival after each historical gallery date removal reduce false assignments at equal volume?

The veto and gap both retained 24 of 25 correct on natural queries and 31 of 35 under label masks. **All 24 natural hits came from one name on February 18. The score gap is a matched-volume batch control. Gallery deletion leaves model weights fixed.** Test on new query dates with multiple returning labels and independently localized outsiders.

Exploratory analysis of reused recordings. Related work [#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141) · [#2142](https://github.com/DenisSergeevitch/whales2human/pull/2142) · [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144) · [#2145](https://github.com/DenisSergeevitch/whales2human/pull/2145) · [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198).

[Plan](../../experiments/id-galleryjack-plan.md) · [Evidence and replay](../../experiments/id-galleryjack.md)
