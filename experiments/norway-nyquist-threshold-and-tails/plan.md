# Plan: Threshold-vs-Linear Depth Shape and Extreme-ICI Polarity Reversal in Norway `S243C` Nyquist (`f = 0.5`) Buzz Alternation

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-nyquist-threshold-and-tails` · **Base:** `origin/main` `b01425c61b`

**One-sentence framing:** Closest prior result is [Iteration 60](https://github.com/sliday/whales2human/tree/research/norway-nyquist-depth-paradox) (which confirmed a within-whale `~500 m` drop in `S243C` `nyq_raw`, proportional scaling, and `STRONG_THEN_LONG` polarity overall, while surfacing a post-hoc negative `dp_start_lms` at `< 18 ms` and `>= 32 ms` in high-Nyquist windows); we reuse the same `S101B × S243C` encounters (`28` tags / `23` dates / `6` years, exploratory) to distinguish (1) a sharp `~500 m` step from a smooth linear pressure gradient via leave-one-day-out (LODO) MSE, and (2) outlier/`ECHO_4`-driven tail polarity reversals from genuine `LAGGING_ECHO` polarity at `< 18 ms` and `>= 32 ms`.

*Label clarification note:* `data_sheet_2.zip` covers `2005–2010` (`sw05`, `sw08`, `sw09`, `sw10`), not just `2008–2009`; Iteration 60's informal key `DS2_0809` refers to that exact `2005–2010` archive (`DS2_0510` here, identical files and counts).

## Inputs & Rules (copied verbatim from Iteration 60)

- **`S101B` (`Data_Sheet_1.ZIP`):** SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`. Read `IsojunnoMiller_2018_btab.csv` only; **never load `IsojunnoMiller_2018_data.Rd`.** Keep rows with finite non-NA `sfromtot`, `duration`, `pitch_var`.
- **`S243C` (`data_sheet_2.zip`, `data_sheet_3.zip`):** SHA-256 `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` and `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`. Read `sfromtot`, `ppeak`, `sel90`, `clipped` only.
- **Windowing, detrending, `nyq_raw`, `nyq_cv6x6`, `m_amp`, `phi_ici_ppeak`, `dp_start_lms`, `ds_start_lms`, `ddur_start_lms`, `ECHO_4`, `OTHER_24`, and `make_weights_s243c`:** Exact definitions copied verbatim from Iteration 60 (`51,449` windows, `28` tags, `23` dates; `2` clipped windows skipped).

## Part 1 — Sharp `~500 m` Threshold vs Linear Depth Gradient (LODO Within-Day Models)

1. **`100 m` depth-bin profile (`ALL_28` and `OTHER_24`):** Fixed bins `[0, 0.1), [0.1, 0.2), ..., [0.9, 1.0), [1.0, inf)` km (`make_weights_s243c` inside each bin; report `n_windows`, `n_days`, `nyq_raw`, `nyq_cv6x6`, `m_amp`, `phi_ici_ppeak`, `med_ici_ms`).
2. **Exact LODO within-day model comparison (`nyq_raw` and `nyq_cv6x6`, controlling for `log_ici`):**
   - For each held-out day `d_out` among the `23` valid days (`w_all > 0`):
     - Center `y` and every predictor `X` within each **training** day using day-normalized `w_all`.
     - Fit weighted OLS coefficients `beta` on the `22` training days (zero leakage of `d_out`).
     - On `d_out`, center `y_out` and `X_out` by `d_out`'s weighted mean (pure within-day prediction — testing strictly how well the *slope/step* predicts within-day depth variation on an unseen day!) and compute weighted squared error `SE(d_out)`.
   - Models (all include `log_ici` as baseline covariate; also report depth-only variants without `log_ici`):
     - `M0_BASE`: `log_ici` only (or `0` for depth-only).
     - `M1_LINEAR`: `log_ici + depth_km`.
     - `M2_STEP(c)`: `log_ici + 1[depth_km >= c]` for `c in {0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70}`.
     - `M3_LIN_STEP_050`: `log_ici + depth_km + 1[depth_km >= 0.50]`.
   - Compare models using total weighted LODO `MSE`, `ΔMSE = MSE(M0) - MSE(M)`, and paired per-day MSE improvement `d_mse_i = SE_M1(d_i) - SE_M2_best(d_i)` with `2,000` day-bootstrap `95%` CI (seed `20261227`). Also report full-sample within-day OLS coefficients & `day_ci95` for `M3_LIN_STEP_050`.
3. **Per-year Pair A breakdown (`2005, 2008, 2009, 2010, 2016, 2017`):** Report qualifying deployment counts and `deep − shallow` `nyq_raw`, `nyq_cv6x6`, `phi_ici_ppeak` for each year (using `< 450 m` vs `> 550 m`, `>= 10` windows per stratum).

## Part 2 — High-Nyquist Extreme-ICI `dp_start_lms` Polarity Reversal (`< 18 ms` and `>= 32 ms`)

On high-Nyquist windows (`nyq_raw > 1.0`, `11,324`w / `22`d), evaluate all 4 fixed `med_ici` bins (`< 18`, `18–24`, `24–32`, `>= 32 ms`) across `ALL_28`, `OTHER_24`, and `ECHO_4`:
- Weighted mean `dp_start_lms` (with `2,000` day-bootstrap `95%` CI), weighted median `dp_start_lms`, `5–95%` winsorized weighted mean `dp_start_lms`, weighted mean `ds_start_lms`, weighted mean `phi_ici_ppeak`, weighted fraction with `phi_ici_ppeak < 0` (`frac_echo_pol`), weighted fraction with `dp_start_lms < 0` (`frac_dp_neg`), and top-3 contributing tags by `|w_i * dp_start_lms_i|` in `< 18 ms` and `>= 32 ms`.
- Stratify `dp_start_lms` (weighted mean & median) by `m_amp` band: `<= 0.50 dB`, `(0.50, 1.50] dB`, `> 1.50 dB`.
- Also report the same `ALL_28` vs `OTHER_24` `dp_start_lms` mean/median check on `ALL` windows (not restricted to `nyq_raw > 1.0`) for comparison.

## Frozen Decision Rules

- **`verdict_shape` (on `ALL_28` `nyq_raw` controlling for `log_ici`):**
  - `SHARP_STEP_AT_500M` if the best step threshold `c* in {0.40, 0.45, 0.50, 0.55, 0.60}` has lower LODO MSE than `M1_LINEAR` with `day_ci95[0] > 0` for `SE(M1) - SE(M2(c*))`, AND in `M3_LIN_STEP_050` the step coefficient has `day_ci95[1] < 0`.
  - `LINEAR_DEPTH_GRADIENT` if `MSE(M1_LINEAR) <= min_c MSE(M2_STEP(c))`, OR in `M3_LIN_STEP_050` `depth_km` has `day_ci95[1] < 0` while `step_050` `day_ci95` includes `0`.
  - Else `SMOOTH_OR_MIXED_STEP`.
- **`verdict_lt18` and `verdict_ge32` (on `OTHER_24` high-Nyquist windows):**
  - `ROBUST_ECHO_POLARITY` if `dp_start_lms` weighted mean `day_ci95[1] < 0` AND weighted median `< 0` AND `frac_echo_pol > 0.55`.
  - `OUTLIER_OR_ECHO4_DRIVEN` if `OTHER_24` `dp_start_lms` weighted mean `day_ci95` includes `0` or mean `>= 0`, OR weighted median `>= 0` while mean `< 0`.
  - Else `MIXED_TAIL_REVERSAL`.

## Verification & Scope Limits

- Reused exploratory `S101B × S243C` data; Stage 3 within-whale biosonar/detector audit only; zero listener claim; no discovery or progress-bar change; zero raw rows redistributed; zero `.Rd` loaded.
- `test_score.py` (`4` synthetic tests: step vs linear LODO recovery, exact weighted median/winsorized mean, outlier-vs-consistent tail reversal, LODO zero-leakage invariance).
- Independent zero-import `check.py` verifier (`MAX ABS DIFF < 1e-12`).
