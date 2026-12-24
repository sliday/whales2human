# Plan (Iteration 03 — `cumulative-arc`): Does an overlapping companion coda predict a larger 5-second cumulative 3D angular path length by the tag wearer?

Frozen before running any analysis or inspecting any real outcomes for this hypothesis.

- **Iteration:** `iter03` (`cumulative-arc`) in the overlap-response suite.
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S01`, `S06`). Although this plan and all scoring rules are frozen before evaluating this target on real data, the recordings have been examined in prior studies for other questions, so this test cannot count as independent biological replication.

## Scientific question and competing explanations

In Iteration 01 (`overlap_turn.py`), the target was the *net* 5-second endpoint body-axis turn `angle(u_bar(t_pred), u_bar(t_pred + 5.0))`. A whale that turns toward an overlapping companion and then turns back within 5 seconds registers a small *net* endpoint turn even though it executed a substantial physical maneuver. Here we test whether an overlapping companion coda predicts a larger **cumulative 3D angular path length**—the total angular distance traversed by the wearer's forward body axis over `[t_pred, t_pred + 5.0 s]`, regardless of whether the whale later returns toward its starting heading.

- **Tested prediction (social reorientation / look-and-return or maneuvering response):** An overlapping companion coda entry during `[t_B1 + 0.010 s, t_B1 + 1.000 s]` predicts a larger cumulative 3D angular path length `arc_post_5s` over `[t_pred, t_pred + 5.0 s]` than a comparable wearer coda in the same active exchange with no overlapping companion entry. Adding the `overlap_entry` indicator to a baseline of B's prior cumulative turning, prior net turn, prior peak turn excursion, immediate 1 s cumulative turning, depth, vertical speed, pitch, opening clicks, and recent vocal exchange activity reduces held-out LODO prediction MSE on `Y = ln(1 + arc_post_5s)`, with a **positive** fitted cue coefficient.
- **Strongest competing explanation (shared behavioral state / ongoing maneuvering):** Overlapping codas cluster during active, close-range social bouts in which whales are already executing continuous curved maneuvers. Once we control for B's prior 5 s cumulative arc, prior 5 s net turn, prior 5 s peak excursion, `[t_B1, t_pred]` cumulative arc, depth, vertical speed, pitch, opening click count, and recent bout calling rate, an overlapping entry adds no out-of-sample forecast gain—or any apparent association already appears *before* `t_B1` (pre-cue placebo) or under within-tag cyclic cue rotations.

## Exact definitions (frozen before scoring)

### Verified external inputs (kept outside checkout in `$D`)

1. **`S19A`** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `Whale`. All click timestamps are reconstructed using exact `decimal.Decimal` arithmetic from `TsTo` and cumulative `ICI`s.
2. **`S01`** (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): used only for an independent role-agreement diagnostic on development dates.
3. **`S06` v2** (`prh10.mat` at 10 Hz and `prh13.mat` at 12.5 Hz): MATLAB v5 little-endian (`IM`) sensor files (`fs`, `p`, `pitch`, `head`, and `A` for gravity-norm sanity verification), verified against pinned SHA-256 digests before reading.

### Causal anchor, eligibility, coverage, and cue definitions

Identical to Iteration 01 (`overlap_turn.py`):

- **Anchor:** One wearer B coda (`Focal == 1`, `nClicks >= 3`, finite `TsTo`, valid positive finite `ICI1..ICI_{min(nClicks-1, 40)}` with at least 2 intervals) starting at `t_B1 = TsTo`.
- **Causal prediction time:** `t_pred = t_B1 + 1.0 s`. All eligibility gates, baseline features, and cue values use **strictly** clicks and sensor samples at or before `t_pred`.
- **Cross-tag credit-dispute screen:** Match valid codas across simultaneous tags on the same recording date (equal `nClicks >= 3`, all `ICI` gaps within `0.002 s`, within `±1.5 s` of modal rounded clock offset when `>= 5` matches share that modal bin, else all gap-matched pairs). Exclude any anchor whose coda is also credited as `Focal == 1` on another simultaneous tag on the same date.
- **Active-exchange coverage guard:** Require at least one valid non-wearer (`Focal == 0`) coda in the same `REC` with start time in `[t_B1 - 15.0 s, t_B1 - 0.010 s]`.
- **Cue (`overlap_entry` in `{0, 1}`):**
  - `cue = 1` if at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` and passes the echo/shared-click screen on clicks `<= t_pred`: (a) fewer than 2 clicks within `0.002 s` of B's clicks in `[t_B1, t_pred]`, and (b) not identical in all observed ICIs within `0.002 s` when both have `>= 3` observed clicks.
  - `cue = 0` if no valid non-wearer coda starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` and no ambiguity flag is triggered.
  - **Abstain (exclude)** if any valid row with `Focal == 0` or blank `Focal` starts in `(t_B1 - 0.010 s, t_B1 + 0.010 s)`, if any valid row with blank `Focal` starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`, or if the only non-wearer candidate(s) in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` are flagged by the echo/shared-click screen.
- **Causal greedy spacing:** After applying all eligibility and coverage guards (without inspecting `cue` or target), sort eligible anchors within each tag by `(t_B1, row_id)` and retain greedily earliest-first with `t_B1_next >= t_B1_prev + 5.0 s`.
- **Sensor coverage & integrity guards:**
  - Replace `p[0] = p[1]`.
  - Assert `fs in {10.0, 12.5}`, `pitch` and `head` are in radians (`max |pitch| <= pi/2 + 0.15`, `max |head| <= pi + 0.15`), and `0.85 <= median(||A||) <= 1.15` (column-major `N x 3` accelerometer matrix `A`).
  - Apply W02 tag-release cutoffs with a 30 s safety margin (`W02_RELEASE[tag] - 30 s`, or 30 s before end of file for tags not in `W02_RELEASE`).
  - Require `t_B1 - 6.0 s >= 0` and finite, non-degenerate trailing windows across all required timestamps in `[t_B1 - 6.0 s, t_pred + 5.0 s]`.

### Target (`cumulative-arc`) and 11 baseline features

- **Forward body-axis vector at sample `k`:**
  `u_k = (cos(pitch_k) * cos(head_k), cos(pitch_k) * sin(head_k), -sin(pitch_k))`.
- **Trailing 0.5-second mean unit body axis `u_half(t)`:**
  Let `i = floor(fs * t)` (exact `Decimal` product) and `N_half = int(fs * Decimal("0.5"))` (`5` samples at `10 Hz`, `6` samples at `12.5 Hz`). Average `u_k` over `k in [i - N_half + 1, i]` (strictly past-only ending at `floor(fs * t)`) and normalize to unit length. Reject if start `< 0`, `i >= end_idx`, any sample is non-finite, or norm `< 1e-6`.
- **Trailing 1.0-second mean unit body axis `u_bar(t)`:**
  Same rule with `N_1 = int(fs)` (`10` samples at `10 Hz`, `12` samples at `12.5 Hz`), used for the net/excursion baseline controls and depth/pitch summaries.
- **Cumulative 3D angular path length over `[t_start, t_end]` at step `dt = 0.5 s`:**
  With `M = int((t_end - t_start) / dt)` steps (`M = 10` for 5 s, `M = 2` for 1 s), sample `u_half(t_start + m * dt)` for `m = 0..M` and sum consecutive 3D angles in degrees:
  `arc(t_start, t_end) = sum_{m=0..M-1} angle_deg(u_half(t_start + m * dt), u_half(t_start + (m + 1) * dt))`,
  where `angle_deg(u, v) = degrees(arccos(clip(u · v, -1, 1)))`.
  - **Primary post-cue target:** `arc_post_5s = arc(t_pred, t_pred + 5.0 s)`, `Y = ln(1 + arc_post_5s)`.
  - **Pre-cue cumulative arc:** `arc_pre_5s = arc(t_B1 - 5.0 s, t_B1)`.
  - **Immediate during-cue cumulative arc:** `arc_during_1s = arc(t_B1, t_pred)`.
- **Baseline predictors (11 features, all strictly `<= t_pred`):**
  1. `prior_arc_5s`: `ln(1 + arc_pre_5s)`
  2. `prior_turn_5s`: `ln(1 + angle_deg(u_bar(t_B1 - 5.0), u_bar(t_B1)))` (net 5 s turn)
  3. `prior_path_5s`: `ln(1 + max_{m=1..10} angle_deg(u_bar(t_B1 - 0.5*m), u_bar(t_B1)))` (peak 5 s internal excursion)
  4. `during_arc_1s`: `ln(1 + arc_during_1s)`
  5. `depth`: median `p` over 1 s trailing window ending at `floor(fs * t_pred)` (m)
  6. `vspeed_5s`: `(depth(t_pred) - depth(t_pred - 5.0)) / 5.0` (m/s)
  7. `abs_pitch`: `abs(mean(pitch))` over 1 s trailing window ending at `floor(fs * t_pred)` (rad)
  8. `b_clicks_1s`: count of wearer B anchor clicks in `[t_B1, t_pred]`
  9. `other_calls_15s`: count of valid non-wearer codas in same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  10. `wearer_calls_15s`: count of valid wearer codas in same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  11. `prior_a_clicking`: `1.0` if any valid non-wearer coda started strictly before `t_B1` has a click in `[t_B1, t_pred]`, else `0.0`.
- **Cue model:** The 11 baseline features plus `overlap_entry` (12 predictors total).

## Model, splits, support floor, and pass/fail gates

- **Splits (identical to Iteration 01):**
  - **Development primary (7 dates, LODO CV):** `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a` (alternates: `sw106b`, `sw119b`, `sw078c`, `sw090b`).
  - **Held-out later primary (7 dates, frozen model evaluated once):** `sw091b`, `sw097a`, `sw100b`, `sw103a`, `sw115b`, `sw133b`, `sw134a` (alternates: `sw091a`, `sw100a`, `sw133a`).
- **Estimation:** Date-equal-weighted standardized ridge regression (equal total weight per training date summing to `N_train`, training-only weighted mean/SD standardization, unpenalized intercept, fixed `lambda = 10.0`).
- **Primary score:** Equal-date mean MSE gain across the 7 development dates in LODO CV:
  `gain = mean_d [ MSE_base(d) - MSE_cue(d) ]`.
- **Support floor (verdict = `INCONCLUSIVE (underpowered)` if unmet):**
  - At least 4 development dates each with `>= 3` `cue = 1` and `>= 3` `cue = 0` anchors, AND
  - At least `30` total `cue = 1` and `30` total `cue = 0` anchors on development primary tags.
- **Pass criteria (ALL must hold for `CANDIDATE POSITIVE (exploratory on reused dates)`; otherwise if support floor is met, verdict = `FAILED (retire prediction)`):**
  1. `gain_dev >= +0.005` AND relative MSE reduction `>= +1.0%`.
  2. Positive unstandardized `beta_cue > 0` in at least `5/7` LODO folds AND in the full 7-date development fit.
  3. Delete-one-date jackknife (dropping each date and refitting LODO from scratch): `min_jk_gain > 0`.
  4. Within-tag cyclic rotation control (1,000 random non-zero cyclic shifts of `cue` within each tag, fixed RNG seed `20261222`): one-sided `p_rot = (1 + count(rot >= obs)) / 1001 < 0.05`.
  5. **Placebo & transfer guards:**
     - **Pre-cue placebo:** Predicting `y_pre = ln(1 + arc_pre_5s)` from the 7 non-angular features (`depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) + `cue` must yield `placebo_gain < post_cue_gain`.
     - **Held-out later-date transfer:** When later primary dates meet the transfer floor (`>= 3` dates with `>= 1` of each cue class and `>= 15` total `cue = 1`), the frozen 7-date model must achieve `later_gain > 0`.

## Planned sensitivities and verification

Reported alongside the primary result (never used to rescue a failed primary verdict):

1. **Alternate tags** on multi-tag dates (`DEV_ALT` LODO; `LATER_ALT` frozen transfer).
2. **Finer 0.2 s step arc:** Replace `step = 0.5 s` with `step = 0.2 s` (`N_step = int(fs * Decimal("0.2"))` = 2 samples at both 10 Hz and 12.5 Hz; 25 consecutive step angles over 5 s, 5 over 1 s) for `arc_pre_5s`, `arc_during_1s`, and `arc_post_5s`.
3. **Settled wearers:** Subset with `arc_pre_5s <= 20.0 deg`.
4. **IPI-verified distinct callers:** Keep all `cue = 0` anchors and only `cue = 1` anchors with `|median_IPI(A) - median_IPI(B)| >= 0.15 ms` (using finite IPIs in `(0, 65535)`).
5. **Unspaced anchors:** All eligible anchors without the 5.0 s greedy spacing filter.
6. **Ridge regularization grid:** `lambda in {1.0, 10.0, 50.0}`.
7. **Pre-B1-only baseline & immediate-arc check:** Drop `during_arc_1s` from baseline; also test `ln(1 + arc_during_1s)` as immediate target.
8. **Strict clean entry:** Subset with `prior_a_clicking == 0`.
9. **Independent verification:**
   - `--selftest` in `score.py` verifying solver accuracy, bit-for-bit zero future sensor leakage, fast rotation parity against naive LODO, planted positive cumulative-arc recovery (including a turn-and-return maneuver with zero net turn!), and shared-state null behavior.
   - Completely independent `check.py` (zero imports from `score.py` or `overlap_turn.py`, independent MAT v5 & CSV parsers, exact `Decimal` timestamps, Cholesky decomposition linear solver) verifying `< 1e-6` parity on all counts, coefficients, LODO scores, jackknife, placebo, and later-date transfer.

## Repeatable commands

```sh
python3 -I experiments/overlap-suite/iter03/score.py --selftest
python3 -I experiments/overlap-suite/iter03/score.py "$D" --details
python3 -I experiments/overlap-suite/iter03/check.py "$D"
```
