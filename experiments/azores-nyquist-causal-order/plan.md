# Plan: Causal Temporal Order and Ecological Context of Within-Buzz Calm-Gliding Nyquist (`f = 0.5`) Coupling in Azores (`sw17_196a`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/azores-nyquist-causal-order` · **Base:** `origin/main` `f6a13f10aa`

**One-sentence framing:** Closest prior results are [Iteration 59](https://github.com/sliday/whales2human/tree/research/nyquist-scale-and-depth-ici) (showing `98%` of Azores `sw17_196a`'s calm-gliding Nyquist `f = 0.5` coupling lives strictly *within* buzzes: `win_log_pitch_rate_rel = -0.3010, p = 0.005`) and [Iteration 57](https://github.com/sliday/whales2human/tree/research/azores-nyquist-mechanism); we reuse the same `N = 1` whale (`26` scored dives, `108` buzzes, exploratory, zero listener claim) to test whether calm gliding **precedes**, **coincides with**, or **follows** the Nyquist spike (`τ ∈ {-2, -1, 0, +1, +2} s`), and whether prey echo proximity, seabed proximity, or day/night explains the within-buzz coupling.

## Inputs & Rules (copied verbatim from Iteration 59)

- **`S-AZORES-ECHO` / `S744A` (Dryad v1, `doi:10.5061/dryad.tqjq2bvwg`, CC0 1.0):**
  - `sw17_196a_buzz.mat`: SHA-256 `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2`
  - `sw17_196a_dive.mat`: SHA-256 `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`
  - `sw17_196a_echo.mat`: SHA-256 `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf`
- **Windowing & spectrum:** Primary click list `CLbz60`; sensitivity `CLbz`. Break runs at gaps `<= 0` or `> 0.200 s`; require `>= 73` clicks and `>= 3.0 s`; trim `0.500 s` at each end; non-overlapping `34`-click (`33`-gap) windows stepped by `34`; require all `33` gaps in `[0.012, 0.100] s`. Quadratic-detrended `Q16_QUAD` Nyquist spike `nyq_spike = 0.5 * ((S1_8 - S1_7) + (S2_8 - S2_7))` and `s2_raw = 0.5 * (S1_2 + S2_2)`. Equal weight per dive, then run, then window (`make_weights_az`). Window midpoint `tm = 0.5 * (times[idx] + times[idx + 33])`.

## Part 1 — Fixed `1.0 s` Lagged Causal Order (`τ ∈ {-2, -1, 0, +1, +2} s`)

For each window midpoint `tm` and lag `τ ∈ {-2.0, -1.0, 0.0, +1.0, +2.0}` s, slice `dive` sensor arrays over `[tm + τ - 0.5, tm + τ + 0.5]` (requiring `>= 10` finite samples; NaN otherwise):
- `lpr(τ) = log(mean(|diff(pitch_deg)|) * fs + 1e-4)`
- `abs_vs(τ) = |mean(diff(depth_m)) * fs|`
- Within-buzz relative versions `lpr_rel(τ)` and `abs_vs_rel(τ)` subtract each buzz's own finite mean at that lag `τ`.
- Compute within-dive slopes `beta(τ)` (`2,000` dive bootstraps, seed `20261227`), paired forward-minus-reverse differences `Δ_1 = beta(-1) - beta(+1)` and `Δ_2 = beta(-2) - beta(+2)`, and paired `Δ_0m1 = beta(0) - beta(-1)` and `Δ_0p1 = beta(0) - beta(+1)`.
- Also fit **joint 3-lag within-dive OLS** of `nyq_spike` on `(lpr(-1), lpr(0), lpr(+1))` and on `(lpr_rel(-1), lpr_rel(0), lpr_rel(+1))` (rows finite at all 3 lags).

## Part 2 — Within-Buzz Kinematics (`τ = 0`, `1.0 s` box) & Joint 4-Predictor OLS

At `τ = 0` (`[tm - 0.5, tm + 0.5]`):
- `abs_pitch_deg = mean(|pitch_deg|)`
- `pitch_deg = mean(pitch_deg)`
- `log_pitch_acc = log(mean(|diff(pitch_deg, n=2)|) * fs^2 + 1e-4)`
- `log_ici = log(median(gaps))`
- Fit univariable within-dive & within-buzz slopes, plus **joint 4-predictor within-dive OLS** on `(lpr(0), abs_vs(0), abs_pitch_deg(0), log_ici)`.

## Part 3 — Diurnal, Bottom Proximity, & Prey Echo Context (`sw17_196a_echo.mat`)

- `diurnal`: `'day'` vs `'night'` (from `buzz.diurnal`).
- `bottom_bin`: `near_bottom` (`bottom_dist < 0.133 s`), `off_bottom` (`bottom_dist >= 0.133 s`), `unknown_bottom` (non-finite). *(Dated pre-scoring note 2026-12-27: `buzz.bottom_dist` is two-way acoustic travel time in seconds, range `0.014–0.544 s`, so `< 100 m` one-way at `1500 m/s` is `0.133 s`, not `100.0`; fixed before viewing any outcome.)*
- `prey_echo`: for each window midpoint `tm`, find the nearest preceding `prey_midtime <= tm` in the same dive (`dt_prev_prey`), and within `<= 30 s` record `prey_dist_prev` (m; NaN if none within `30 s`). Report `log1p_prey_dist` within-dive slope and `nyq_spike` split by `dt_prev_prey <= 10 s` vs `> 10 s`.
- Check that within-buzz `lpr_rel(0)` keeps its negative sign across `day` vs `night` and `near_bottom` vs `off_bottom`.

## Frozen Decision Rules (`CLbz60`, `lpr_rel`)

- **`verdict_order`:**
  - `STEADY_GLIDE_FIRST` if `Δ_1 = beta(-1) - beta(+1)` has `dive_ci95[1] < 0` AND `beta(-1)` `dive_ci95[1] < 0`.
  - `NYQUIST_FIRST` if `Δ_1` has `dive_ci95[0] > 0` AND `beta(+1)` `dive_ci95[1] < 0`.
  - `SIMULTANEOUS_COUPLING` if `beta(0)` `dive_ci95[1] < 0` AND `beta(0) < beta(-1)` AND `beta(0) < beta(+1)` AND `Δ_1` `dive_ci95` includes `0`.
  - Else `UNCLEAR_ORDER`.
- **`verdict_context`:**
  - `CONTEXT_INVARIANT` if `lpr_rel(0)` is negative in **both** `day` and `night` AND **both** `near_bottom` and `off_bottom` (with `day` and `night` `dive_ci95` or at least point estimates strictly `< -0.10`).
  - `CONTEXT_SPECIFIC` if `day` and `night` OR `near_bottom` and `off_bottom` have opposite signs (`> +0.05` vs `< -0.10`).
  - Else `MIXED_CONTEXT`.

## Verification & Scope Limits

- Reused `N = 1` whale (`sw17_196a`, `26` dives); no population generalization, no click amplitudes, zero listener claim; no discovery or progress-bar change.
- `test_score.py` (`4` synthetic tests: lead vs simultaneous vs lag causal recovery, `1.0 s` box boundary handling, within-buzz relative centering, joint 3-lag OLS recovery).
- Independent zero-import `check.py` verifier (`MAX ABS DIFF < 1e-12`).
