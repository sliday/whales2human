# Plan: Iteration 05 (`body-roll`) — Does an overlapping companion coda predict a larger 5-second body roll change by the tag wearer?

Frozen before inspecting any `S06` roll trajectories or scoring any outcomes for this question.

- **Iteration:** `overlap-suite/iter05` (`body-roll`)
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S01`, `S06`). Although this plan is frozen before running any roll analysis on real data, these recordings have been analyzed in prior repository questions, so even a positive result cannot count as independent biological replication.

## Scientific question and competing explanations

When a tag-wearing sperm whale (B) starts a coda during an active vocal exchange, a companion whale (A) sometimes initiates an overlapping coda within the first second of B's call (`[t_B1 + 0.010 s, t_B1 + 1.000 s]`). Iteration 1 (`overlap_turn.py`) tested whether such an overlapping entry predicts a larger 5-second change in B's forward body axis (`pitch`/`head`). However, sperm whales frequently **bank or roll laterally** around their longitudinal body axis (`roll` in `S06` DTAGs) during close-range social encounters—for example to visually inspect a nearby companion or steer their acoustic beam—a maneuver that rotates the body around the forward axis without necessarily changing `pitch` or `head`.

- **Tested prediction (lateral social banking / inspection response):** An overlapping companion coda entry predicts a larger 5-second body roll change by the tag wearer B over `[t_pred, t_pred + 5.0 s]` (`t_pred = t_B1 + 1.0 s`) than a comparable wearer coda in the same active exchange with no overlapping companion entry. Adding `overlap_entry` to a baseline of B's prior roll dynamics, upright/inverted roll posture, depth, vertical speed, pitch, opening clicks, and recent exchange calling rates reduces out-of-date prediction MSE on `Y_roll = ln(1 + roll_deg(t_pred, t_pred + 5.0))`, with a **positive** fitted `beta_cue`.
- **Strongest competing explanation (shared behavioral state / ongoing maneuver):** Overlapping codas cluster during close-range, dynamic social bouts in which whales are already rolling and banking continuously. Once we control for B's prior 5 s net roll change, prior 5 s peak roll excursion, roll change during `[t_B1, t_pred]`, current roll posture (`cos(mean_roll(t_pred))`), depth, vertical speed, absolute pitch, opening click count, and recent bout calling rates, `overlap_entry` adds no forecast improvement—or any apparent association already exists *before* `t_B1` (pre-cue roll placebo) or fails under within-tag cyclic cue rotations.

## Exact definitions (frozen before scoring)

### Verified external inputs (stored outside the repository in `$D`)

Every script verifies pinned SHA-256 checksums before reading any file:

1. **`S19A`** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `Whale`. All `TsTo`, `ICI`, and window comparisons use exact `decimal.Decimal`.
2. **`S01`** (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): used only for an independent focal-role agreement cross-check on the seven development dates.
3. **`S06` v2** (`prh10.mat` at 10 Hz and `prh13.mat` at 12.5 Hz, 21 tag files with pinned SHA-256 digests matching Iteration 1): MATLAB v5 little-endian (`IM`) files providing `fs`, `p`, `pitch`, `head`, and `roll`. On load, assert `fs in {10.0, 12.5}`, equal vector lengths `> 200`, radians on finite samples (`max(|pitch|) <= pi/2 + 0.15`, `max(|head|) <= pi + 0.15`, `max(|roll|) <= pi + 0.15`), and replace `p[0] = p[1]`.

### Causal anchor, prediction time, cue, and eligibility guards

Identical causal anchor/cue protocol to Iteration 1 (`experiments/overlap_turn.py`):

- **Wearer anchor:** One `S19A` row with `Focal == 1`, `nClicks >= 3`, valid finite `TsTo`, and positive finite `ICI1..ICI_{min(nClicks-1, 40)}` (at least 2 gaps). Start time `t_B1 = TsTo`.
- **Cross-tag credit dispute screen:** Across simultaneous tags on the same date in `S19A`, match valid codas with equal `nClicks` and all `ICI` gaps within `0.002 s` (within `+-1.5 s` of the modal rounded clock offset when `>= 5` gap-matched pairs share that modal offset, otherwise all gap-matched pairs). Exclude any wearer anchor matched to a `Focal == 1` coda on another simultaneous tag on the same date.
- **Prediction time:** `t_pred = t_B1 + 1.0 s`. Every baseline feature and cue value uses strictly clicks and sensor samples at or before `t_pred`.
- **Active-exchange coverage guard:** Require at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starting in `[t_B1 - 15.0 s, t_B1 - 0.010 s]`.
- **Cue (`overlap_entry` in `{0, 1}`):**
  - `cue = 1` if at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` and passes the echo/shared-click screen on clicks `<= t_pred`: (1) fewer than 2 clicks within `0.002 s` of B's clicks in `[t_B1, t_pred]`, and (2) if both codas have `>= 3` clicks in `[t_B1, t_pred]` of equal count, not all consecutive click gaps within `0.002 s`.
  - `cue = 0` if no non-wearer coda passing the screen starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`.
  - **Ambiguity abstention:** Exclude the anchor if any valid row with `Focal == 0` or blank `Focal` starts in `(t_B1 - 0.010 s, t_B1 + 0.010 s)`, if any valid blank-`Focal` row starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`, or if a non-wearer row in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` is flagged as an echo/shared-click candidate with no other clean entry.
- **Sensor coverage & tag-release guard:**
  - Apply W02 tag-release cutoffs with a 30 s safety margin (`W02_RELEASE[tag] - 30 s`; or 30 s before file end for tags not in `W02_RELEASE`).
  - Require `t_B1 - 6.0 s >= 0`, `floor(fs * (t_pred + 5.0)) < end_idx`, finite `roll` over all samples `k` in `[floor(fs * (t_B1 - 6.0)), floor(fs * (t_pred + 5.0))]`, finite `p` and `pitch` over the 1 s trailing windows at `t_pred` and `t_pred - 5.0`, and well-defined 1 s trailing roll vectors (`norm >= 1e-6`) at `t_B1 - 5.0`, `t_B1 - 0.5*m` (`m = 1..10`), `t_B1`, `t_pred`, and `t_pred + 0.5*m` (`m = 1..10`).
- **Causal non-overlapping spacing:** Within each tag, sort all eligible anchors by `(t_B1, row_id)` without inspecting `cue` or outcomes, and retain greedily earliest-first with `t_B1_next >= t_B1_prev + 5.0 s`.

### Circular body-roll geometry, targets, and 11 baseline features

To avoid `+-pi` wraparound discontinuities in Euler `roll`:

- **1-second trailing mean roll unit vector `r_bar(t)`:**
  Let `i = floor(fs * t)` and `N1 = int(fs)` (`10` samples at 10 Hz, `12` samples at 12.5 Hz). Compute
  `cx = sum_{k=i-N1+1}^{i} cos(roll_k)`, `sy = sum_{k=i-N1+1}^{i} sin(roll_k)`, `norm = hypot(cx, sy)`.
  If `norm < 1e-6`, `r_bar(t)` is undefined; otherwise `r_bar(t) = (cx / norm, sy / norm)`.
- **Circular roll change angle `roll_deg(t1, t2)`:**
  `roll_deg(t1, t2) = degrees(arccos(clip(r_bar(t1) · r_bar(t2), -1, 1)))` in `[0, 180]` degrees.
- **Primary target:**
  `Y_roll = ln(1 + roll_deg(t_pred, t_pred + 5.0))`.
- **Secondary diagnostic target (5 s roll peak excursion, catches roll-and-return):**
  `excursion_deg = max_{m=1..10} roll_deg(t_pred, t_pred + 0.5 * m)`,
  `Y_excursion = ln(1 + excursion_deg)`.
- **Baseline predictors (11 features, all strictly `<= t_pred`):**
  1. `prior_roll_5s`: `ln(1 + roll_deg(t_B1 - 5.0, t_B1))`
  2. `prior_roll_path_5s`: `ln(1 + max_{m=1..10} roll_deg(t_B1 - 0.5 * m, t_B1))`
  3. `during_roll_1s`: `ln(1 + roll_deg(t_B1, t_pred))`
  4. `cos_roll_pred`: `cos(mean_roll(t_pred)) = r_bar(t_pred)[0]` (`+1` upright, `0` banked 90 deg, `-1` inverted)
  5. `depth`: median `p` over `k in [i_pred - N1 + 1, i_pred]` (m)
  6. `vspeed_5s`: `(depth(t_pred) - depth(t_pred - 5.0)) / 5.0` (m/s)
  7. `abs_pitch`: `abs(mean(pitch_k))` over `k in [i_pred - N1 + 1, i_pred]` (rad)
  8. `b_clicks_1s`: count of wearer anchor clicks in `[t_B1, t_pred]`
  9. `other_calls_15s`: count of valid `Focal == 0` codas in same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  10. `wearer_calls_15s`: count of valid `Focal == 1` codas in same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  11. `prior_a_clicking`: `1.0` if any valid `Focal == 0` coda starting strictly before `t_B1` has a click in `[t_B1, t_pred]`, else `0.0`.
- **Cue model:** The 11 baseline features plus `overlap_entry` (12 predictors total).

### Model, date splits, support floor, and pass/fail/inconclusive gates

- **Model:** Date-equal-weighted standardized ridge regression (equal total weight per training date, normalized to sum to `N_train`; training-only weighted mean/SD standardization; unpenalized intercept; fixed `lambda = 10.0`).
- **Date split (frozen, 1 primary tag per date):**
  - **Development primary (7 dates, LODO CV):** `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a` (alt: `sw106b`, `sw114b`, `sw119b`, `sw061b`, `sw078c`, `sw085a`, `sw090b`).
  - **Held-out later primary (7 dates, frozen 7-date dev model scored once):** `sw091b`, `sw097a`, `sw100b`, `sw103a`, `sw115b`, `sw133b`, `sw134a` (alt: `sw091a`, `sw097a`, `sw100a`, `sw103a`, `sw115b`, `sw133a`, `sw134a`).
- **Primary score:** Equal-date mean MSE gain across development LODO folds:
  `gain = mean_d [ MSE_base(d) - MSE_cue(d) ]`.
- **Support floor (verdict = `INCONCLUSIVE` if unmet):**
  - `>= 4` mixed development dates (each with `>= 3` `cue = 1` and `>= 3` `cue = 0`), AND
  - `>= 30` total `cue = 1` and `>= 30` total `cue = 0` retained development anchors.
- **Pass gates (ALL must hold for `CANDIDATE POSITIVE`; if support floor is met and any gate fails, verdict = `FAILED`):**
  1. `gain >= +0.005` AND relative MSE reduction `>= +1.0%`.
  2. Positive unstandardized `beta_cue > 0` in `>= 5 / 7` LODO training folds AND in the full 7-date development fit.
  3. Delete-one-date jackknife (refitting completely without each omitted date): `min(jackknife_gains) > 0`.
  4. Within-tag cyclic rotation control (1,000 random non-zero cyclic shifts of `cue` within each tag, refitting each fold): one-sided `p_rot = (1 + count(rot >= obs)) / 1001 < 0.05`.
  5. Pre-cue roll placebo: predicting `prior_roll_5s` from the 8 non-roll-change features (`cos_roll_pred`, `depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) + `cue` must have `placebo_gain < primary_gain`.
  6. Held-out later-date transfer: `later_gain > 0` if later dates meet the transfer floor (`>= 3` dates with both classes `>= 1` and `>= 15` total `cue = 1`); otherwise descriptive only.

## Planned sensitivities and verification

Sensitivities are reported alongside the primary score for diagnosis and are never used to rescue a failed primary verdict:

1. Alternate development tags (`DEV_ALT`) and alternate later tags (`LATER_ALT`).
2. Secondary diagnostic target: 5 s roll peak excursion `Y_excursion = ln(1 + max_{m=1..10} roll_deg(t_pred, t_pred + 0.5*m))`.
3. Settled-roll subset (`prior_roll_path_5s <= 15 deg`).
4. IPI-verified distinct callers (`cue = 0`, or `cue = 1` with `|median_IPI(A) - median_IPI(B)| >= 0.15 ms`).
5. Unspaced anchors (no greedy 5.0 s spacing).
6. Ridge penalty grid `lambda in {1.0, 10.0, 50.0}` (plus pre-B1-only baseline dropping `during_roll_1s`, immediate `[t_B1, t_pred]` roll target, strict clean entry `prior_a_clicking == 0`, raw-degree MAE, and `S01` focal cross-check).

### Verification commands (pure Python 3.12 stdlib only)

```sh
python3 -I experiments/overlap-suite/iter05/score.py --selftest
python3 -I experiments/overlap-suite/iter05/score.py "$D" --details
python3 -I experiments/overlap-suite/iter05/check.py "$D"
```

`score.py --selftest` tests solver accuracy, `+-pi` circular roll wraparound correctness, bit-for-bit zero future sensor leakage, fast rotation engine exact parity, planted `+10 deg` roll response recovery, and shared-state null control. `check.py` is an independent second implementation (zero shared imports, independent MAT v5 parser, exact `Decimal` timestamps, Cholesky solver) asserting `< 1e-6` parity on all counts and key scores.
