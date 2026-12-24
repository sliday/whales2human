# Plan: Does an overlapping companion coda predict a larger body turn by the tag wearer?

Frozen before downloading or inspecting any input data files or outcomes for this question.

- **Track:** `[NEW]` (assign `T-<PR number>` once a draft PR exists; parent goal: Stage 4 · Listener in [AGENTS.md](../AGENTS.md), related to [T01 dive intentions](../theories/current/dive-intention.md), [T-13 recipient turns](../theories/failed/recipient-turn.md), [T-131 matched replies](../theories/failed/matched-reply.md), and the published overlap premise in [Schulz et al. 2008, S131S](../SOURCES.md#s131s-coda-matching-study)).
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S01`, `S06`). Although this plan is frozen before looking at any overlap counts or turn outcomes for this hypothesis, the recordings have been examined in prior studies for other questions, so this test cannot count as independent biological replication.

## Scientific question and competing explanations

When a tag-wearing sperm whale (B) begins a coda during an active vocal exchange with another whale, another whale (A) sometimes starts a coda during the first second of B's call (an overlapping / chorusing entry) rather than calling outside that window. Earlier repository checks (#104, #457) found that other-voice onsets inside a wearer's coda exceed uniform timing and are not mostly shared clicks or echoes, while acoustic follow-ups (#435, #532) found no reliable slowdown or lengthening of B's coda itself. Here we test whether an overlapping companion entry predicts a **physical movement response** by the tag wearer over the next 5 seconds.

- **Tested prediction (social reorientation / attention response):** An overlapping companion entry draws wearer B to reorient its body axis more over the next 5 s than a comparable wearer coda in the same active exchange where no companion enters during the first second. Adding the `overlap_entry` indicator to a baseline of B's prior turning, depth, vertical speed, posture, opening clicks and recent calling activity reduces held-out prediction error on `ln(1 + turn_deg)`, with a **positive** fitted cue coefficient.
- **Strongest competing explanation (shared behavioral state / ongoing maneuver):** Overlapping codas cluster during close-range, high-activity social stretches in which whales are already turning and maneuvering together. Once we control for B's prior 5 s net turn, prior 5 s peak internal turn excursion (guarding against the hidden turn-in-progress artifact from [T-13](../theories/failed/recipient-turn.md)), turn during `[t_B1, t_pred]`, depth, vertical speed, pitch, B's own opening click count, and recent bout calling rate, an overlapping entry adds no forecast gain—or any apparent gain already appears *before* `t_B1` or under within-tag timing rotations.

## Exact definitions (decided before scoring)

### Sources and checksums (all kept outside the checkout in `$D`)

1. **[S19A](../SOURCES.md#s19a-retagged-deployment)** (`Assayag et al. 2026`, `dswp-2014-2016-retagged-maor-2025.csv`, pinned SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `Whale` and `IDN`. We reconstruct click times from `TsTo` and cumulative `ICI`s and ignore any derived pairing/history columns.
2. **[S01](../SOURCES.md#s01-dominica-dialogues)** (`Sharma et al. 2024`, `sperm-whale-dialogues.csv`, pinned SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): used only for an independent role/attribution cross-check against `S19A` on the seven development dates.
3. **[S06](../SOURCES.md#s06-depth-and-posture)** (`Jacobs et al. 2024`, Mendeley Data v2, CC BY 4.0): processed `prh10.mat` (10 Hz) and `prh13.mat` (12.5 Hz) tag sensor files (`fs`, `p`, `pitch`, `head`), verified against the pinned SHA-256 digests in `experiments/inputs.sha256` and `experiments/recipient/inputs.sha256`.

### Unit of observation, prediction time and causal eligibility

- **Anchor (unit of comparison):** One wearer B coda (`Focal == 1`, `nClicks >= 3`, valid finite `TsTo` and inter-click intervals) on a primary tag, starting at `t_B1 = TsTo` (in tag-file seconds).
- **Prediction time:** `t_pred = t_B1 + 1.0 s`. Every eligibility gate, baseline feature and cue value uses **strictly** clicks and sensor samples at or before `t_pred`. Neither B's nor A's coda end time is used to define eligibility or the cue.
- **Caller and recipient assignment:**
  - Recipient B is the tag wearer (`Focal == 1` in `S19A`).
  - Caller A is a non-wearer voice (`Focal == 0` in `S19A`) recorded on B's own tag in the same `REC`. Arrival times are therefore measured directly on B's tag clock with no acoustic travel-time correction needed.
  - **Cross-tag credit dispute screen:** On dates with multiple simultaneous tags in `S19A`, match codas across tags on the same date (equal `nClicks >= 3`, all gaps `ICI1..ICI_{n-1}` within 2 ms, within ±1.5 s of the pair's modal rounded clock offset when ≥ 5 gap-matched pairs exist at that offset, or matching all gaps within 2 ms when fewer than 5 pairs exist). Exclude any wearer anchor whose coda is also credited as `Focal == 1` on another simultaneous tag on that date.
- **Active-exchange coverage guard (no inferring silence from missing annotations):**
  - Require at least one non-wearer (`Focal == 0`) coda in the same `REC` with start time in `[t_B1 - 15.0 s, t_B1 - 0.010 s]`. This ensures both `cue = 1` and `cue = 0` anchors come from active multi-whale bouts with verified non-wearer annotation coverage.
- **Cue definition (`overlap_entry` in `{0, 1}`):**
  - `overlap_entry = 1` if at least one non-wearer (`Focal == 0`) coda in the same `REC` starts at `t_A1` in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` AND passes the echo/shared-click screen:
    1. Does not share ≥ 2 clicks within 2 ms of B's clicks in `[t_B1, t_pred]`.
    2. If both codas have ≥ 3 clicks in `[t_B1, t_pred]`, does not match all observed inter-click intervals within 2 ms.
  - `overlap_entry = 0` otherwise (no non-wearer coda passing the screen started in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`).
  - If a non-wearer row starts in `(t_B1 - 0.010 s, t_B1 + 0.010 s)` (simultaneous start ambiguity within ±10 ms) or is flagged as a shared-click/echo candidate in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` with no other clean entry, **abstain (exclude the anchor)** so ambiguous rows do not contaminate `cue = 0`.
- **Non-overlapping outcome spacing (causal):**
  - Within each tag, after applying all eligibility and coverage gates above (without inspecting `cue` or outcome), retain anchors greedily earliest-first with `t_B1_next >= t_B1_prev + 5.0 s`, so 5-second outcome windows `[t_pred, t_pred + 5.0 s]` do not overlap. (An unspaced run is reported as sensitivity.)
- **Sensor coverage and tag-release guard:**
  - Apply the W02 tag-release cutoffs with a 30 s safety buffer (`FLAGS[tag] - 30 s` for tags in W02; 30 s before file end for tags without a known release flag).
  - Replace sample 0 of `p` with sample 1 (W02 convention).
  - Require finite `p`, `pitch` and `head` over all samples needed for `[t_B1 - 6.0 s, t_pred + 5.0 s]` (i.e. `[t_B1 - 6.0 s, t_B1 + 6.0 s]`).
  - Verify `pitch` and `head` are in radians (`|pitch| <= pi/2 + 0.1`, `|head| <= pi + 0.1`).

### Outcome and baseline features

- **Forward body-axis vector at sample `k`:**
  `u_k = (cos(pitch_k) * cos(head_k), cos(pitch_k) * sin(head_k), -sin(pitch_k))`.
- **1-second trailing mean axis at time `t`:**
  Let `i = floor(fs * t)` and `N1 = int(fs)` (10 samples at 10 Hz, 12 samples at 12.5 Hz). Average `u_k` over `k in [i - N1 + 1, i]` and normalize to unit length `u_bar(t)` (strictly past-only at `t`). Exclude the anchor if the vector sum norm is `< 1e-6`.
- **Primary target `Y`:**
  `theta_post = degrees(arccos(clip(u_bar(t_pred) · u_bar(t_pred + 5.0), -1, 1)))`
  `Y = ln(1 + theta_post)`.
- **Baseline predictors (10 features, all strictly observable at or before `t_pred`):**
  1. `prior_turn_5s`: `ln(1 + angle(u_bar(t_B1 - 5.0), u_bar(t_B1)))`
  2. `prior_path_5s`: `ln(1 + max_{m=1..10} angle(u_bar(t_B1 - 0.5 * m), u_bar(t_B1)))` (guards against a turn already underway that reverses by `t_B1`)
  3. `during_turn_1s`: `ln(1 + angle(u_bar(t_B1), u_bar(t_pred)))`
  4. `depth`: median `p` over `k in [i_pred - N1 + 1, i_pred]` (m)
  5. `vspeed_5s`: `(depth(t_pred) - depth(t_pred - 5.0)) / 5.0` (m/s, positive = descending)
  6. `abs_pitch`: `abs(mean(pitch_k))` over `k in [i_pred - N1 + 1, i_pred]` (rad)
  7. `b_clicks_1s`: count of B's anchor clicks in `[t_B1, t_pred]`
  8. `other_calls_15s`: count of non-wearer codas in the same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  9. `wearer_calls_15s`: count of wearer codas in the same `REC` starting in `[t_B1 - 15.0, t_B1 - 0.010]`
  10. `prior_a_clicking`: `1.0` if any non-wearer coda started strictly before `t_B1` has a click in `[t_B1, t_pred]`, else `0.0` (separates B entering an ongoing A coda from A entering B's coda).
- **Cue model:** The exact same 10 baseline predictors plus `overlap_entry` (11 predictors).
- **Estimation:** Date-equal-weighted ridge linear regression (each training date given equal total weight, normalized so weights sum to `N_train`), predictors standardized (weighted mean 0, weighted SD 1) on **training dates only**, unpenalized intercept, fixed ridge penalty `lambda = 10.0`.

## Date split and primary tag selection (frozen before reading inputs)

One primary tag per recording date, matching the established repository primary tag lists so no tag is selected from outcomes:

- **Development dates (7 launch dates, leave-one-date-out CV):**
  - `2014-04-16`: `sw106a` (alt: `sw106b`)
  - `2014-04-24`: `sw114b`
  - `2014-04-29`: `sw119a` (alt: `sw119b`)
  - `2015-03-02`: `sw061b`
  - `2015-03-19`: `sw078a` (alt: `sw078c`)
  - `2015-03-26`: `sw085a`
  - `2015-03-31`: `sw090a` (alt: `sw090b`)
- **Held-out later dates (frozen model trained once on all 7 development dates, scored once; already spent for other questions, held out from this rule only):**
  - `2015-04-01`: `sw091b` (alt: `sw091a`)
  - `2015-04-07`: `sw097a`
  - `2015-04-10`: `sw100b` (alt: `sw100a`)
  - `2016-04-12`: `sw103a`
  - `2016-04-24`: `sw115b`
  - `2016-05-12`: `sw133b` (12.5 Hz; alt: `sw133a` 10 Hz)
  - `2016-05-13`: `sw134a` (12.5 Hz)

## Score, decision rules and stopping criteria

- **Primary score:** Equal-date mean MSE gain across eligible development dates in leave-one-date-out CV:
  `gain = mean_d [ MSE_base(d) - MSE_cue(d) ]` (positive = cue improves forecast).
- **Support floor (inconclusive if unmet):** At least **4 development dates** each with `>= 3` `cue = 1` and `>= 3` `cue = 0` retained anchors, and at least **30 total `cue = 1`** and **30 total `cue = 0`** retained development anchors.
- **Pass criteria (ALL must hold for a candidate positive; if the support floor is met and any of Gates 1–4 fails, retire the prediction as failed):**
  1. `gain_dev >= +0.005` AND relative MSE reduction `>= 1.0%`.
  2. Positive fitted cue coefficient `beta_cue > 0` in at least **5 of 7** LODO training folds AND in the full 7-date development fit.
  3. **Delete-one-date robustness:** Dropping each date in turn and refitting leaves `gain > 0` for every omitted date.
  4. **Within-tag cyclic rotation control:** Over 1,000 random non-zero cyclic shifts of the `cue` vector within each development tag (refitting on each shift), observed `gain_dev` exceeds at least 95% of rotations (one-sided `p_rot < 0.05`, computed as `(1 + count(rot >= obs)) / 1001`).
  5. **Pre-cue placebo & transfer guard:**
     - Predicting `prior_turn_5s` from pre-B1 features (`depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) + `cue` must NOT show a larger MSE gain than the primary post-cue gain (otherwise shared state / maneuver already underway is not ruled out).
     - On the held-out later dates (scored once with the frozen 7-date model), `gain_later > 0` when later dates meet a transfer floor (`>= 3` dates with both cue classes and `>= 15` `cue = 1` anchors); otherwise later dates are reported descriptively without upgrading the verdict.

## Planned controls, sensitivities and verification

1. **Synthetic `--selftest`:** Verify zero future sensor leakage, exact unit checks, recovery of a planted `+10°` turn response (`gain > +0.005`, `p_rot < 0.05`), and null behavior on a synthetic shared-state-only series.
2. **Sensitivities (reported beside primary, never used to rescue a failed primary verdict):**
   - Alternate tags on multi-tag dates (`106b`, `119b`, `078c`, `090b`; later `091a`, `100a`, `133a`).
   - Pre-B1-only baseline (dropping `during_turn_1s`, plus direct check of `during_turn_1s` as an immediate-turn target).
   - Settled-wearer subset (`prior_path_5s <= ln(1 + 15.0)`, excluding turns already underway).
   - Strict clean-entry subset (`prior_a_clicking == 0`).
   - IPI-verified distinct-caller subset (`|median_IPI(A) - median_IPI(B)| >= 0.15 ms`, using valid IPI values `< 65535`).
   - Unspaced anchors (all eligible anchors without the 5 s greedy spacing).
   - Ridge regularization grid `lambda in {1.0, 10.0, 50.0}` and raw-degree MAE/RMSE.
   - `S01` vs `S19A` focal-label agreement check on the seven development dates.
3. **Independent second implementation (`experiments/overlap_turn_check.py`):** Written from scratch with independent MAT/CSV parsing, exact `Decimal` timestamps, and independent linear solver, required to match all counts, exclusions, coefficients, scores and counterexamples.
4. **Repeatable command (pure Python 3.11+ standard library, zero third-party packages):**
   ```sh
   python3 -I experiments/overlap_turn.py --selftest
   python3 -I experiments/overlap_turn.py "$D" --details
   python3 -I experiments/overlap_turn_check.py "$D"
   ```
   Expected outputs will include full exclusion tables, per-date counts (`cue=1`/`cue=0`), baseline vs cue MSE, `beta_cue`, jackknife range, rotation `p`, pre-cue placebo, sensitivities, and a table of biggest wins and misses with `S19A` row locators.
