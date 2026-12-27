# Plan: Conservation Test of `terminal_duration_s → post_buzz_pause_s`, `comeback_buzz` Forecast, and Out-of-Time `CETI 2024` Transfer (`S590Z`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/s590z-terminal-pause-and-comeback` · **Base:** `origin/main` `81067e6ee9`

**One-sentence framing:** Closest prior result is [Iteration `s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics) (which found opposing downstream pause slopes for `plateau_duration_s` `+0.0646` vs `terminal_duration_s` `-0.1421` in `S590Z` `DSWP 2014–2018`, zero listener claim); we reuse `S590Z` (`DSWP 2014–2018`, `20` individuals, `243` dives → held-out `CETI 2024`, `13` units; `D001..` never deanonymized) to distinguish (1) mechanical fixed-refractory-timer stealing (`terminal + post_buzz_pause` flat) from a true post-terminal shortening, (2) acoustic-phase prediction of patch revisit (`comeback_buzz`), and (3) zero-tuning transfer to `CETI 2024` `post_buzz_pause_s`, `time_to_next_buzz_s`, and `Δstraightness_10m / 20m`.

## Inputs & Rules

- **`S590Z` (Zaffina et al. 2026, CC BY 4.0; `D001..` deployment IDs never deanonymized):**
  - `buzz_events.csv`: SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a` (`3,686` rows, `20` individuals, `243` dives).
  - `ceti2024_buzz_features.csv`: SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27` (`336` rows, `13` units).
- **Equal cluster weighting:** Equal weight per `individual_id` in DSWP (`20` clusters) and per `unit_id` in CETI 2024 (`<= 13` clusters). Cluster-bootstrapped `95%` CIs (`2,000` reps, seed `20261227`) + LOIO (leave-one-individual/unit-out) ranges.

## Part 1 — Exact Raw-Seconds Conservation Test (`DSWP 2014–2018`)

Keep rows with finite non-negative `ramp_up_duration_s`, `plateau_duration_s`, `terminal_duration_s`, `post_buzz_pause_s`, `avg_depth_m`, `avg_speed_3d_m_s`, `avg_roll_speed_deg_s` (and `post_buzz_pause_s <= 60.0 s` for raw-seconds robustness; report unfiltered `post_buzz_pause_s` sensitivity too).
- Fit within-`individual_id` FE weighted OLS (plus `dive_id` FE sensitivity!) with predictors `(ramp_up_duration_s, plateau_duration_s, terminal_duration_s, avg_depth_m, avg_speed_3d_m_s, avg_roll_speed_deg_s)` on:
  1. `post_buzz_pause_s` (`beta_p` in **s/s** — note `s/s` is exact linear conservation!)
  2. `from_plateau_end_s = terminal_duration_s + post_buzz_pause_s` (`beta_tot = 1 + beta_p` exactly!)
  3. `log_pause = log(post_buzz_pause_s + 0.1)` and `log_from_plat_end = log(terminal_duration_s + post_buzz_pause_s + 0.1)`
  4. Consecutive same-dive buzzes (`next_start - cur_start <= 600 s`, `next_start - cur_end >= 0`): `time_to_next_buzz_s = next_start - cur_start` and `log_time_to_next = log(time_to_next_buzz_s)` (matching CETI's `time_to_next_buzz_s`!).

## Part 2 — Acoustic Phase → `comeback_buzz` (`DSWP 2014–2018`)

On all DSWP rows with finite acoustic & kinematic covariates (and `reference_comeback == False` sensitivity so the anchor buzz itself is excluded):
- Fit within-`individual_id` FE weighted linear probability model predicting `comeback_buzz ∈ {0, 1}` from z-scored `log1p(ramp_up)`, `log1p(plateau)`, `log1p(terminal)`, `median_click_rate_hz`, `max_click_rate_hz`, controlling for `avg_depth_m`, `avg_speed_3d_m_s`, `avg_roll_speed_deg_s`, and `vertical_direction_before` (binary `±1.0` indicator `vdb_pos = 1[val > 0]`; *dated pre-scoring note 2026-12-27: encoded as single indicator after confirming values are strictly `{'1.0', '-1.0'}` before viewing any outcome*). Also test `log(post_buzz_pause_s + 0.1)` separately.

## Part 3 — Zero-Tuning Out-of-Time Transfer to `CETI 2024`

On `ceti2024_buzz_features.csv`, define `post_ramp_s = max(buzz_duration_s - ramp_up_duration_s, 0.0)` and fit within-`unit_id` FE weighted OLS (predictors: `log1p(ramp_up_duration_s)`, `log1p(post_ramp_s)`, `depth_mean_m`; plus raw-seconds conservation check of `post_ramp_s` on `post_buzz_pause_s` and `post_ramp_s + post_buzz_pause_s`!) predicting:
1. `post_buzz_pause_s` (`<= 60 s`) and `post_ramp_s + post_buzz_pause_s` (and `log(post_buzz_pause_s + 0.1)`)
2. `log(time_to_next_buzz_s)` (`time_to_next_buzz_s > 0` and `<= 600 s`) — comparing `ramp_up` vs `post_ramp` directly against DSWP!
3. `Δstraightness_10m = straightness_after_10m - straightness_before_10m` and `Δstraightness_20m` (rows with finite kinematics & straightness).

## Frozen Decision Rules

- **`verdict_conservation` (DSWP `terminal_duration_s`, raw seconds, `post_buzz_pause_s <= 60 s`, `individual_id` FE):**
  - `FIXED_REFRACTORY_TIMER` if `beta_p` `ci95[1] < 0` AND `beta_tot` `ci95` includes `0` (`beta_p ≈ -1.0 s/s`).
  - `TRUE_SHORTENING_AFTER_TERMINAL` if `beta_tot` `ci95[1] < 0` (meaning `beta_p < -1.0 s/s`).
  - `PARTIAL_COMPENSATION` if `beta_p` `ci95[1] < 0` AND `beta_tot` `ci95[0] > 0`.
  - Else `NO_TERMINAL_PAUSE_EFFECT`.
- **`verdict_comeback` (DSWP `comeback_buzz`):**
  - `PHASE_PREDICTS_COMEBACK` if any of `log1p(ramp_up)`, `log1p(plateau)`, or `log1p(terminal)` has `ci95` strictly excluding `0` AND same sign in LOIO range.
  - Else `NO_PHASE_COMEBACK_SIGNAL`.
- **`verdict_ceti_transfer` (`CETI 2024` `log(time_to_next_buzz_s)`):**
  - `TRANSFERRED` if `log1p(ramp_up)` and `log1p(post_ramp)` keep the **same** sign as DSWP's `log(time_to_next_buzz_s)` AND the dominant predictor's `ci95` excludes `0`.
  - Else `NOT_TRANSFERRED_OR_UNDERPOWERED`.

## Verification & Scope Limits

- Reused `S590Z` data; Stage 3 within-whale foraging timing/kinematics only; zero listener claim; `D001..` never deanonymized; no discovery or progress-bar change; zero raw rows redistributed.
- `test_score.py` (`4` synthetic tests: exact `beta_tot = 1 + beta_p` conservation identity, fixed-timer recovery, `comeback_buzz` FE recovery, CETI `Δstraightness` recovery).
- Independent zero-import `check.py` verifier (`MAX ABS DIFF < 1e-12`).
