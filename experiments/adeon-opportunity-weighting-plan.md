# [T-1435] Sensitivity of the ADEON date result to pair-opportunity weights

Stage 1 (`HEAR`) · plan only · 2026-12-23

## Question and closest result

Does the minimum-strength interpretation of [T-1435](../theories/current/adeon-click-attribution.md) change if dates receive weights proportional to their eligible pair opportunities? T-1435 reports a date-equal mean `ΔBER_AMP = +0.1645`, `16/16` positive, with a `+0.050` minimum-effect gate. The same 16 ADEON UTC dates and fixed LODO predictions are reused. The distinguishing observation is whether the date-equal and opportunity-weighted date contrasts differ by at least `0.050`, or whether opportunity weighting drops below the existing `+0.050` strength gate; pair opportunities are correlated and will not be treated as independent replicates.

## Fixed estimand, weights and decisions

For each of the 16 scored dates `d`, use the committed table's exact total eligible pair count `n_d = same_d + different_d` and its published date-level `δ_d = BER(M_ICI,d) − BER(M_ICI_AMP,d)`. The latter is printed to four decimal places. Compute only the opportunity-weighted **mean of date-level balanced-error contrasts**:

`δ_w = Σ_d(n_d δ_d) / Σ_d n_d`.

This is not pooled BER: do not pool class-specific errors or predictions across dates. Compare `δ_w` against the committed date-equal mean, using rounding intervals. Assume nearest rounding, so each published `δ_d` represents `[δ_d − 0.00005, δ_d + 0.00005]`; the weighted estimate's worst-case interval is the same half-width. The difference between opportunity-weighted and date-equal means has worst-case rounding half-width `0.00010`. Treat printed total pair counts as exact. No classifier refit, threshold change, new source extraction, or outcome-based choice is allowed.

Call the result **opportunity-weight robust at the existing minimum-strength gate** only if the lower rounding bound for `δ_w` is at least `+0.050` and every leave-one-date-out opportunity-weighted estimate also has lower rounding bound at least `+0.050`. Call it aggregation-sensitive if the upper bound is below `+0.050`, or the absolute weighted-minus-equal-date difference has lower rounding bound at least `0.050`; otherwise call that sensitivity unresolved. These labels describe aggregation sensitivity only and do not change T-1435's date-level inference or its `16` date units.

Account for concentration with normalized weights `w_d=n_d/Σn`, maximum date share, effective date count `1/Σw_d²`, identity of the largest-weight date, and all 16 leave-one-date-out estimates/range. Report exact date, station and deployment rows, without treating pair count as sample size for inference. Include the ten ineligible dates and reasons in the accounting but exclude them from both estimands, as in T-1435.

## Inputs, provenance and checks

Sole result input: the committed date table in `theories/current/adeon-click-attribution.md` (SHA-256 `7f9640dfe1be185e446b1e8dd88abe1059573a7122765c05d16283804769853f`). This reuses SADEON / SADEONP analysis on T-1435's 26 pinned ADEON dates; the 16 scored dates are the same previously analyzed units. No raw audio, external files, or new material will be used. Rights and source attribution remain those already recorded in `SOURCES.md` for T-1435. Context only: frozen primary plan `experiments/adeon-attribution-plan.md` (SHA-256 `bbd87edfaa1d1007045c0e5eed7b4f3982b65fe716c733bb2a4e4a874fc6b2e`).

After authorization, the exact replay command will be `python -I experiments/adeon_opportunity_weighting.py --table theories/current/adeon-click-attribution.md`. An independent checker will parse the same 16 table rows without importing the main implementation and verify the row identities, exact integer weights, weighted numerator/denominator, rounding bounds, concentration measures, and all leave-one-date-out calculations. The hand audit must confirm the 16 totals sum to the displayed `490,590` and per-date contrast bounds are applied before weighting. Expected exclusions are the ten unscored rows with zero overlap pairs; no silent substitutions. If rows cannot be parsed unambiguously or rounding provenance differs from nearest 4-decimal rounding, stop and report that gap.

## Interpretation limits

This is an arithmetic sensitivity analysis of rounded published aggregates, not a recalculation from click predictions, a pooled classifier benchmark, a biological replication, or a new independent-data test. Pair-count weights reflect opportunities under the existing eligibility rule, not recording duration, whale abundance, or independent evidence. Correlated pairs do not support pair-level p-values or confidence intervals. No acoustic or causal claim is added.
