# Plan: Within-Whale `~500 m` Depth Step and Deep Amplitude-Decoupling Paradox in Norway `S243C` Nyquist (`f = 0.5`) Buzz Alternation

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-nyquist-depth-paradox` · **Base:** `origin/main` `3478322c64`

**One-sentence framing:** Closest prior results are [Iteration 59](https://github.com/sliday/whales2human/tree/research/nyquist-scale-and-depth-ici) (sharp `~500 m` step in `S243C` `nyq_raw` from `+0.41–+0.44` to `+0.125` at `>= 800 m` while `m_amp` rises to `0.273` and `nyq_cv6x6` exceeds `nyq_raw` at `+0.167`), [Iteration 52](https://github.com/sliday/whales2human/tree/research/norway-echo-doublet-tag-audit), [Iteration 50](https://github.com/sliday/whales2human/tree/research/norway-plateau-recharge-vs-doublets), and [`T-2513`](https://github.com/DenisSergeevitch/whales2human/pull/2513); all reuse the same `S101B × S243C` encounters (`28` tags / `23` dates, exploratory), and we distinguish between-whale composition, echo-vs-recharge phase polarity, acoustic-level/duration confounding, and fixed-delay vs proportional short-gap scaling.

## Hypotheses

1. **H1 (`WITHIN_WHALE_STEP` vs `COMPOSITION_OR_ERA_DRIVEN`):** Is the `~500 m` drop in `nyq_raw` (and `nyq_cv6x6`) present strictly **within the same deployments** spanning `< 450 m` to `> 550 m` (and `< 450 m` to `>= 800 m`), and in both `2008–2009` (`data_sheet_2.zip`) and `2016–2017` (`data_sheet_3.zip`) as well as `OTHER_24`?
2. **H2 (`PHASE_FLIP_OR_DECOUPLING` vs `AMPLITUDE_COVARIANCE_FLAT`):** Why does `m_amp` rise from `0.207–0.220` (`< 500 m`) to `0.273` (`>= 800 m`) while `nyq_raw` falls to `+0.125` and `nyq_cv6x6` rises *above* `nyq_raw` (`+0.167`)? Test whether the signed Nyquist phase coupling (`phi_ici_ppeak`, `phi_ici_sel90`, `phi_ici_dur`) and signed amplitude contrasts (`dp_start`, `dp_end` in dB) weaken, decouple, or flip polarity from `< 500 m` to `>= 500 m` / `>= 800 m`.
3. **H3 (Acoustic-level & kinematics confounding):** Does `depth_km` survive expanded joint 7-predictor within-day OLS adding `med_ppeak_10db`, `med_dur_10db` (`sel90 - ppeak`), and `log_head_var` alongside Iteration 59's 4 predictors (`depth_km`, `log_ici`, `log_pitch_var`, `log_odba`)?
4. **H4 (`PROPORTIONAL_SCALING` vs `FIXED_DELAY_GAP`):** On high-Nyquist alternating windows (`nyq_raw > 1.0`), does the short-phase gap `t_short_ms` scale proportionally with `t_long_ms` (`d log t_short / d log t_long ≈ 1`) or remain constant in ms (`≈ 0`, fixed-delay echo/deadtime)?

## Inputs & Rules (copied verbatim from Iteration 59)

- **`S101B` (`Data_Sheet_1.ZIP`):** SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`. Read `IsojunnoMiller_2018_btab.csv` only; **never load `IsojunnoMiller_2018_data.Rd`.** Keep rows with finite non-NA `sfromtot`, `duration`, `pitch_var` (matching Iteration 59's exact `51,449` windows). Read `head_var` (NaN if missing/NA; excluded only from the 7-predictor OLS). Also record `buzztype`.
- **`S243C` (`data_sheet_2.zip`, `data_sheet_3.zip`):** SHA-256 `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` and `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`. Read `sfromtot`, `ppeak`, `sel90`, `clipped` only.
- **Windowing:** Break runs at gaps `<= 0` or `> 0.200 s`; require `>= 73` clicks and `>= 3.0 s`; trim `0.500 s` at each end; non-overlapping `34`-click (`33`-gap) windows stepped by `34`; require all `34` clicks `clipped == 0` and finite `ppeak`, `sel90`; require all `33` gaps in `[0.012, 0.100] s`; match window midpoint `tm = 0.5 * (t[idx] + t[idx+33])` inside `[sfromtot, sfromtot + duration]`.
- **Two disjoint halves:** Half 1 = gaps `0..15` (`16` gaps), start clicks `0..15`, end clicks `1..16`. Half 2 = gaps `17..32` (`16` gaps), start clicks `17..32`, end clicks `18..33`.
- **Detrending & Nyquist spectrum:** Quadratic projection `Q16_QUAD` on `x = linspace(-1, 1, 16)`, `D_QUAD = [1, x, x^2]`. `nyq_raw = sp[:, 7] - sp[:, 6]`, `s2_raw = sp[:, 1]` averaged over both halves. `nyq_cv6x6` uses the exact 5-fold run-grouped `6 x 6` binned quantile residualization with `RIDGE_LAMBDA = 1e-6` from Iteration 59. `m_amp = max(|mean(ppeak[::2]) - mean(ppeak[1::2])|, |mean(sel90[::2]) - mean(sel90[1::2])|)`.
- **`ECHO_4`:** `{"sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"}`. `OTHER_24` excludes `ECHO_4`.
- **Eras:** `DS2_0809` = tags from `data_sheet_2.zip` (`sw08_*`, `sw09_*`); `DS3_1617` = tags from `data_sheet_3.zip` (`sw16_*`, `sw17_*`).
- **Day/tag/run equal weighting:** Identical to Iteration 59 (`vdays` with `>= 10` tags? No: `>= 10` total runs or `>= 20` windows: exact code copied from Iteration 59 `make_weights_s243c`: `sum(len(t) for t in by_day[d].values()) >= 10 and sum(len(ii) ...) >= 20`).

## Exact New Metrics

1. **Quadratic-projected Nyquist unit phasor:** `u16[k] = (-1)^k / 4.0` (`k = 0..15`), `u16_q = Q16_QUAD @ u16`, normalized to unit L2 norm. For any length-16 vector `v`, `c_nyq(v) = (u16_q . (Q16_QUAD @ v)) / ||Q16_QUAD @ v||` (NaN if `||Q16_QUAD @ v|| < 1e-12`).
2. **Signed Nyquist phase couplings (each in `[-1, +1]`, averaged across both halves):**
   - `phi_ici_ppeak = c_nyq(log g) * c_nyq(p_start)`
   - `phi_ici_sel90 = c_nyq(log g) * c_nyq(s_start)`
   - `phi_ici_dur   = c_nyq(log g) * c_nyq(s_start - p_start)`
   - `phi_ppeak_dur = c_nyq(p_start) * c_nyq(s_start - p_start)`
   - Sign convention: **`LAGGING_ECHO`** (`strong -> SHORT -> weak -> LONG`) gives **`phi_ici_ppeak < 0`**, **`dp_start < 0`**, **`dp_end > 0`**. **`STRONG_THEN_LONG`** (recharge or time-walk) gives **`phi_ici_ppeak > 0`**, **`dp_start > 0`**, **`dp_end < 0`**.
3. **Signed Long-minus-Short amplitude/duration contrasts (dB, averaged across both halves):**
   - Let `sgn = +1` if `u16_q . (Q16_QUAD @ log g) >= 0` else `-1`.
   - `dp_start_lms = sgn * (mean(p_start[::2]) - mean(p_start[1::2]))`
   - `dp_end_lms   = sgn * (mean(p_end[::2])   - mean(p_end[1::2]))`
   - `ds_start_lms = sgn * (mean(s_start[::2]) - mean(s_start[1::2]))`
   - `ddur_start_lms = sgn * (mean(dur_start[::2]) - mean(dur_start[1::2]))`
4. **Short-phase vs Long-phase ICI (ms, averaged across both halves):**
   - For each half, if `sgn > 0`, `t_long_ms = 1000 * median(g[::2])`, `t_short_ms = 1000 * median(g[1::2])`; else swapped.
   - `ratio_ls = t_long_ms / t_short_ms`.
   - On high-Nyquist windows (`nyq_raw > 1.0`), fit within-day weighted OLS slope `beta_scale = d(log t_short_ms) / d(log t_long_ms)` (day-bootstrapped, `2,000` reps, seed `20261227`), separately for `ALL`, `< 500 m`, and `>= 500 m`.
5. **Within-deployment paired depth contrasts (`deep - shallow`):**
   - **Pair A (`500 m`):** deployments with `>= 10` windows at `depth < 0.45 km` and `>= 10` windows at `depth > 0.55 km`. Equal weight per qualifying deployment; within each deployment-stratum, equal weight per run (then window). Report mean `Δ`, median `Δ`, `n_neg / n_deps`, exact/Monte-Carlo two-sided sign-flip `p_flip` (`10,000` flips, seed `20261227`), and `95%` deployment-bootstrap CI (`2,000` reps).
   - **Pair B (`800 m`):** same with `depth < 0.45 km` vs `depth >= 0.80 km` (`>= 10` windows each).
   - Evaluated for `nyq_raw`, `nyq_cv6x6`, `m_amp`, `phi_ici_ppeak`, `phi_ici_sel90`, `phi_ici_dur`, `phi_ppeak_dur`, `dp_start_lms`, `dp_end_lms`, `ddur_start_lms`, `t_short_ms`, `t_long_ms`, `ratio_ls`, `s2_raw`.
   - Also compute Pair A separately for `OTHER_24`, `DS2_0809`, `DS3_1617`, and depth-bin summaries for `< 0.25`, `0.25–0.50`, `0.50–0.80`, `>= 0.80 km` plus `buzztype` summaries.
6. **Expanded 7-predictor joint within-day OLS:** `depth_km`, `log_ici`, `med_ppeak_10db` (`(median(ppeak) - 160)/10`), `med_dur_10db` (`median(sel90 - ppeak)/10`), `log_pitch_var` (`log(pitch_var + 1e-4)`), `log_head_var` (`log(head_var + 1e-4)`), `log_odba` (`log(odba_rms)`).

## Frozen Decision Rules

- **`verdict_step`:**
  - `WITHIN_WHALE_STEP_CONFIRMED` if Pair A `nyq_raw` has mean `Δ <= -0.10`, `95%` CI upper `< 0`, `p_flip < 0.01`, AND `OTHER_24`, `DS2_0809`, and `DS3_1617` all have negative mean `Δ`.
  - `COMPOSITION_OR_ERA_DRIVEN` if Pair A `nyq_raw` `95%` CI includes `0` or either era has positive mean `Δ`.
  - Else `MIXED_WITHIN_WHALE_STEP`.
- **`verdict_paradox`:**
  - `PHASE_FLIP_OR_DECOUPLING` if Pair A `phi_ici_ppeak` OR `phi_ici_sel90` has `95%` CI excluding `0` with `p_flip < 0.01` AND shifts toward `<= 0` at deeper depth (reduced or reversed coupling explaining `cv6x6 > nyq_raw` at `>= 800 m`).
  - `AMPLITUDE_COVARIANCE_FLAT` if both `phi_ici_ppeak` and `phi_ici_sel90` Pair A `95%` CIs include `0`.
  - Else `PHASE_STRENGTHENS_OR_MIXED`.
- **`verdict_scaling`:**
  - On `ALL_28` high-Nyquist (`nyq_raw > 1.0`) windows: `PROPORTIONAL_SCALING` if `beta_scale` `95%` CI lower `> 0.50`; `FIXED_DELAY_GAP` if upper `< 0.30`; else `INTERMEDIATE_SCALING`.

## Abstentions & Scope Limits

- Reused exploratory `S101B × S243C` data; Stage 3 within-whale biosonar/detector audit only; zero listener claim; no discovery or progress-bar change.
- Zero raw data rows redistributed; zero `.Rd` objects loaded.
- Synthetic unit tests (`test_score.py`, `4` tests covering `G4` echo/recharge/white-noise sign checks, quadratic phasor invariance, fixed-vs-proportional `beta_scale`, and within-deployment paired sign-flip) and an independent zero-import `check.py` verifier (`MAX ABS DIFF < 1e-12`).
