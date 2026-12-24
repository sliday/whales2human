# Plan: Does another whale's within-coda tempo slope predict the tag wearer's next coda slope?

**Status:** Frozen before computing any slope correlation or forecast error on `S19A`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/coda-contour-contagion`

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-269 / T-1250](../../theories/current/shared-rhythm.md#does-the-cue-predict-reply-tempo) (whether another whale's mean coda tempo predicts reply mean tempo on Dominica: inconclusive after shuffles), [T-1775](../../theories/failed/mirror-rhythm.md) and [T-1779](../../theories/failed/complement-rhythm.md) (reversed/inverted rhythm replies: failed), and [T-2018](https://github.com/DenisSergeevitch/whales2human/pull/2018) (within-coda tempo slope predicted from catalogue form across clans/years, Stage 2 pattern). All 13 qualifying Dominica dates (`2014-04-16` through `2016-05-13`) are reused from S01 and S19A, so this test is **exploratory** (retrospective reuse, not independent biological replication). The observation that distinguishes vocal contour accommodation from shared-bout or coda-type inertia is whether an intervening non-wearer coda's internal acceleration/deceleration slope (`s_A`) reduces leave-one-date-out MSE for the tag wearer's next coda slope (`s_Bnext`) beyond the wearer's own prior coda (`s_Bprev`), holds when the wearer repeats the same click count or coda type, and beats both within-date shifted `A` cues and a causal reverse-time future-`A` placebo.

## Competing explanations

1. **Vocal contour accommodation (listener hypothesis):** Hearing another whale finish an accelerating (`s_A < 0`) or decelerating (`s_A > 0`) coda pulls the listener's next coda's internal slope in the same direction (`beta_A > 0`), reducing out-of-date MSE beyond the wearer's own prior coda and beating both shifted cues and future-`A` placebos.
2. **Shared-bout / repertoire inertia (strongest rival):** Whales calling in the same bout often produce similar coda types (whose intrinsic slopes differ strongly, e.g., `1+1+3` vs `5R1`) or share a slow state drift. Under this rival, `s_A` adds nothing once `s_Bprev` and coda type/count are controlled, or `s_A` is matched/beaten by within-date shifted cues and by a future non-wearer coda (`A_future`) occurring *after* `B_next` finishes.

## Pinned inputs and versions

All source files stay outside the repository and are SHA-256 verified before scoring:

- **S19A** (`dswp-2014-2016-retagged-maor-2025.csv`, Assayag, Gero, Paradise & Diamant 2026 / DSWP): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Used for `Tag`, `TsTo`, `Focal`, `nClicks`, `ICI1..ICI40`, `guy_coda_type`, and `codaNUM2018`.
- **S01** (`DominicaCodas.csv`, Sharma et al. 2024 / Project CETI / DSWP): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Used only to map `codaNUM2018` to recording `Date` (normalized to ISO `YYYY-MM-DD`).

## Definitions and eligibility rules

- **Within-coda log-ICI slope `s`:** For any coda with `4 <= nClicks <= 40` (`m = nClicks - 1 >= 3` intervals) and every `ICI_k > 0.005` s (`k = 1..m`), let `y_k = ln(ICI_k)` and `u_k = (k - 1) / (m - 1) - 0.5` for `k = 1..m`. Define `s = sum(u_k * (y_k - mean(y))) / sum(u_k^2)`. Thus `s > 0` means decelerating (intervals lengthen from start to end), `s < 0` means accelerating, and `s = 0` means even.
- **Tag exclusion:** Exclude `sw133b` (no `Focal` labels in S19A).
- **Cross-tag duplicate screen (primary):** Following [T-451](../../theories/current/click-avoidance.md), flag any row whose `nClicks` and every `ICI_1..ICI_m` match a row on another tag of the same normalized date within `<= 0.002` s. Primary analysis excludes triples where `B_prev`, `A`, or `B_next` is flagged; sensitivity also reports the unscreened pool.
- **Strictly causal triple `(B_prev, A, B_next)` on tag `T`:**
  - Sort valid rows on tag `T` by `TsTo` ascending.
  - `B_prev` and `B_next` are consecutive `Focal == 1` rows on tag `T` with `0 < TsTo(B_next) - TsTo(B_prev) <= 20.0` s, both having valid `s` (`4 <= nClicks <= 40`, all `ICI_k > 0.005` s).
  - `A` is the **most recent** `Focal == 0` row on tag `T` with `TsTo(A) > TsTo(B_prev)` and `TsTo(A) + sum(ICI_A) <= TsTo(B_next)` (finished strictly before `B_next` starts), having valid `s`.

## Forecast models and primary score

Leave-One-Date-Out (LODO) ridge regression (`lambda = 1.0`), standardizing every feature using the training folds' mean and standard deviation only:

- **M0 (wearer history baseline):** intercept + `s(B_prev)` + `ln(mean(ICI_Bprev))` + `ln(nClicks_Bprev)` + `ln(TsTo(B_next) - TsTo(B_prev))`.
- **M1 (full model):** M0 + `s(A)`.
- **Primary score:** Equal-date mean MSE reduction `ΔMSE = mean_d(MSE_M0,d - MSE_M1,d)` (positive = `s(A)` improves out-of-date slope forecast) and relative MSE reduction `ΔMSE / mean_d(MSE_M0,d)`.
- **Significance & uncertainty:** Exact one-sided sign-flip permutation test across all `D` dates (`2^D` exact flips; `α = 0.025` for `ΔMSE > 0`) and 10,000-resample date-cluster bootstrap 95% CI (fixed seed `20261224`).

## Pre-specified rival checks and sensitivities

1. **Same-click-count subset (`nClicks(B_prev) == nClicks(B_next)`):** Tests whether `s(A)` predicts slope modulation even when the wearer keeps the same click count.
2. **Same-coda-type subset (`guy_coda_type(B_prev) == guy_coda_type(B_next)`):** Strictest test against coda-type repertoire switching.
3. **Within-date shifted `A` null (1,000 permutations, seed `20261224`):** Permute `s(A)` across triples within each date (preserving date-level slope distributions) and recompute LODO `ΔMSE`.
4. **Causal reverse-time placebo (`A_future`):** For triples that also have a `Focal == 0` coda starting strictly *after* `B_next` finishes (`TsTo(A_future) >= TsTo(B_next) + sum(ICI_Bnext)` and `<= TsTo(B_next) + 20.0` s), compare `ΔMSE(A_past)` vs `ΔMSE(A_future)` on the exact same matched subset.
5. **Dominant-date deletion:** Drop `2015-03-02` (largest date) and report leave-one-date-out range across all dates.
6. **Unscreened pool (including cross-tag duplicates):** Check whether the duplicate screen changes the verdict.

## Frozen verdict criteria

- **Supported (exploratory lead):** Equal-date `ΔMSE > 0` with exact one-sided date sign-flip `p <= 0.025`, positive `beta_A` in `>= 80%` of folds, positive `ΔMSE` after dropping `2015-03-02`, beats the within-date shifted `A` null (`p_shift <= 0.05`), AND `ΔMSE(A_past) > ΔMSE(A_future)` on the matched reverse-time subset.
- **Not supported (failed prediction):** Fails any primary gate above with `>= 8` dates AND the 95% date-bootstrap upper bound on relative MSE gain is `< 5.0%` (or `ΔMSE <= 0`).
- **Inconclusive:** Fewer than 8 dates or 95% CI too wide to rule out a 5% relative MSE gain.

## Verification

Build a primary scorer (`experiments/coda-contour-contagion/score.py`, NumPy/pandas) with `--self-test` and a completely independent pure-Python stdlib checker (`experiments/coda-contour-contagion/check.py`, zero shared code) verifying SHA-256 digests, duplicate counts, triple counts, LODO MSEs, and exact sign-flip `p` to `< 1e-9`.
