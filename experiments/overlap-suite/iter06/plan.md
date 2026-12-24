# Iteration 06 Exploratory Plan: Overlap Entry -> Swimming Propulsion / Locomotor Effort (`odba-effort`)

Frozen before running any analysis script on real data.

## 1. Hypothesis and Competing Explanation

- **Primary hypothesis**: During an active vocal exchange, when another sperm whale initiates a clean overlapping coda (`cue = 1`, onset in `[t_B1 + 0.010, t_B1 + 1.000]`) while the tag wearer has just begun a coda at `t_B1`, the tag wearer changes its **swimming propulsion / locomotor effort** over the subsequent 5 seconds `(t_pred, t_pred + 5.0]` (where `t_pred = t_B1 + 1.0 s`), measured by **5-second Overall Dynamic Body Acceleration (ODBA)** derived causally from the triaxial accelerometer `A` in `S06`.
  - **Frozen primary direction**: Increase in locomotor effort (`beta_cue > 0`, surging to match/approach or respond to the overlapping companion).
  - **Exploratory two-sided check**: We also record whether a consistent *decrease* in effort (`beta_cue < 0`, pausing/gliding to interact) improves held-out MSE, but only a positive-direction result passing all gates can satisfy the primary directional pass criteria; a negative-direction MSE improvement would be reported transparently as an opposite-sign finding rather than silently rescuing the primary prediction.
- **Competing explanation (null / confounding)**: Overlapping codas co-occur with elevated social/swimming activity bouts (shared behavioral state and autocorrelation in ODBA, dive state, turning, or calling rate). Once strictly causal baseline ODBA, recent effort trend, body turning, dive/orientation state, and vocal exchange context are conditioned on, `overlap_entry` provides no out-of-date predictive gain for future ODBA, or any apparent association fails within-tag cyclic rotation control, pre-cue ODBA placebo, or held-out later-date transfer.

## 2. Data Sources, Tag Splits, and Integrity Checks

External verified inputs live under `$D`:
- `S19A`: `$D/retagged/dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
- `S01` (role cross-check only): `$D/S01/sperm-whale-dialogues.csv` (SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`).
- `S06` v2 DTAG PRH `.mat` files under `$D/S06/`: 21 tags across 14 dates with pinned SHA-256 digests matching `experiments/overlap_turn.py`. Every file's SHA-256 digest is verified before parsing.

Tag splits (1 tag per date, identical to Iteration 1):
- **Development primary (7 dates)**: `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`.
- **Development alternate (7 dates, 4 swapped)**: `sw106b`, `sw114b`, `sw119b`, `sw061b`, `sw078c`, `sw085a`, `sw090b`.
- **Held-out later primary (7 dates, scored once with frozen dev model)**: `sw091b`, `sw097a`, `sw100b`, `sw103a`, `sw115b`, `sw133b`, `sw134a`.
- **Held-out later alternate (7 dates, 3 swapped)**: `sw091a`, `sw097a`, `sw100a`, `sw103a`, `sw115b`, `sw133a`, `sw134a`.

Sensor validation checks on every `.mat` file:
- Little-endian MATLAB v5 header (`IM`), `fs in {10.0, 12.5}` Hz (represented as exact `Decimal("10")` or `Decimal("12.5")`, `N1 = int(fs)` = `10` or `12`).
- `p`, `pitch`, `head` length `N > 200`; `pitch` and `head` in radians (`max(|pitch|) <= pi/2 + 0.15`, `max(|head|) <= pi + 0.15`). Replace `p[0] = p[1]`.
- `A` and `Aw` are `N x 3` numeric arrays in MATLAB column-major order (`Ax = vals[0:N]`, `Ay = vals[N:2*N]`, `Az = vals[2*N:3*N]`). Assert `0.85 <= median(||A||) <= 1.15` g (and similarly for `Aw`) on sampled finite points (`step = max(1, N // 5000)`).
- Release / tail truncation: if tag is in `W02_RELEASE`, `end_idx = min(N, floor(fs * (release_s - 30)))`; otherwise `end_idx = max(0, N - ceil(fs * 30))`.

## 3. Causal Anchor, Cue, and Eligibility Rules

All `TsTo`, `ICI`, and window comparisons use exact `decimal.Decimal`.

1. **Candidate anchors**: Valid `S19A` rows with `Focal == 1`, `nClicks >= 3`, and finite positive `ICI1..ICI_{min(nClicks-1, 40)}`.
2. **Cross-tag dispute screen**: Exclude any `Focal == 1` row matched within `|dICI| <= 0.002 s` across two simultaneous same-date tags (within `+/- 1.5 s` of modal `TsTo` offset when modal bin count `>= 5`) where both tags label `Focal == 1`.
3. **Prediction time**: `t_B1 = TsTo` (wearer coda first click), `t_pred = t_B1 + 1.0 s`.
4. **Sensor coverage guard**:
   - Let `idx(t) = floor(fs * t)` (exact `Decimal` floor) and `w_len = 2 * N1` (`20` samples at 10 Hz, `24` samples at 12.5 Hz).
   - Require `t_B1 - 7.0 >= 0`, `k_min_a = idx(t_B1 - 5.0) + 2 - w_len >= 0`, and `k_max = idx(t_pred + 5.0) < end_idx`.
   - Require all `A` (or `Aw` in the `Aw` sensitivity) components finite on `[k_min_a .. k_max]`.
   - Require finite `p`, `pitch`, `head` and axis vector norm `>= 1e-6` for `trailing_axis` at `t_B1 - 5.0` and `t_B1`, and `trailing_depth_pitch` at `t_pred` and `t_pred - 5.0`.
5. **Active-exchange coverage guard**: Within the same `REC`, require at least one valid `Focal == 0` coda starting in `[t_B1 - 15.0, t_B1 - 0.010]`.
6. **Acoustic cue (`overlap_entry`) and ambiguity/echo screens** (strictly `<= t_pred`, same `REC`):
   - Exclude anchor if any valid `Focal == 0` or blank-`Focal` coda starts in `(-0.010, +0.010)` around `t_B1`, or if any valid blank-`Focal` coda starts in `[+0.010, +1.000]`.
   - For each valid `Focal == 0` coda starting in `[t_B1 + 0.010, t_B1 + 1.000]`, inspect clicks observed `<= t_pred`. Flag as echo/duplicate if `>= 2` clicks fall within `0.002 s` of wearer anchor clicks `<= t_pred`, or if both have `>= 3` observed clicks of equal count with all inter-click gaps within `0.002 s`.
   - Exclude anchor if there are zero clean `Focal == 0` entries and at least one flagged echo.
   - Set `cue = 1` if at least one clean `Focal == 0` entry occurs in `[t_B1 + 0.010, t_B1 + 1.000]`, else `cue = 0`.
7. **Causal greedy spacing**: Sort eligible anchors per tag by `(t_B1, row_id)` and greedily keep an anchor if `t_B1 >= last_kept_t_B1 + 5.0`.

## 4. Causal ODBA Definition and Targets

- At every sample index `k`, define the **2-second causal trailing static gravity vector** using `w_len = 2 * N1`:
  $$A_{\text{static}}[k] = \frac{1}{w_{\text{len}}} \sum_{j = k - w_{\text{len}} + 1}^{k} A[j]$$
  and the strictly causal dynamic acceleration:
  $$A_{\text{dyn}}[k] = A[k] - A_{\text{static}}[k]$$
  $$\text{odba}[k] = |A_{x,\text{dyn}}[k]| + |A_{y,\text{dyn}}[k]| + |A_{z,\text{dyn}}[k]|$$
- For any time window `(t0, t1]`, define exact sample indices `k_start = floor(fs * t0) + 1` to `k_end = floor(fs * t1)` inclusive, and:
  $$\text{ODBA}(t_0, t_1] = \frac{1}{k_{\text{end}} - k_{\text{start}} + 1} \sum_{k = k_{\text{start}}}^{k_{\text{end}}} \text{odba}[k]$$
- Window definitions:
  - `ODBA_post_5s = ODBA(t_pred, t_pred + 5.0]` (uses `k > floor(fs * t_pred)`).
  - `ODBA_pre_5s = ODBA(t_B1 - 5.0, t_B1]` (uses ZERO samples after `floor(fs * t_B1)`).
  - `ODBA_during_1s = ODBA(t_B1, t_pred]` (uses ZERO samples after `floor(fs * t_pred)`).
  - `ODBA_pre_2s = ODBA(t_B1 - 2.0, t_B1]` (uses ZERO samples after `floor(fs * t_B1)`).
  - `ODBA_pre_5s_early = ODBA(t_B1 - 5.0, t_B1 - 2.0]` (disjoint early 3 s of pre-window, uses ZERO samples after `floor(fs * (t_B1 - 2.0))`).
- **Primary target**: `Y_odba = ln(0.01 + ODBA_post_5s)`.
- **Secondary target**: `delta_odba = ln(0.01 + ODBA_post_5s) - ln(0.01 + ODBA_pre_5s)`.

## 5. Strictly Causal Baseline Features (11 features, all `<= t_pred`)

1. `ln_odba_pre_5s`: `ln(0.01 + ODBA_pre_5s)`
2. `ln_odba_during_1s`: `ln(0.01 + ODBA_during_1s)`
3. `prior_turn_5s`: `ln(1 + angle_deg(u(t_B1 - 5.0), u(t_B1)))`
4. `depth`: median `p` over 1 s trailing `t_pred`
5. `vspeed_5s`: `(depth(t_pred) - depth(t_pred - 5.0)) / 5.0`
6. `abs_pitch`: `|mean(pitch)|` over 1 s trailing `t_pred`
7. `b_clicks_1s`: count of wearer anchor coda clicks `<= t_pred`
8. `other_calls_15s`: count of valid `Focal == 0` codas starting in `[t_B1 - 15.0, t_B1 - 0.010]`
9. `wearer_calls_15s`: count of valid `Focal == 1` codas starting in `[t_B1 - 15.0, t_B1 - 0.010]`
10. `prior_a_clicking`: `1.0` if any valid `Focal == 0` coda starting `<= t_B1 - 0.010` has a click in `[t_B1, t_pred]`, else `0.0`
11. `odba_trend`: `ln(0.01 + ODBA_pre_2s) - ln(0.01 + ODBA_pre_5s_early)`

## 6. Model, Evaluation Protocol, and Controls

- **Model**: Date-equal-weighted standardized ridge regression (`lambda = 10.0`, unpenalized intercept). Training sample weights sum to `N_train` with equal total weight per training date; features are standardized using training weighted mean and weighted SD.
- **Primary score**: Leave-one-date-out (LODO) cross-validation across the 7 dev primary dates. Equal-date MSE for baseline (`eq_base`) and baseline + `cue` (`eq_cue`), with `eq_gain = eq_base - eq_cue` and `rel_gain = eq_gain / eq_base`. Also report equal-date raw-g ODBA MAE (`max(0, exp(y_hat) - 0.01)`).
- **Delete-one-date jackknife**: Completely drop each of the 7 dev dates in turn and recompute full 6-date LODO `eq_gain`; record `[min, max]`.
- **Within-tag cyclic rotation control**: 1,000 draws (`seed = 20261221`). In each draw, independently shift the `cue` sequence of each dev tag by a uniform random non-zero cyclic offset `shift in {1..m-1}` (preserving exact within-tag cue count and autocorrelation), recompute LODO `eq_gain`, and compute one-sided `p_rot = (1 + #{g >= obs_gain}) / (1000 + 1)`.
- **Pre-cue ODBA placebo**: Predict `y_pre = ln(0.01 + ODBA_pre_5s)` using the 8 non-ODBA context features (`prior_turn_5s`, `depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) plus future `cue` under the same 7-date LODO CV. (Also report the 7-feature variant excluding `prior_turn_5s`.)
- **Held-out later-date transfer**: Freeze the 7-date full dev primary models (`m_full_b`, `m_full_c`) and score once on the 7 later primary tags (`eq_gain`).

## 7. Support Floor and Pass / Fail / Inconclusive Gates

- **Support floor (dev primary)**: `>= 4` mixed dates (each with `>= 3` `cue=1` and `>= 3` `cue=0`), total `cue=1 >= 30`, and total `cue=0 >= 30`. If unmet -> `INCONCLUSIVE (underpowered)`.
- **Pass gates** (all must pass for `CANDIDATE POSITIVE (exploratory on reused dates)`):
  1. `eq_gain >= +0.005` AND `rel_gain >= +1.0%`.
  2. Consistent primary sign: `beta_cue > 0` in `>= 5/7` LODO folds AND in the full dev fit. (If instead `beta_cue < 0` in `>= 5/7` folds and full fit with positive gain, report explicitly as opposite-direction exploratory signal while recording Gate 2 as FAIL under the frozen primary direction.)
  3. Jackknife stability: `min(jk_gain) > 0.0`.
  4. Temporal control: cyclic rotation one-sided `p_rot < 0.05`.
  5. Pre-cue placebo: `placebo_eq_gain < primary_eq_gain`.
  6. Later-date transfer: if later support floor is met (`>= 3` mixed later dates with `>= 1` each and `>= 15` total `cue=1`), require `later_eq_gain > 0.0`.
- Otherwise -> `FAILED (retire prediction)`.

## 8. Planned Sensitivities

1. Alternate dev tags (`DEV_ALT`, LODO CV) and alternate later tags (`LATER_ALT`, frozen primary dev model).
2. Whale-frame acceleration `Aw` instead of tag-frame `A` (full dev LODO CV, jackknife, rotation, placebo, later transfer).
3. Secondary target `delta_odba = ln(0.01 + ODBA_post_5s) - ln(0.01 + ODBA_pre_5s)` (full dev LODO CV, jackknife, rotation, later transfer).
4. Low-effort / gliding wearers (`ODBA_pre_5s <= median(ODBA_pre_5s)` on dev primary).
5. IPI-verified distinct callers (all `cue=0`, plus `cue=1` with `|dIPI| >= 0.15 ms`).
6. Unspaced anchors (removing the 5.0 s greedy spacing filter).
7. Ridge penalty grid `lambda in {1.0, 10.0, 50.0}`.
8. Pre-B1-only baseline (drop `ln_odba_during_1s`), immediate-effort target `ln(0.01 + ODBA_during_1s)`, and strict clean entry (`prior_a_clicking == 0`).

## 9. Verification and Self-Tests

1. `score.py --selftest` (pure Python 3.12 stdlib) MUST pass before running on real data:
   - Linear solver accuracy (`< 1e-12`).
   - Exact equivalence between fast precomputed cyclic-rotation fold solver and full `lodo_score` (`< 1e-12`).
   - Strict zero future sensor leakage on `p`, `pitch`, `head`, and `A`: perturbing all four channels strictly after `floor(fs * t_pred)` must leave all 11 features and `y_pre` bit-for-bit identical while changing `y_post`.
   - Planted positive synthetic recovery (`eq_gain > 0.005`, `7/7` positive folds, `p_rot < 0.05`).
   - Shared-state confounded null (no false positive).
2. Independent verifier `check.py` (zero shared imports, independent MAT v5 parser, exact `Decimal` timestamps, Cholesky linear solver) MUST match `score.py` within `< 1e-6` on all counts and key scores.
