# Plan: Iteration 02 (`turn-horizons`) — Fast (2 s) and Sustained (15 s) Body-Axis Turn Horizons After an Overlapping Companion Coda

Frozen before running on real data or inspecting any 2 s or 15 s outcome scores.

- **Track:** Overlap-suite Iteration 02 (`turn-horizons`), following Iteration 01 (`overlap-turn`, 5 s horizon).
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S01`, `S06`). Although this plan is frozen before scoring any 2 s or 15 s turn outcomes, the underlying recordings have been examined in prior studies for other questions, so this test cannot count as independent biological replication.

## Scientific question and competing explanations

Iteration 01 tested whether an overlapping companion coda (`overlap_entry`) predicts a larger 3D forward body-axis turn by the tag wearer over the next 5.0 s (`[t_pred, t_pred + 5.0]`). Here we test whether the 5.0 s window missed a genuine physical reorientation at either a **faster** or a **slower** timescale:

1. **Short horizon (`H = 2.0 s`, fast reflex):** An overlapping companion entry triggers a rapid reflexive head/body orientation shift within `[t_pred, t_pred + 2.0 s]` that relaxes or reverses before 5 s.
2. **Long horizon (`H = 15.0 s`, sustained reorientation):** An overlapping companion entry initiates a gradual, sustained trajectory or heading reorientation over `[t_pred, t_pred + 15.0 s]` that has barely accumulated after 5 s.

- **Tested prediction (timescale-specific social reorientation):** At `H = 2.0 s` and/or `H = 15.0 s`, adding the causal `overlap_entry` indicator to a baseline of the wearer's horizon-matched prior turning, 5 s prior turning and path excursion, 1 s during-coda turn, depth, vertical speed, pitch, opening click count, and recent bout calling activity reduces held-out leave-one-date-out (LODO) MSE on `Y_H = ln(1 + theta_post_H)`, with a **positive** fitted cue coefficient (`beta_cue > 0`).
- **Strongest competing explanation (shared behavioral state / ongoing maneuver):** Overlapping codas cluster during close-range, high-activity social stretches in which whales are already maneuvering across both short and long timescales. Once we control for horizon-matched prior turning (`prior_turn_Hs`), 5 s prior turn and peak excursion (`prior_turn_5s`, `prior_path_5s`), immediate turn during `[t_B1, t_pred]`, depth, vertical speed, pitch, opening clicks, and bout calling rates, `overlap_entry` adds no out-of-sample forecast gain—or any apparent gain already appears *before* `t_B1` (pre-cue placebo) or fails within-tag cyclic timing rotations.

## Exact definitions (decided before scoring)

### Sources and checksums (all kept external in `$D`, SHA-256 verified before reading)

1. **`S19A`** (`Assayag et al. 2026`, `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `Whale`. Click times are reconstructed exactly in `decimal.Decimal` from `TsTo` and cumulative `ICI`s. Derived pairing/history columns are ignored.
2. **`S01`** (`Sharma et al. 2024`, `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): optional descriptive role cross-check on development dates only.
3. **`S06` v2** (`Jacobs et al. 2024`): 21 processed `prh10.mat` (10 Hz) and `prh13.mat` (12.5 Hz) little-endian MATLAB v5 files (`fs`, `p`, `pitch`, `head`, `A`), verified against the 21 pinned SHA-256 digests from Iteration 01.

### Unit of observation, prediction time, and causal eligibility

Exact parity with Iteration 01 for anchor, cue, and dispute screening:

- **Anchor:** One valid wearer B coda (`Focal == 1`, `nClicks >= 3`, finite `TsTo`, all `min(nClicks - 1, 40)` inter-click intervals strictly positive and finite, at least 2 intervals) starting at `t_B1 = TsTo` (exact `Decimal` tag-file seconds).
- **Prediction time:** `t_pred = t_B1 + 1.0 s`. Every eligibility gate, baseline feature, and cue value uses **strictly** clicks and sensor samples at or before `t_pred`.
- **Cross-tag credit dispute screen:** Across all tags in `S19A` on the same recording date, match valid codas with identical `nClicks` and `len(icis)` whose intervals all agree within `0.002 s`. If the modal rounded timestamp offset has count `>= 5`, retain matches within `±1.5 s` of that modal offset; otherwise retain all gap-matched pairs. Exclude any anchor row whose coda is credited as `Focal == 1` on two simultaneous tags.
- **Active-exchange coverage guard:** Require at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starting in `[t_B1 - 15.0 s, t_B1 - 0.010 s]`.
- **Cue (`overlap_entry` in `{0, 1}`):**
  - `1` if at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` AND passes the echo/shared-click screen:
    1. Shares `< 2` clicks within `0.002 s` of B's observed clicks in `[t_B1, t_pred]`.
    2. If both codas have `>= 3` observed clicks in `[t_B1, t_pred]` and equal observed click counts, does not match all observed inter-click intervals within `0.002 s`.
  - `0` if no valid non-wearer coda starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` and no ambiguity flag is triggered.
  - **Ambiguity exclusion (abstain):** Exclude the anchor if any valid coda with `Focal == 0` or blank `Focal` starts in `(t_B1 - 0.010 s, t_B1 + 0.010 s)`, if any valid coda with blank `Focal` starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`, or if at least one non-wearer coda in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` is flagged by the echo/shared-click screen and no other clean entry exists.
- **Sensor integrity and release guard:**
  - Verify little-endian MATLAB v5 (`IM`), `fs in {10.0, 12.5}`, `pitch` and `head` in radians (`max |pitch| <= pi/2 + 0.15`, `max |head| <= pi + 0.15`), and accelerometer gravity norm `0.85 <= median(||A||) <= 1.15` (column-major `N x 3` matrix `A`).
  - Replace `p[0] = p[1]`.
  - Apply W02 tag-release cutoffs with a 30 s safety margin (`W02_RELEASE[tag] - 30 s` for tags in W02; `30 s` before file end otherwise).

### Two prespecified horizons (evaluated cleanly and separately)

Define the 3D forward body-axis unit vector at sample `k`:
`u_k = (cos(pitch_k) * cos(head_k), cos(pitch_k) * sin(head_k), -sin(pitch_k))`.
For any time `t`, let `i = floor(fs * t)` and `N1 = int(fs)` (10 at 10 Hz, 12 at 12.5 Hz). The strictly past-only 1-second trailing mean axis `u_bar(t)` normalizes the vector sum of `u_k` over `k in [i - N1 + 1, i]` (excluded if any sample is non-finite, out of bounds `[0, end_idx)`, or vector sum norm `< 1e-6`). Let `angle(u, v) = degrees(arccos(clip(u · v, -1, 1)))`.

1. **Short horizon (`H = 2.0 s`, fast reflex):**
   - **Target:** `Y_2s = ln(1 + angle(u_bar(t_pred), u_bar(t_pred + 2.0)))`.
   - **Sensor coverage:** `[t_B1 - 6.0 s, t_pred + 2.0 s]` (`t_B1 - 6.0 >= 0`, all required trailing 1 s windows finite and `< end_idx`).
   - **Causal greedy spacing:** Within each tag (sorted by `(t_B1, row_id)`), retain earliest-first with `t_B1_next >= t_B1_prev + 2.0 s` so `[t_pred, t_pred + 2.0 s]` outcome windows do not overlap.
   - **Pre-cue placebo target:** `Y_pre_2s = ln(1 + angle(u_bar(t_B1 - 2.0), u_bar(t_B1)))`.
   - **Development support floor:** `>= 4` mixed development dates (each with `>= 3` `cue = 1` and `>= 3` `cue = 0`), AND `>= 30` total `cue = 1` and `>= 30` total `cue = 0` retained dev anchors.
   - **Later-date transfer floor:** `>= 3` later dates with both cue classes (`>= 1` each) and `>= 15` total `cue = 1` retained later anchors.

2. **Long horizon (`H = 15.0 s`, sustained reorientation):**
   - **Target:** `Y_15s = ln(1 + angle(u_bar(t_pred), u_bar(t_pred + 15.0)))`.
   - **Sensor coverage:** `[t_B1 - 16.0 s, t_pred + 15.0 s]` (`t_B1 - 16.0 >= 0`, all required trailing 1 s windows finite and `< end_idx`).
   - **Causal greedy spacing:** Within each tag (sorted by `(t_B1, row_id)`), retain earliest-first with `t_B1_next >= t_B1_prev + 15.0 s` so `[t_pred, t_pred + 15.0 s]` outcome windows do not overlap.
   - **Pre-cue placebo target:** `Y_pre_15s = ln(1 + angle(u_bar(t_B1 - 15.0), u_bar(t_B1)))`.
   - **Development support floor:** `>= 4` mixed development dates (each with `>= 3` `cue = 1` and `>= 3` `cue = 0`), AND `>= 20` total `cue = 1` and `>= 20` total `cue = 0` retained dev anchors (adjusted for the 3x wider 15 s non-overlapping spacing).
   - **Later-date transfer floor:** `>= 3` later dates with both cue classes (`>= 1` each) and `>= 10` total `cue = 1` retained later anchors.

### Baseline predictors (11 features per horizon, all strictly `<= t_pred`)

1. `prior_turn_Hs`: `ln(1 + angle(u_bar(t_B1 - H), u_bar(t_B1)))` (`H = 2.0` or `H = 15.0`)
2. `prior_turn_5s`: `ln(1 + angle(u_bar(t_B1 - 5.0), u_bar(t_B1)))`
3. `prior_path_5s`: `ln(1 + max_{m=1..10} angle(u_bar(t_B1 - 0.5 * m), u_bar(t_B1)))`
4. `during_turn_1s`: `ln(1 + angle(u_bar(t_B1), u_bar(t_pred)))`
5. `depth`: median `p` over `k in [i_pred - N1 + 1, i_pred]` (m)
6. `vspeed_5s`: `(depth(t_pred) - depth(t_pred - 5.0)) / 5.0` (m/s)
7. `abs_pitch`: `abs(mean(pitch_k))` over `k in [i_pred - N1 + 1, i_pred]` (rad)
8. `b_clicks_1s`: count of B's anchor clicks in `[t_B1, t_pred]`
9. `other_calls_15s`: count of valid non-wearer (`Focal == 0`) codas in the same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
10. `wearer_calls_15s`: count of valid wearer (`Focal == 1`) codas in the same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
11. `prior_a_clicking`: `1.0` if any valid non-wearer (`Focal == 0`) coda starting at `<= t_B1 - 0.010` has a click in `[t_B1, t_pred]`, else `0.0`.

- **Cue model:** The 11 baseline predictors plus `overlap_entry` (12 predictors total).
- **Pre-cue placebo baseline:** The 7 non-turn predictors (`depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) plus `overlap_entry`, predicting `Y_pre_Hs`.
- **Estimation:** Date-equal-weighted standardized ridge regression (weights normalized to sum to `N_train` with equal total weight per training date; predictors standardized on training dates only; unpenalized intercept; `lambda = 10.0`).

## Date split and primary tags (frozen from Iteration 01)

- **Development primary (7 dates, LODO CV):** `sw106a` (2014-04-16), `sw114b` (2014-04-24), `sw119a` (2014-04-29), `sw061b` (2015-03-02), `sw078a` (2015-03-19), `sw085a` (2015-03-26), `sw090a` (2015-03-31).
- **Development alternates:** `sw106b`, `sw114b`, `sw119b`, `sw061b`, `sw078c`, `sw085a`, `sw090b`.
- **Held-out later primary (7 dates, frozen dev model scored once):** `sw091b` (2015-04-01), `sw097a` (2015-04-07), `sw100b` (2015-04-10), `sw103a` (2016-04-12), `sw115b` (2016-04-24), `sw133b` (2016-05-12, 12.5 Hz; blank `Focal` handled cleanly), `sw134a` (2016-05-13, 12.5 Hz).
- **Held-out later alternates:** `sw091a`, `sw097a`, `sw100a`, `sw103a`, `sw115b`, `sw133a`, `sw134a`.

## Score, pass/fail/inconclusive gates

- **Primary score (per horizon):** Equal-date mean MSE gain across eligible development dates in LODO CV:
  `gain_dev = mean_d [ MSE_base(d) - MSE_cue(d) ]`.
- **Five pass gates (evaluated independently for each horizon; a horizon passes only if its support floor is met AND all 5 gates pass; overall iteration is CANDIDATE POSITIVE if either horizon independently passes all 5 gates):**
  1. **Gain magnitude:** `gain_dev >= +0.005` AND relative MSE reduction `>= 1.0%`.
  2. **Sign consistency:** Positive unstandardized `beta_cue > 0` in at least `5/7` LODO training folds AND in the full 7-date dev fit.
  3. **Delete-one-date jackknife:** Dropping each dev date in turn and refitting completely leaves `gain > 0` for every omitted date (`min_jk_gain > 0`).
  4. **Within-tag cyclic rotation control:** Over 1,000 random non-zero cyclic shifts of the `cue` vector within each dev tag, one-sided `p_rot = (1 + count(rot >= obs)) / 1001 < 0.05`. (We also note Bonferroni-adjusted `p_rot < 0.025` for the 2-horizon family.)
  5. **Pre-cue placebo & held-out later-date transfer guard:**
     - `placebo_gain < gain_dev` (pre-cue `Y_pre_Hs` gain must be strictly smaller than post-cue gain).
     - `gain_later > 0` when the later-date transfer floor is met; otherwise later dates are reported descriptively without upgrading the verdict.
- **Per-horizon verdict:**
  - Support floor unmet -> `INCONCLUSIVE (underpowered)`
  - Support floor met & all 5 gates pass -> `CANDIDATE POSITIVE (exploratory on reused dates)`
  - Support floor met & any gate fails -> `FAILED (retire prediction)`

## Planned sensitivities and verification

1. **Self-tests (`score.py --selftest`, run before touching real data):** Linear solver accuracy, Schur-complement rotation solver parity (`< 1e-12`), bit-for-bit zero future sensor leakage for both `H = 2.0 s` and `H = 15.0 s`, recovery of a planted `+10°` turn response, and null behavior on a shared-state-only series.
2. **Sensitivities (both horizons, reported beside primary, never used to rescue a failed primary verdict):**
   - Alternate dev tags and alternate later tags.
   - Settled wearers (`prior_path_5s <= ln(1 + 15.0)`).
   - Unspaced anchors (no `H`-second greedy spacing).
   - Ridge regularization grid `lambda in {1.0, 10.0, 50.0}`.
   - Equal-date raw-degree MAE (clipped `>= 0`).
3. **Independent second implementation (`check.py`):** Zero imports from `score.py` or `overlap_turn.py`; independent MAT v5 parser (including `A` gravity norm check), exact `Decimal` timestamps, Cholesky ridge solver, asserting exact parity (`< 1e-6`) on all counts, exclusions, coefficients, LODO scores, jackknife, placebo, later-date transfer, and sensitivities for both horizons.
4. **Repeatable commands (pure Python 3.12 standard library):**
   ```sh
   python3 -I experiments/overlap-suite/iter02/score.py --selftest
   python3 -I experiments/overlap-suite/iter02/score.py "$D" --details
   python3 -I experiments/overlap-suite/iter02/check.py "$D"
   ```
