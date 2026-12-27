# Plan: Vertical Reversal, Next-Buzz Depth Jump (`|Δdepth|`), and Cross-Phase Carryover (`k → k+1`) in `S590Z`

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/s590z-buzz-phase-carryover` · **Base:** `origin/main` `333bbce3d6`

**One-sentence framing:** Closest prior result is [Iteration 63](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback) (which showed `PARTIAL_COMPENSATION`: `plateau_duration_s` lengthens `post_buzz_pause_s` `+0.1729 s/s` and `log(time_to_next_buzz_s)` `+0.3157`, while `terminal_duration_s` shortens `post_buzz_pause_s` `-0.2161 s/s`); we reuse `S590Z` (`DSWP 2014–2018`, `20` individuals, `243` dives → held-out `CETI 2024`, `13` units; `D001..` never deanonymized) to distinguish patch-hold / turnaround (`turn_around`, smaller `|Δdepth|`) and quick re-attempt (`term_k → ramp_{k+1} < 0`) from slow bout-state self-autocorrelation (`k → k+1` diagonal).

## Inputs & Rules

- **`S590Z` (Zaffina et al. 2026, CC BY 4.0; `D001..` deployment IDs never deanonymized):**
  - `buzz_events.csv`: SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a` (`3,686` rows, `20` individuals, `243` dives).
  - `ceti2024_buzz_features.csv`: SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27` (`336` rows, `13` units).
- **Consecutive same-dive pairs (`k → k+1`):**
  - DSWP: sort by `deployment_buzz_start_s` within `(individual_id, dive_id)`; keep pairs with `0 < start_{k+1} - start_k <= 600.0 s` and `start_{k+1} - end_k >= 0.0`.
  - CETI 2024: sort by `buzz_order_in_dive` within `(unit_id, dive_id)`; keep pairs with `buzz_order_{k+1} == buzz_order_k + 1` and `0 < time_to_next_buzz_s_k <= 600.0 s`.
- **Weighting & uncertainty:** Equal weight per `individual_id` (DSWP) or `unit_id` (CETI 2024); cluster-bootstrapped `95%` CIs (`2,000` reps, seed `20261227`) + LOIO (leave-one-cluster-out) ranges.

## Part 1 — Vertical Reversal (`turn_around`) & Stratified Pause Test (DSWP)

- Define `turn_around = 1[vertical_direction_after != vertical_direction_before]` (both values strictly `±1.0`).
- Fit within-`individual_id` FE weighted LPM (plus `dive_id` FE sensitivity!) predicting `turn_around` from z-scored `log1p(ramp_up)`, `log1p(plateau)`, `log1p(terminal)`, controlling for z-scored `avg_depth_m`, `avg_speed_3d_m_s`, `avg_roll_speed_deg_s`, and `|pre_buzz_vertical_velocity_m_s|`.
- Sensitivity check on `post_buzz_pause_s` (raw s, `<= 60 s`, `individual_id` FE) stratified by `turn_around == 1` vs `turn_around == 0` using Iteration 63's exact 6 predictors (`ramp_s, plat_s, term_s, depth_m, speed_3d, roll_deg`).

## Part 2 — Next-Buzz Depth Jump `log1p(|depth_{k+1} - depth_k|)` (DSWP → `CETI 2024`)

- DSWP 3-phase: predict `log1p(|depth_{k+1} - depth_k|)` from `(log1p(ramp_k), log1p(plat_k), log1p(term_k), depth_k, log(ttnb_k))` within `individual_id` FE (also without `log(ttnb_k)` to show how much wait-time explains).
- DSWP 2-phase vs `CETI 2024` 2-phase (zero tuning): predict `log1p(|depth_{k+1} - depth_k|)` from `(log1p(ramp_k), log1p(post_ramp_k), depth_k, log(ttnb_k))`, where `post_ramp = max(buzz_duration_s - ramp_up_duration_s, 0)`.

## Part 3 — Cross-Phase Carryover Matrix (`k → k+1`, DSWP `3×3` & CETI `2×2`)

- DSWP: predict each of `log1p(ramp_{k+1})`, `log1p(plat_{k+1})`, `log1p(term_{k+1})` from `(log1p(ramp_k), log1p(plat_k), log1p(term_k), depth_k, log(ttnb_k))` within `individual_id` FE (plus `dive_id` FE sensitivity!).
- CETI 2024: predict `log1p(ramp_{k+1})`, `log1p(post_ramp_{k+1})` from `(log1p(ramp_k), log1p(post_ramp_k), depth_k, log(ttnb_k))` within `unit_id` FE.

## Frozen Decision Rules

- **`verdict_turn` (DSWP `turn_around`, `ind` FE):**
  - `PHASE_PREDICTS_TURN` if any of `z_log1p_ramp`, `z_log1p_plat`, or `z_log1p_term` has `ci95` excluding `0` AND same sign across LOIO range.
  - Else `NO_PHASE_TURN_SIGNAL`.
- **`verdict_depth_jump` (DSWP `log1p(|Δdepth|)` controlling for `log(ttnb)`):**
  - `PATCH_HOLD_BY_PHASE` if `log1p(plat_k)` OR `log1p(term_k)` has `ci95[1] < 0` (longer phase → stays closer in depth on next buzz even after wait time!).
  - `PHASE_INCREASES_JUMP` if either has `ci95[0] > 0`.
  - Else `NO_PHASE_DEPTH_JUMP`.
- **`verdict_carryover` (DSWP `3×3` matrix):**
  - `QUICK_REATTEMPT_SWITCH` if `term_k → ramp_{k+1}` has `ci95[1] < 0`.
  - `SELF_AUTOCORRELATION_ONLY` if at least 2 diagonal terms have `ci95[0] > 0` while `term_k → ramp_{k+1}` spans `0`.
  - Else `MIXED_CARRYOVER`.

## Verification & Scope Limits

- Reused `S590Z` data; Stage 3 within-whale foraging sequence structure only; zero listener claim; `D001..` never deanonymized; no discovery or progress-bar change; zero raw rows redistributed.
- `test_score.py` (`4` synthetic tests: `turn_around` FE recovery, `|Δdepth|` wait-control recovery, `3×3` diagonal vs cross-switch recovery, pair sorting boundary check).
- Independent zero-import `check.py` verifier (`MAX ABS DIFF < 1e-12`).
