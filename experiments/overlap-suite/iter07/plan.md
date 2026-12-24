# Plan: Iteration 07 (`vertical-shift`) — Does an overlapping companion coda predict a 10-second vertical movement response by the tag wearer?

Frozen before reading or scoring any input data files or outcomes for this question.

- **Iteration:** `overlap-suite/iter07` (`vertical-shift`).
- **Status of recordings:** Exploratory on reused Dominica sperm whale deployments (`S19A`, `S01`, `S06`). Although this plan is frozen prior to inspecting any vertical movement outcomes or overlap counts for this test, the underlying deployments have been analyzed in earlier work for other hypotheses, so any positive finding remains exploratory rather than an independent biological replication.

## Scientific question and competing explanations

When a tag-wearing sperm whale (B) starts a coda during an active vocal exchange, a companion whale (A) sometimes begins an overlapping coda during the first second of B's call (`[+0.010 s, +1.000 s]`). Previous overlap checks found that these entries are genuinely non-echo companion starts, while Iteration 1 tested 5-second 3D body-axis reorientation. Here we test whether an overlapping companion coda predicts a **vertical movement response** by wearer B over the next 10 seconds—either moving **deeper** (`Δdepth > 0`, consistent with initiating or accelerating a coordinated descent) or **changing vertical speed** (`|Δvspeed|`, consistent with halting, initiating, or accelerating vertical travel).

- **Tested predictions:**
  1. **Primary (`Y_dz` — signed 10 s depth displacement):** An overlapping companion entry (`overlap_entry = 1`) predicts a shift in wearer B's signed 10-second depth displacement `depth(t_pred + 10.0) - depth(t_pred)` (positive = deeper, directional expectation `beta_cue > 0`) beyond a baseline of B's current depth, prior vertical speeds, signed and unsigned pitch, recent 3D turning, opening click count, and recent bout calling activity.
  2. **Secondary (`Y_dv` — vertical-speed change magnitude):** An overlapping companion entry predicts a shift in `ln(0.05 + |vspeed_post_10s - vspeed_pre_5s|)` (directional expectation `beta_cue > 0`, i.e., larger vertical-speed change) beyond the same 11-feature causal baseline.
- **Strongest competing explanation (shared behavioral state / dive phase):** Overlapping codas may cluster at specific dive phases (e.g., surface social rests just before descent, or synchronized vertical travel) where depth change is already predictable from ongoing vertical velocity, depth, signed pitch, and vocal activity. Under this competing explanation, once the 11 causal baseline predictors are included, `overlap_entry` adds no genuine out-of-date forecast gain—or any apparent gain already appears in the 10 seconds *before* `t_B1` (pre-cue placebo) or under within-tag cyclic timing rotations.

## Exact definitions (frozen before scoring)

### Verified external inputs (stored outside the repository in `$D`)

1. **`S19A`** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `Whale`. Click times are reconstructed in exact `Decimal` arithmetic from `TsTo` and cumulative `ICI`s.
2. **`S01`** (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): used solely for an independent focal-role agreement cross-check on the seven development dates.
3. **`S06`** (`prh10.mat` at 10.0 Hz and `prh13.mat` at 12.5 Hz across the 21 tagged whales, verified against pinned SHA-256 digests): provides `fs`, `p`, `pitch`, `head`, and accelerometer `A`. On load, every `.mat` file is verified for little-endian MATLAB v5 (`IM`) header, `fs in {10.0, 12.5}`, radians range (`max|pitch| <= pi/2 + 0.15`, `max|head| <= pi + 0.15`), accelerometer norm `0.85 <= median(||A||) <= 1.15`, and `p[0]` is replaced with `p[1]`.

### Anchor eligibility, prediction time, cue, and spacing

- **Anchor:** One wearer B coda (`Focal == 1`, `nClicks >= 3`, valid finite `TsTo`, all `min(nClicks - 1, 40)` inter-click intervals finite and strictly positive, at least 2 ICIs) starting at `t_B1 = TsTo` (exact `Decimal` seconds).
- **Cross-tag credit dispute screen:** Identical to Iteration 1. On dates with multiple simultaneous tags in `S19A`, match valid codas across tags on the same date (`nClicks >= 3`, equal `nClicks` and `len(ICI)`, all gaps within `0.002 s`, within `±1.5 s` of the pair's modal rounded clock offset when `>= 5` gap-matched pairs share that modal bin, otherwise all gap-matched pairs). Exclude any wearer anchor that is simultaneously credited as `Focal == 1` on another tag on the same date.
- **Causal prediction time:** `t_pred = t_B1 + 1.0 s`. Every eligibility gate, baseline feature, and cue value uses strictly clicks and sensor samples at or before `t_pred`.
- **Sensor coverage and tag-release guard:**
  - Apply W02 tag-release cutoffs with a `30 s` safety margin (`end_idx = min(N, floor(fs * (release_s - 30)))` for tags in `W02_RELEASE`, else `max(0, N - ceil(fs * 30))`).
  - Require full finite sensor coverage over `[t_B1 - 11.0 s, t_pred + 10.0 s]` (i.e., `t_B1 - 11.0 >= 0`, `i_lo = floor(fs * (t_B1 - 11.0)) >= 0`, `i_hi = floor(fs * (t_pred + 10.0)) < end_idx`, and every sample `k in [i_lo, i_hi]` has finite `p[k]`, `pitch[k]`, `head[k]`). Also require valid trailing unit body-axis vectors (`||sum u_k|| >= 1e-6`) at `t_B1 - 5.0` and `t_B1`.
- **Active-exchange coverage guard:** Require at least one valid non-wearer (`Focal == 0`) coda in the same `REC` with `dt = t_A1 - t_B1` in `[-15.0 s, -0.010 s]`.
- **Cue (`overlap_entry` in `{0, 1}`):**
  - `overlap_entry = 1` if at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starts at `dt` in `[+0.010 s, +1.000 s]` AND passes the echo/shared-click screen: (1) fewer than 2 clicks within `0.002 s` of B's clicks in `[t_B1, t_pred]`; (2) if both codas have `>= 3` clicks in `[t_B1, t_pred]` with equal count, not all observed inter-click intervals match within `0.002 s`.
  - `overlap_entry = 0` otherwise.
  - **Abstain (exclude anchor)** if any valid coda with `Focal == 0` or blank `Focal` starts in `(-0.010 s, +0.010 s)`, if a blank-`Focal` coda starts in `[+0.010 s, +1.000 s]`, or if only echo-flagged non-wearer codas appear in `[+0.010 s, +1.000 s]` with no clean entry.
- **Causal greedy 10.0 s spacing:** Within each tag, sort all eligible anchors by `(t_B1, row_id)` without inspecting `cue` or outcomes, and retain greedily earliest-first with `t_B1_next >= t_B1_prev + 10.0 s`. This ensures 10-second outcome windows `[t_pred, t_pred + 10.0 s]` NEVER overlap.

### Depth metrics, targets, and 11 baseline features

Let `N1 = int(fs)` (`10` at `10.0 Hz`, `12` at `12.5 Hz`). At any time `t`, let `i = floor(fs * t)` and define:
- `depth(t)`: median of `p[i - N1 + 1 .. i]` (1-second trailing median, meters).
- `mean_pitch(t)`: arithmetic mean of `pitch[i - N1 + 1 .. i]` (signed radians).
- `u_bar(t)`: unit-normalized vector sum of `(cos(pitch_k)*cos(head_k), cos(pitch_k)*sin(head_k), -sin(pitch_k))` over `k in [i - N1 + 1, i]`.

**Targets:**
- **Primary (`Y_dz`):** `depth(t_pred + 10.0) - depth(t_pred)` (meters; positive = deeper).
- **Secondary (`Y_dv`):** `ln(0.05 + |vspeed_post_10s - vspeed_pre_5s|)`, where:
  - `vspeed_post_10s = (depth(t_pred + 10.0) - depth(t_pred)) / 10.0` (m/s),
  - `vspeed_pre_5s = (depth(t_pred) - depth(t_pred - 5.0)) / 5.0` (m/s).

**Baseline predictors (11 features, all strictly `<= t_pred`):**
1. `depth_pred`: `depth(t_pred)` (m)
2. `vspeed_pre_5s`: `(depth(t_pred) - depth(t_pred - 5.0)) / 5.0` (m/s)
3. `vspeed_pre_10s`: `(depth(t_B1) - depth(t_B1 - 10.0)) / 10.0` (m/s)
4. `vspeed_during_1s`: `depth(t_pred) - depth(t_B1)` (m/s, over the 1 s window `[t_B1, t_pred]`)
5. `mean_pitch`: signed `mean_pitch(t_pred)` (rad)
6. `abs_pitch`: `|mean_pitch(t_pred)|` (rad)
7. `prior_turn_5s`: `ln(1 + angle_deg(u_bar(t_B1 - 5.0), u_bar(t_B1)))`
8. `b_clicks_1s`: count of B's anchor clicks in `[t_B1, t_pred]`
9. `other_calls_15s`: count of valid non-wearer (`Focal == 0`) codas in the same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
10. `wearer_calls_15s`: count of valid wearer (`Focal == 1`) codas in the same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
11. `prior_a_clicking`: `1.0` if any valid non-wearer (`Focal == 0`) coda starting at or before `t_B1 - 0.010` has a click in `[t_B1, t_pred]`, else `0.0`

**Cue model:** Same 11 baseline features plus `overlap_entry` (12 predictors total).

### Estimation and date split

- **Model:** Date-equal-weighted standardized ridge linear regression (each training date receives equal total weight, normalized so weights sum to `N_train`), predictors standardized using training-only weighted mean and weighted SD, unpenalized intercept, fixed ridge penalty `lambda = 10.0`.
- **Development primary tags (7 dates, LODO CV):**
  `sw106a` (2014-04-16; alt `sw106b`), `sw114b` (2014-04-24), `sw119a` (2014-04-29; alt `sw119b`), `sw061b` (2015-03-02), `sw078a` (2015-03-19; alt `sw078c`), `sw085a` (2015-03-26), `sw090a` (2015-03-31; alt `sw090b`).
- **Held-out later primary tags (7 dates, frozen 7-date dev model scored once):**
  `sw091b` (2015-04-01; alt `sw091a`), `sw097a` (2015-04-07), `sw100b` (2015-04-10; alt `sw100a`), `sw103a` (2016-04-12), `sw115b` (2016-04-24), `sw133b` (2016-05-12, 12.5 Hz; alt `sw133a` 10 Hz), `sw134a` (2016-05-13, 12.5 Hz).

## Support floor, score, and decision gates

- **Primary score:** Equal-date mean MSE reduction in development LODO CV:
  `gain = mean_d [ MSE_base(d) - MSE_cue(d) ]`, and `rel_gain = gain / mean_d [ MSE_base(d) ]`.
- **Support floor (verdict = `INCONCLUSIVE (underpowered)` if unmet):**
  - At least **4 development dates** each with `>= 3` `cue = 1` AND `>= 3` `cue = 0` retained anchors; AND
  - At least **25 total `cue = 1`** AND **25 total `cue = 0`** retained development anchors (after 10 s spacing).
- **Pass gates (evaluated SEPARATELY for primary `Y_dz` and secondary `Y_dv`; ALL must pass for `CANDIDATE POSITIVE`, else `FAILED` once support floor is met):**
  1. **Gate 1 (effect size):** `rel_gain >= 1.0%` (`0.01`) AND `gain >= +0.05 m²` for `Y_dz` (`>= +0.005` for `Y_dv`).
  2. **Gate 2 (sign consistency):** Non-zero full-fit `beta_cue` and same `beta_cue` sign in at least **5 of 7** LODO training folds (explicitly noting whether sign matches directional expectation `beta_cue > 0`).
  3. **Gate 3 (delete-one-date jackknife):** Dropping each development date in turn and refitting completely leaves `gain > 0` for every omitted date (`jk_min > 0`).
  4. **Gate 4 (within-tag cyclic rotation control):** Over 1,000 random non-zero cyclic shifts of the `cue` vector within each development tag (refitting LODO on each shift), one-sided `p_rot = (1 + count(rot_gain >= obs_gain)) / 1001 < 0.05`.
  5. **Gate 5a (pre-cue placebo):**
     - For `Y_dz`: predicting pre-cue 10 s depth displacement `Y_dz_pre = depth(t_B1) - depth(t_B1 - 10.0)` from the 8 non-vspeed baseline features (`depth_pred`, `mean_pitch`, `abs_pitch`, `prior_turn_5s`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) + `cue` must yield `placebo_gain < post_cue_gain`.
     - For `Y_dv`: predicting pre-cue vertical-speed change `Y_dv_pre = ln(0.05 + |((depth(t_B1) - depth(t_B1 - 5.0))/5.0) - ((depth(t_B1 - 5.0) - depth(t_B1 - 10.0))/5.0)|)` from the same 8 non-vspeed baseline features + `cue` must yield `placebo_gain < post_cue_gain`.
  6. **Gate 5b (held-out later-date transfer):** On the 7 later primary tags (frozen dev model scored once), `later_gain > 0` when the later-date transfer floor is met (`>= 3` dates with both `cue=1` and `cue=0` and `>= 15` total `cue=1`); if unmet, later-date results are reported descriptively without upgrading or failing the verdict.

## Planned sensitivities and verification

Reported alongside primary results (never used to rescue a failed primary verdict):
1. Alternate tags on multi-tag dates (`DEV_ALT`, `LATER_ALT`).
2. Shallow-only subset (`depth(t_pred) <= 20.0 m`).
3. Deep-only subset (`depth(t_pred) > 20.0 m`).
4. IPI-verified distinct callers (`cue = 0`, or `cue = 1` with `|median_IPI(A) - median_IPI(B)| >= 0.15 ms`).
5. Unspaced anchors (all eligible anchors without the 10.0 s greedy spacing).
6. Ridge penalty grid `lambda in {1.0, 10.0, 50.0}`.
7. `S01` vs `S19A` focal-label cross-check on development anchors.
8. Independent second implementation (`check.py`, zero shared imports, independent MAT v5 parser, exact `Decimal` timestamps, Cholesky linear solver) required to match all counts, exclusions, coefficients, and MSE scores within `< 1e-6`.

### Repeatable commands

```sh
python3 -I experiments/overlap-suite/iter07/score.py --selftest
python3 -I experiments/overlap-suite/iter07/score.py "$D" --details
python3 -I experiments/overlap-suite/iter07/check.py "$D"
```
