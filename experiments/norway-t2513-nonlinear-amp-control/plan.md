# Out-of-Run Nonlinear & Nonparametric Amplitude Control Audit of `T-2513` (`S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-t2513-nonlinear-amp-control`
**Stage:** Stage 3 (within-whale biosonar / detector-timing & nonlinear trigger-walk audit; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Parent work:**
- [`research/norway-echo-doublet-tag-audit`](https://github.com/sliday/whales2human/tree/research/norway-echo-doublet-tag-audit) (`44fd3ab39c`): `MIXED_ECHO4_MECHANISM` · `BOTH_SURVIVE_IN_OTHER24`. After excluding `ECHO_4`, **`OTHER_24` (`24`t, `45,621`w, `19`d)** still had `score_raw = +0.03067`, **`mark_ppeak = +0.03417`**, **`mark_sel90 = +0.03355`**, **`0/24` tags positive on `Δp_open` (`−0.0942 dB`, trigger-early time-walk polarity)**, and linear within-half OLS residualization left **`score_resid_both = +0.02055 (p = 0.005)`**.
- [`T-2513`](../../theories/current/buzz-phase-continuity.md) (`51,474`w, `23`d, `primary = +0.03068324`).

## Question & Motivation

Linear within-window residualization (`[1, k, p_k, p_{k+1}, s_k, s_{k+1}]`) can miss **nonlinear** (saturating, cubic, or discontinuous step-threshold) amplitude→timing coupling, while fitting nonlinear functions *inside* a 16-gap half-window overfits degrees of freedom.

To test nonlinear amplitude/energy coupling with **zero run-phase leakage and negligible overfitting (`df / n < 0.002`)**, we use **5-fold run-level cross-validation within each tag** (every run stays intact in one fold) to learn linear, cubic-with-interactions, nonparametric `5×5` bin-table (for discontinuous threshold jumps), and absolute-SPL cubic corrections from the tag's *other* runs — plus a **zero-model, zero-`df` flat-amplitude-parity subset** (`|d_p|, |d_s| <= 0.15 dB` in both halves).

## Prior Inspection Disclosure

We already saw `T-2513` (`+0.03068324`), Iteration 51 linear residualization (`+0.018845`), and Iteration 52 group splits (`OTHER_24` `+0.03067` raw, `+0.02055` linear resid_both, `0/24` `Δp_open > 0`). We have **NOT** computed any cross-validated linear, cubic, nonparametric bin, absolute-SPL cubic, or flat-amplitude-parity `T-2513` scores. **Exploration status:** Exploratory audit on previously studied `S243C` recordings (zero new encounters, zero listener claim).

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` (14 `C_table_*.mat`) | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | `sfromtot`, `ppeak`, `sel90`, `clipped` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` (14 `C_table_*.mat`) | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | `sfromtot`, `ppeak`, `sel90`, `clipped` |

Derived summaries only; zero raw rows or source locators redistributed. `SEED = 20261226`.

## Method (exact `T-2513` windowing & hierarchical weighting)

1. **Windows:** Stored row order, cuts `(0, 0.200] s`, `>= 73` marks & `>= 3.0 s`, trim `±0.500 s`, non-overlapping `34`-mark tiles, all unclipped/finite `ppeak` & `sel90`, gaps in `[0.012, 0.100] s`. Groups: `ALL_28` (`51,474`w, `23`d), **`OTHER_24`** (`45,621`w, `19`d, excluding `ECHO_4 = {sw09_153a, sw16_136a, sw09_142a, sw09_160a}`), and `ECHO_4` (`5,853`w, `4`d).
2. **Pre-detrend & 5-fold run-level CV:** Within each tag, sort distinct run start IDs ascending; assign `fold = run_idx % 5` (all windows of a run share one fold; if a tag has `< 2` runs, skip from CV). For each 16-gap half-window, set `y_det = log(gap) @ Q16`. Define:
   - Half-centered levels: `dp = p − mean(p_half_17)`, `ds = s − mean(s_half_17)`.
   - Absolute levels: `p_k, p_{k+1}, s_k, s_{k+1}` standardized using training-fold mean and SD.
3. **Five CV estimators (all fitted with ridge `λ = 1.0` on training folds only; evaluated on held-out fold, re-detrended by `Q16`, threshold `±0.005`, product `sign_h1 * sign_h2`):**
   - `score_raw`: `y_det` directly (baseline reproducing `T-2513`).
   - `score_cv_linear`: `[z_dp_k, z_dp_{k+1}, z_ds_k, z_ds_{k+1}]` (`4` params).
   - `score_cv_cubic`: `z` clipped to `[-4, +4]`; `[z, z^2, z^3]` for each of the 4 half-centered variables plus `z_dp_k*z_ds_k, z_dp_{k+1}*z_ds_{k+1}, z_dp_k*z_dp_{k+1}, z_ds_k*z_ds_{k+1}` (`16` params).
   - `score_cv_bin`: nonparametric `5×5` joint quantile-bin one-hot ridge (`λ = 1.0`) for `(dp_k, dp_{k+1})` (`25` bins) plus `(ds_k, ds_{k+1})` (`25` bins), using training-fold quintile edges (`[0.2, 0.4, 0.6, 0.8]`) → `50` indicator columns (captures arbitrary discontinuous step-threshold switches!).
   - `score_cv_abs_cubic`: same `16`-param cubic + interaction basis on **absolute** training-standardized `(p_k, p_{k+1}, s_k, s_{k+1})` (captures absolute-SPL threshold crossings!).
4. **Zero-model flat-amplitude subsets (evaluated with `score_raw`, no regression):**
   - `FLAT_AMP_015`: `|d_p1| <= 0.15`, `|d_p2| <= 0.15`, `|d_s1| <= 0.15`, `|d_s2| <= 0.15` dB.
   - `FLAT_AMP_025`: `<= 0.25` dB (sensitivity floor check).
5. **Inference:** Equal weighting (window → run → tag → day; retaining days with `>= 10` runs & `>= 20` windows for primary and `>= 1` run & `>= 1` window noted clearly with `floor_met` flag on sparse subsets). `999` run-wise sign flips (`SEED = 20261226`, `+1` tail; both `p_flip_upper` and `p_flip_2s`), `2,000` day bootstraps (`95%` percentile CI), `LODO`, `LOYO`, and paired `Δ = score_cv − score_raw`.
6. **`G4` Synthetic Calibration (`20` runs × `100` windows = `2,000` windows per plant, `SEED = 20261226`):**
   - `true_alt_indep_amp`: `g = trend * exp(0.12 * (-1)^(i+phase))`, `±1 ms` jitter, indep. `p ~ N(180, 3^2)`, `s = p + 6 + N(0, 1^2)`. Require `score_cv_linear`, `score_cv_cubic`, `score_cv_bin`, `score_cv_abs_cubic` ALL **`>= 0.90`**.
   - `nonlinear_step_timewalk`: non-alternating `trend`, `p = 180 + 5*(-1)^k + N(0, 1^2)`, discontinuous `6 ms` step `t_k -= 0.006 * (p_k > 180)`. Require `score_raw >= 0.70` AND `score_cv_bin <= 0.10`.
   - `saturating_sigmoid_timewalk`: non-alternating `trend`, `p = 180 + 5*(-1)^k + N(0, 1^2)`, smooth saturating `t_k -= 0.006 * tanh((p_k - 180) / 2.5)`. Require `score_raw >= 0.70` AND `score_cv_cubic <= 0.10` AND `score_cv_bin <= 0.10`.

## Frozen Verdicts (primary evaluation on `OTHER_24`, `19` days)

- **`VERDICT_NONLINEAR_CONTROL`:**
  - `SURVIVES_NONLINEAR_CONTROL`: `G4` passes all 3 plants AND `score_cv_cubic`, `score_cv_bin`, and `score_cv_abs_cubic` in `OTHER_24` are ALL `>= 0.020` with `ci95_lo > 0`, `p_flip_upper <= 0.01`, and `min(LOYO) > 0`.
  - `COLLAPSES_UNDER_NONLINEAR_CONTROL`: `G4` `true_alt_indep_amp` passes (`>= 0.90`) AND at least one of `{score_cv_cubic, score_cv_bin, score_cv_abs_cubic}` in `OTHER_24` drops to `<= 0.010` (or `ci95_lo <= 0` or `p_flip_upper > 0.05`) with paired `Δ < 0` (`p_flip_2s <= 0.05`).
  - `PARTIAL_NONLINEAR_ATTENUATION`: otherwise.
- **`VERDICT_FLAT_AMP_SUBSET`:**
  - `FLAT_AMP_SUPPORTS_TIMING`: `FLAT_AMP_015` (`OTHER_24`, `>= 10` days) gives `score_raw >= 0.020`, `ci95_lo > 0`, `p_flip_upper <= 0.01`.
  - `FLAT_AMP_NULL`: `FLAT_AMP_015` (`OTHER_24`, `>= 10` days) gives `score_raw <= 0.010` or `ci95_lo <= 0` or `p_flip_upper > 0.05`.
  - `FLAT_AMP_UNDERPOWERED_OR_MIXED`: otherwise.

## Verification

1. `test_score.py`: 4 synthetic unit tests covering the 3 `G4` plants (true-alt preservation, discontinuous step-threshold collapse under `score_cv_bin`, saturating sigmoid collapse under `score_cv_cubic`/`score_cv_bin`) plus `FLAT_AMP_015` filtering.
2. `check.py`: completely independent verifier (zero imports from `score.py`) recomputing `other24_score_raw`, `other24_cv_linear`, `other24_cv_cubic`, `other24_cv_bin`, `other24_cv_abs_cubic`, `other24_flat015_nwin`, `other24_flat015_score`, and `all28_cv_cubic` to `< 1e-9`.

## Pre-Scoring Note (2026-12-27, before running on `S243C`)

Synthetic unit test verification caught two pre-scoring calibration issues:
1. Fitting trigger time-walk on `log(gap)` produces opposite-sign residuals across sloping halves (`H1` vs `H2`) because physical detector shift `t_k = t_k* - f(p_k, s_k)` is **additive in seconds**. Accordingly, all 4 CV models fit `y_det = 1000.0 * g @ Q16` in **milliseconds** (so `ridge = 1.0` is properly scaled), subtract `0.001 * pred_ms` from the raw gaps `g_corr = np.maximum(g - 0.001 * pred_ms, 1e-4)`, and then run the exact `T-2513` log-gap detrending and `±0.005` scorer on `np.log(g_corr)`.
2. Using `5` (odd) quantile bins straddles the midpoint (`q = 0.4..0.6`) on bimodal alternating amplitudes, mixing upper and lower modes; switching `score_cv_bin` to **`6×6` even quantile bins** (`[1/6, 2/6, 3/6, 4/6, 5/6]`, `72` indicators) places `0.5` as an exact split boundary. And in `G4`, replacing the unphysical noiseless `12 ms` (`±27%`) jump with `S243C`-matched shifts (`-0.003 * (p > 180)` for `step`, `-0.0025 * tanh((p - 180) / 2.5)` for `sigmoid`) plus `T-2513`'s own `±1 ms` uniform jitter gives sharp calibration (`raw = 1.000`, `cv_cubic = -0.0115 / +0.0305`, `cv_bin6 = -0.0205 / +0.0215`, `cv_abs_cubic = -0.0110 / +0.0220`). Zero real `S243C` data was scored prior to this note.
