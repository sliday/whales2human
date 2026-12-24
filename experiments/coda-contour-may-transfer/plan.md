# Plan: Does the T-2434 within-coda tempo slope model transfer to May 2018 (S04)?

**Status:** Frozen before computing any slope or forecast error on `S04` (May 2018).
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/coda-contour-may-transfer`
**Parent track:** [T-2434](https://github.com/DenisSergeevitch/whales2human/pull/2434) (`coda-contour-contagion`)

## Closest result, shared encounters, and distinguishing observation

Closest result is [T-2434](https://github.com/DenisSergeevitch/whales2human/pull/2434), which found an exploratory lead on 12 Dominica dates from 2014–2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment)): adding an intervening non-wearer coda's internal log-ICI slope (`s_A`) cut leave-one-date-out MSE for the wearer's next coda slope by +6.44% (exact *p* = .0122, 12/12 folds, *p*_shift = .0020), but post hoc attacks showed type switches carried most of the variance and a future-`A` placebo nearly matched on IPI-distinct callers. Here we freeze the exact ridge weights (`M0` and `M1`, `lambda = 1.0`) learned on all 409 clean 2014–2016 `S19A` triples and evaluate them **unchanged (zero refitting)** on the **27 launch May 2018 `S04` workbooks** (`2018-05-20` and `2018-05-23`, zero dates shared with `S19A`, though same Dominica population and reused in earlier `S04` studies). Blinded pre-scoring counts yield **85 strictly causal triples** (`58` on `2018-05-20`, `27` on `2018-05-23`; `60` same-click-count; `34` with `|IPI(A) - IPI(B_next)| >= 0.30` ms).

## Competing explanations

1. **Generalizable contour accommodation:** The frozen `S19A` ridge weight on `s_A` (`beta_A > 0`) transfers to May 2018, reducing MSE on **both** `2018-05-20` and `2018-05-23`, beating 1,000 within-date shifted `A` permutations (`p_shift <= 0.05`), and beating the causal reverse-time future-`A` placebo.
2. **Overfitting / 2014–2016 bout-repertoire artifact (strongest rival):** If the 2014–2016 gain came from specific 2014–2016 bout transitions rather than a general listener response, the frozen `S19A` model will fail to reduce MSE on May 2018, or will be matched/beaten by within-date shifted `A` cues or the future-`A` placebo.

## Pinned inputs and versions

All source files stay outside the repository and are SHA-256 verified before scoring:

- **S19A** (`dswp-2014-2016-retagged-maor-2025.csv`, Assayag, Gero, Paradise & Diamant 2026 / DSWP): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (training only).
- **S01** (`DominicaCodas.csv`, Sharma et al. 2024 / Project CETI / DSWP): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` (training dates only).
- **S04** (27 launch May 2018 `.xls` workbooks, Gubnitsky, Mevorach, Gero, Gruber & Diamant 2025 / DSWP / CETI / Haifa): every workbook SHA-256 verified against `experiments/inputs.sha256` (excluding the 3 overlap-diagnostic duplicate workbooks `sw140b_Coda_19`, `21`, `26`).

## Frozen model and evaluation rules

- **Training fit (frozen on `S19A`):** Construct the exact 409 clean `S19A` triples using the `T-2434` rules (exclude `sw133b`, flag cross-tag duplicates within `<= 2` ms on same date and `nClicks`, require `4 <= nClicks <= 40`, all `ICI > 0.005` s, `0 < dt <= 20` s, most recent `Focal == 0` finishing `<= TsTo(B_next)`). Standardize features `(s_Bprev, ln(mean_ICI_Bprev), ln(n_Bprev), ln(dt))` (and `s_A` for `M1`) using the 409 training triples' mean and SD, and solve ridge regression (`lambda = 1.0`, unpenalized intercept) once to obtain frozen coefficients for `M0` and `M1`.
- **May 2018 (`S04`) parsing:** From sheet 0 of each of the 27 verified `.xls` workbooks, read `Coda size` (col 0), `Focal` (col 1), `IPI [ms]` (col 3), and click `ToA [sec]` (cols `4 .. 4 + n - 1`). Retain rows with `4 <= n <= 40`, `Focal in {0, 1}`, finite click times, and every `ICI_k = ToA_{k+1} - ToA_k > 0.005` s. Compute `s = sum(u_k * (ln(ICI_k) - mean(ln(ICI)))) / sum(u_k^2)` with `u_k = (k - 1) / (m - 1) - 0.5`. Within each workbook (sorted by `ToA_0`), form strictly causal `(B_prev, A, B_next)` triples with `0 < ToA_0(B_next) - ToA_0(B_prev) <= 20.0` s and `A` the most recent `Focal == 0` coda starting `> ToA_0(B_prev)` and finishing `<= ToA_0(B_next)`. Map `sw140a`/`sw140b` to `2018-05-20` and `sw143a` to `2018-05-23`.
- **Primary score:** Equal-date `ΔMSE = mean_d(MSE_M0,d - MSE_M1,d)` across `2018-05-20` and `2018-05-23` (plus pooled `ΔMSE` across all 85 triples and per-tag breakdown).
- **Controls and sensitivities:**
  1. Within-date shifted `A` null (1,000 permutations, seed `20261224`, permuting `s_A` within each date while keeping the frozen `S19A` weights).
  2. Causal reverse-time future-`A` placebo (`A_future`: first `Focal == 0` coda in the same workbook starting `>= ToA_end(B_next)` and `<= ToA_0(B_next) + 20.0` s).
  3. Same-click-count subset (`n_prev == n_next`).
  4. IPI-verified distinct-caller subset (`|IPI(A) - IPI(B_next)| >= 0.30` ms).
  5. Excluding `sw140a` (leaving one tag per date: `sw140b` on `2018-05-20`, `sw143a` on `2018-05-23`).

## Frozen verdict criteria

- **Transfer held (exploratory, 2 dates):** Equal-date `ΔMSE > 0`, both `2018-05-20` and `2018-05-23` positive, within-date shifted `A` null `p_shift <= 0.05`, AND `ΔMSE(A_past) > ΔMSE(A_future)` on the matched reverse-time subset.
- **Transfer failed:** Equal-date `ΔMSE <= 0`, OR pooled `ΔMSE <= 0`, OR `ΔMSE(A_past) <= ΔMSE(A_future)` on the matched reverse-time subset.
- **Inconclusive:** Equal-date and both dates positive and beats future placebo, but `p_shift > 0.05` (insufficient power on 2 dates).

## Verification

Build a primary scorer (`experiments/coda-contour-may-transfer/score.py`) with `--self-test` and a completely independent checker (`experiments/coda-contour-may-transfer/check.py`, zero shared code, no NumPy/pandas) verifying all 29 SHA-256 digests, frozen weights, 85 May triples, and MSEs to `< 1e-9`.
