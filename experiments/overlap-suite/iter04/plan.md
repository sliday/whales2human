# Plan: Iteration 04 (`yaw-vs-pitch`) — Does an overlapping companion coda predict horizontal heading turns (yaw) or vertical pitch tilts?

Frozen before running any analysis or inspecting any real-data outcomes for this axis decomposition.

- **Track:** Overlap-suite Iteration 04 (`yaw-vs-pitch`), following Iteration 1 (`experiments/overlap-turn-plan.md`, 3D body-axis turn angle).
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S01`, `S06`). Although this plan and all scoring code are frozen before running on real data for this axis decomposition, the underlying recordings have been examined in prior studies and in Iteration 1, so this test cannot serve as independent biological replication.

## Scientific question and competing explanations

In Iteration 1, a 3D body-axis turn angle combined horizontal heading turns (yaw) and vertical body tilting (pitch) into a single scalar angle over `[t_pred, t_pred + 5.0 s]`. Here we decompose that movement response into its horizontal and vertical components to test whether an overlapping companion coda (`overlap_entry`) specifically predicts:

1. **Primary target — Horizontal heading turn (`|Δyaw|`):** A larger horizontal compass heading turn over `[t_pred, t_pred + 5.0 s]` (`Y_yaw = ln(1 + deg(|Δyaw|))`) with a positive fitted cue coefficient `beta_cue > 0`, consistent with lateral reorientation toward a companion at similar depth.
2. **Secondary target — Vertical pitch tilt (`|Δpitch|`):** A larger vertical pitch magnitude change over `[t_pred, t_pred + 5.0 s]` (`Y_pitch = ln(1 + deg(|Δpitch|))`), tested independently under the same gates to determine whether the overlap effect is specific to horizontal yaw, specific to vertical pitch, or shared across both axes.

- **Strongest competing explanation (shared behavioral state / ongoing maneuver):** Overlapping codas cluster during active social or dive-transition periods in which whales are already turning horizontally and/or pitching vertically. Once we condition on the wearer's axis-specific prior 5 s net change, prior 5 s peak internal excursion, axis-specific change during `[t_B1, t_pred]`, depth, vertical speed, pitch magnitude, opening click count, and recent bout calling rates, `overlap_entry` adds no out-of-sample forecast gain—or any apparent gain already appears *before* `t_B1` (pre-cue placebo) or under within-tag cyclic rotations.

## Exact definitions (frozen before scoring)

### Sources and checksums (external input directory `$D`)

1. **`S19A`** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `Whale`. Click times are reconstructed with exact `Decimal` arithmetic from `TsTo` and cumulative `ICI`s.
2. **`S01`** (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): used only for descriptive focal-label agreement cross-checks on the seven development dates.
3. **`S06` v2** (`prh10.mat` at 10.0 Hz and `prh13.mat` at 12.5 Hz): verified against pinned SHA-256 digests before reading. Little-endian MATLAB v5 (`IM` header); extract `fs`, `p`, `pitch`, `head` (and verify `A` median norm `0.85 <= median(||A||) <= 1.15` when present). Verify `pitch` and `head` are in radians (`max(|pitch|) <= pi/2 + 0.15`, `max(|head|) <= pi + 0.15`). Replace `p[0] = p[1]`. Apply W02 release cutoffs with a 30 s safety buffer (`release_s - 30 s` for tags with a W02 release flag; 30 s before file end otherwise).

### Unit of observation, causal prediction time, and eligibility

All timing comparisons use exact `decimal.Decimal`.

- **Anchor:** One wearer B coda (`Focal == 1`, `nClicks >= 3`, valid finite `TsTo`, positive finite `ICI`s) starting at `t_B1 = TsTo`.
- **Causal prediction time:** `t_pred = t_B1 + 1.0 s`. Every eligibility gate, baseline feature, and cue value uses **strictly** clicks and sensor samples at or before `t_pred`.
- **Cross-tag credit dispute screen:** Match codas across simultaneous tags on the same date (`nClicks >= 3`, all gaps `ICI1..ICI_{n-1}` within `0.002 s`, within `±1.5 s` of modal rounded clock offset when `>= 5` gap-matched pairs share that modal bin, else all gap-matched pairs). Exclude any wearer anchor that is also credited as `Focal == 1` on another simultaneous tag on the same date.
- **Active-exchange coverage guard:** Require at least one valid `Focal == 0` coda in the same `REC` starting in `[t_B1 - 15.0 s, t_B1 - 0.010 s]`.
- **Cue (`overlap_entry` in `{0, 1}`):**
  - `1` if at least one valid `Focal == 0` coda in the same `REC` starts at `t_A1` in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` and passes the echo/shared-click screen (does not share `>= 2` clicks within `0.002 s` of B's clicks in `[t_B1, t_pred]`, and if both have `>= 3` clicks in `[t_B1, t_pred]` with the same count, does not match all observed inter-click intervals within `0.002 s`).
  - `0` if no such `Focal == 0` coda starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`, provided no ambiguity condition triggers.
  - **Abstain (exclude anchor)** if any valid `Focal == 0` or blank-`Focal` coda starts in `(t_B1 - 0.010 s, t_B1 + 0.010 s)`, or any valid blank-`Focal` coda starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`, or an echo-flagged `Focal == 0` coda starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` with no clean entry.
- **Sensor coverage guard:** Require `t_B1 - 6.0 >= 0` and valid finite sensor samples over all trailing 1 s windows needed from `t_B1 - 5.0 s` through `t_pred + 5.0 s` (`i < end_idx`).
- **Causal compass-singularity guard (Primary yaw ONLY):**
  - When a whale is nearly vertical, horizontal heading (`head`) approaches a compass singularity. To guard against this **strictly causally** (NEVER gating on future `pitch(t_pred + 5.0)`), the primary yaw analysis requires:
    `abs(mean_pitch(t_B1)) <= pi/3` (60°) AND `abs(mean_pitch(t_pred)) <= pi/3` (60°),
    plus `||sum_k (cos(head_k), sin(head_k))|| >= 1e-6` at every required 1 s trailing window (`t_B1 - 5.0`, `t_B1 - 0.5*m` for `m=1..10`, `t_B1`, `t_pred`, `t_pred + 5.0`).
  - The secondary pitch analysis retains **all valid pitches without the 60° filter** (and without the horizontal vector norm filter).
- **Causal non-overlapping spacing:** Within each tag, after applying all causal eligibility gates above (without inspecting cue or outcome), retain anchors greedily earliest-first with `t_B1_next >= t_B1_prev + 5.0 s`. Because primary yaw applies the causal 60° pitch gate before spacing while secondary pitch does not, spacing is run independently on each target's eligible anchor pool.

### Axis-specific targets and baseline features

For any timestamp `t`, let `i = floor(fs * t)` and `N1 = int(fs)` (`10` at 10.0 Hz, `12` at 12.5 Hz). Trailing windows span `k in [i - N1 + 1, i]` (strictly `<= t`).

- **Horizontal heading unit vector `h_bar(t)`:**
  `hx = sum_k cos(head_k)`, `hy = sum_k sin(head_k)`, `norm = sqrt(hx^2 + hy^2)`, `h_bar(t) = (hx / norm, hy / norm)` (require `norm >= 1e-6`).
  `yaw_deg(t1, t2) = degrees(arccos(clip(h_bar(t1) · h_bar(t2), -1.0, 1.0)))`.
  - **Primary target:** `Y_yaw = ln(1 + yaw_deg(t_pred, t_pred + 5.0))`.
- **Vertical mean pitch `p_bar(t)`:**
  `p_bar(t) = (1 / N1) * sum_k pitch_k` (radians).
  `pitch_deg(t1, t2) = degrees(|p_bar(t2) - p_bar(t1)|)`.
  - **Secondary target:** `Y_pitch = ln(1 + pitch_deg(t_pred, t_pred + 5.0))`.

- **Baseline predictors (10 features per target, all strictly `<= t_pred`):**
  1. `prior_yaw_5s` (`ln(1 + yaw_deg(t_B1 - 5.0, t_B1))`) OR `prior_pitch_5s` (`ln(1 + pitch_deg(t_B1 - 5.0, t_B1))`)
  2. `prior_yaw_path_5s` (`ln(1 + max_{m=1..10} yaw_deg(t_B1 - 0.5*m, t_B1))`) OR `prior_pitch_path_5s` (`ln(1 + max_{m=1..10} pitch_deg(t_B1 - 0.5*m, t_B1))`)
  3. `during_yaw_1s` (`ln(1 + yaw_deg(t_B1, t_pred))`) OR `during_pitch_1s` (`ln(1 + pitch_deg(t_B1, t_pred))`)
  4. `depth`: median `p` over `[i_pred - N1 + 1, i_pred]` (m)
  5. `vspeed_5s`: `(depth(t_pred) - depth(t_pred - 5.0)) / 5.0` (m/s)
  6. `abs_pitch`: `abs(p_bar(t_pred))` (rad)
  7. `b_clicks_1s`: count of B's anchor clicks in `[t_B1, t_pred]`
  8. `other_calls_15s`: count of valid `Focal == 0` codas in same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  9. `wearer_calls_15s`: count of valid `Focal == 1` codas in same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  10. `prior_a_clicking`: `1.0` if any valid `Focal == 0` coda starting strictly before `t_B1` (`dt <= -0.010`) has a click in `[t_B1, t_pred]`, else `0.0`.
- **Cue model:** Same 10 baseline predictors plus `overlap_entry` (11 predictors).

### Tag split, estimation, score, and decision gates

- **Primary development tags (7 dates, LODO CV):** `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`.
- **Alternate development tags:** `sw106b`, `sw114b`, `sw119b`, `sw061b`, `sw078c`, `sw085a`, `sw090b`.
- **Primary held-out later tags (7 dates, frozen 7-date dev model scored once):** `sw091b`, `sw097a`, `sw100b`, `sw103a`, `sw115b`, `sw133b`, `sw134a`.
- **Alternate held-out later tags:** `sw091a`, `sw097a`, `sw100a`, `sw103a`, `sw115b`, `sw133a`, `sw134a`.
- **Model:** Date-equal-weighted standardized ridge regression (equal total weight per training date, weights normalized to sum to `N_train`; weighted mean 0 and weighted SD 1 fitted on training dates only; unpenalized intercept; fixed `lambda = 10.0`).
- **Score:** Equal-date mean MSE gain across development dates in LODO CV:
  `gain = mean_d [ MSE_base(d) - MSE_cue(d) ]`.
- **Support floor (inconclusive if unmet):** `>= 4` mixed development dates each with `>= 3` `cue = 1` and `>= 3` `cue = 0`, AND `>= 30` total `cue = 1` and `>= 30` total `cue = 0` retained development anchors.
- **Pass criteria (applied to primary yaw, and evaluated separately under the same rules for secondary pitch):**
  1. `gain_dev >= +0.005` AND relative MSE reduction `>= 1.0%`.
  2. `beta_cue > 0` in `>= 5/7` LODO training folds AND in the full 7-date development fit.
  3. Delete-one-date jackknife: dropping each development date in turn and refitting leaves `gain > 0` for every omitted date (`jk_min > 0`).
  4. Within-tag cyclic rotation control (1,000 random non-zero cyclic shifts of `cue` within each development tag, refitting each shift): one-sided `p_rot = (1 + count(rot >= obs)) / 1001 < 0.05`.
  5. **Pre-cue placebo & transfer guard:**
     - Pre-cue placebo predicting `prior_yaw_5s` (or `prior_pitch_5s`) from features `[depth, vspeed_5s, abs_pitch, b_clicks_1s, other_calls_15s, wearer_calls_15s, prior_a_clicking]` + `cue` must have `placebo_gain < post_cue_gain`.
     - Held-out later-date transfer (frozen 7-date dev model scored once) must have `later_gain > 0` whenever later dates meet the transfer floor (`>= 3` mixed dates with `>= 1` of each cue class AND `>= 15` total `cue = 1`); otherwise later dates are reported descriptively.

## Planned sensitivities and verification

1. **Synthetic `--selftest` (run before real data):**
   - Exact linear solver accuracy (`< 1e-12`) and parity between fast Schur-complement rotation scoring and full LODO refit (`< 1e-12`).
   - Bit-for-bit zero future sensor leakage (perturbing `p`, `pitch`, `head` strictly after `t_pred` leaves all features, eligibility, and cue bit-for-bit identical while changing `Y_yaw` and `Y_pitch`, and confirms steep future `pitch(t_pred + 5.0)` does NOT exclude a yaw anchor).
   - Planted positive recovery (`+10°` yaw / pitch response passes gain, fold sign, and rotation gates) and shared-state null (no false positive).
2. **Sensitivities (for both primary yaw and secondary pitch, never used to rescue a failed primary verdict):**
   - Alternate dev tags and alternate later tags.
   - Shallow-only (`depth <= 50.0 m`).
   - Settled wearers (`prior_yaw_path_5s <= ln(1 + 15.0)` for yaw; `prior_pitch_path_5s <= ln(1 + 15.0)` for pitch).
   - IPI-verified distinct callers (`cue == 0` or `|median_IPI(A) - median_IPI(B)| >= 0.15 ms`).
   - Unspaced anchors (omitting 5.0 s greedy spacing).
   - Ridge regularization grid `lambda in {1.0, 10.0, 50.0}`.
   - Cross-check diagnostic: secondary pitch evaluated on the primary yaw non-vertical subset (`|mean_pitch| <= 60°` at `t_B1` and `t_pred`), and pre-B1-only baseline (dropping `during_yaw_1s` / `during_pitch_1s`).
3. **Independent verification (`check.py`):**
   - Completely independent implementation (zero imports from `score.py` or `experiments/overlap_turn.py`), independent MATLAB v5 parser, exact `Decimal` timing, and Cholesky decomposition ridge solver, asserting `< 1e-6` parity on all counts, coefficients, LODO scores, jackknife, placebo, and later-date transfer.
4. **Commands:**
   ```sh
   python3 -I experiments/overlap-suite/iter04/score.py --selftest
   python3 -I experiments/overlap-suite/iter04/score.py "$D" --details
   python3 -I experiments/overlap-suite/iter04/check.py "$D"
   ```
