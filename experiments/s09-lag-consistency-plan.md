# F01 · Can mixed click numbers preserve the four-buoy lag pattern?

**Exploratory plan, 2026-12-22.** @SeiOkami with OpenAI Codex. Reuse [#68's published pulse comparisons](../theories/failed/s09-arrival-order.md) from one spent [S09 WhaleSonic](../SOURCES.md#s09-whalesonic) encounter on 29 December 2023, 17:20:53–17:22:53 UTC. Jörg Rychen and colleagues collected the 100 kHz recordings under CC BY 4.0. The SHA-pinned input is the committed #68 report, Git blob `1cc21784f9380657098533b42d0dc2676e94f8a8`. Only its printed earlier, selected pooled and next-E lag vectors are used. All four buoys sampled the same encounter. No audio acquisition, training set, reserved encounters or biological replication.

## Question

The [earlier audit](../theories/failed/s09-travel-bound.md) estimated a travel floor and checked causal-order signs for each cross-buoy assignment. Even a mixed assignment can preserve both signs. Here the discriminator is whether a candidate assignment also preserves the *relative pattern* across receivers from the earlier reversal, after accounting for a common change in overall interval between E and N. The published lags, opposite signs and globally shifted alternative were already visible before this plan. The fit and classification below are a new calculation on those summaries.

E and N are provisional groups of arrivals. If E were a cue and N a reply, the putative source of N would have had to receive the cue by N's emission. The reverse direction is also possible in principle. This audit is retrospective. It uses two already detected pairs, including the competitor's next E mark, and makes no live forecast or claim about prior animal movement, identities or actual cue arrival. The unit is one four-buoy pattern within one encounter, with each selection a sensitivity scenario.

## Frozen comparison

1. At each buoy, keep the selected N mark and choose either the selected E or the next E. Enumerate all 16 E selections. The coherent comparisons use four selected E marks or four next E marks. The rival uses mixed E ordinals. This exercise assumes the earlier reference assignment and the four N marks are fixed.
2. For each selection subtract the earlier local N-minus-E lag at each buoy. Under stable relative travel times the four differences should agree up to one unknown common intercept. Score the minimum maximum absolute residual after choosing the intercept, in milliseconds. The median of the extreme differences (their midpoint) attains the score. Verify with half the maximum absolute difference over all buoy pairs.
3. Call a selection compatible if this score is at most 20 ms, inclusive. This allows 10 ms independent error in each local lag in each reversal, the scale used in #1462. Under the simplified model, at least one coherent assignment should fit and all mixed assignments should fail. If a mixed assignment fits, or if neither coherent assignment fits, the discriminator fails. If both coherent assignments fit, the earlier pattern leaves the global ordinal ambiguous. Report the signs of both coherent vectors with the earlier report's 10 ms per-lag guard. Do not use these signs to select the better fit.
4. Report all 16 scores at four buoys and rerun after omitting each buoy. When reporting coherence after omissions, classify only the remaining selectors so an unobserved switch cannot create a mixed assignment. Also report the smallest residual allowance admitting a genuinely mixed selection. If the published report, the three lag vectors or a buoy value cannot be verified, abstain rather than impute. Leaving out the only encounter leaves no data, so no cross-encounter uncertainty estimate is available.

Unknown relative receiver offsets cancel from within-buoy lags. Clock-rate errors, moving geometry, different travel paths, changing echoes and wrong N or earlier E ordinals remain possible. An incorrect assumption of stable relative travel times can reject a real association. Neither fit nor residual verifies first arrivals, proves common or different sources, or settles acoustic response. The original excerpt and report were selected after viewing the arrivals.

## Replay

`python -I experiments/s09_lag_consistency.py` from the worktree root, using only the committed report. The independent pairwise residual check must agree for every selection and buoy deletion.
