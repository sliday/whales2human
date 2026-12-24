# Plan: Iteration 11 (`paired-tag-sync`) — Does an overlapping coda predict two-whale 3D body-axis alignment or vertical convergence?

Frozen before inspecting any real input data rows, pair counts, or outcomes for this question.

- **Iteration:** `experiments/overlap-suite/iter11/` (`paired-tag-sync`)
- **Status of recordings:** Exploratory on reused Dominica DTAG recordings (`S19A` + `S06`). Although this plan and scoring code are frozen before running on real data for this paired-whale hypothesis, all five synchronized dates have been examined in earlier repository studies for other questions; in particular, `2015-04-01` and `2016-05-12` are previously spent later-split dates. Results therefore cannot count as independent biological replication.

## Scientific question and competing explanations

Single-tag tests (Iterations 1–10) observe only one whale's body motion and cannot tell whether two simultaneously vocalizing whales align their 3D body axes or draw level in depth after an overlapping coda entry. Five Dominica deployment dates carry simultaneous, cross-tag clock-synchronizable DTAG pairs in `S19A` + `S06` (`2014-04-29: sw119a/b`, `2015-03-19: sw078a/c`, `2015-03-31: sw090a/b`, `2015-04-01: sw091a/b`, `2016-05-12: sw133a/b`), allowing direct simultaneous measurement of both whales' 3D forward body axes (`u_A(t), u_B(t)`) and depths (`depth_A(t), depth_B(t)`).

- **Tested prediction (two-whale behavioral synchronization / convergence):** During an active multi-whale vocal exchange recorded on a synchronized tag pair, an **overlapping coda entry** (`cue = 1`: a clean non-wearer coda starts in `[t_X1 + 0.010 s, t_X1 + 1.000 s]` after Tag X wearer's coda onset `t_X1`) predicts that over the post-cue window starting at `t_pred = t_X1 + 1.000 s`:
  1. **Primary (`Y_align`):** The inter-whale 3D body-axis angle shrinks over the next 5 s (`align(t_pred + 5.0) - align(t_pred) < 0` in degrees), so adding `cue` reduces held-out MSE with a **negative** fitted coefficient `beta_cue < 0`.
  2. **Secondary (`Y_vsep`):** The two whales' vertical separation shrinks over the next 10 s (`|d_A(t_pred + 10.0) - d_B(t_pred + 10.0)| - |d_A(t_pred) - d_B(t_pred)| < 0` in meters), with **`beta_cue < 0`**.
- **Strongest competing explanation (shared state / ongoing group convergence):** Overlapping codas cluster during close-range social bouts when paired whales are already turning together, converging, or leveling off in depth. Once we control for the pair's current inter-whale angle, prior 5 s convergence trend, 1 s during-coda alignment change, current vertical separation, prior 5 s vertical-separation trend, mean depth, mean vertical speed, and recent calling activity (all strictly `<= t_pred`), an overlapping entry adds no out-of-sample forecast gain—or any apparent gain already appears *before* `t_X1` (pre-cue placebo) or under within-tag cyclic cue rotations.

## Exact definitions (frozen before scoring)

### Sources and SHA-256 verification (external directory `$D`)

1. **`S19A`** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `Focal`, `Whale`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`. Click times are reconstructed in exact `decimal.Decimal` from `TsTo` and cumulative `ICI`s. A coda row is valid iff `TsTo` is finite, `nClicks >= 3`, and all `min(nClicks - 1, 40)` gaps `ICI1..ICI_{m}` are finite and strictly positive (`> 0`).
2. **`S06`** (Mendeley Data v2 `prh10.mat` at 10.0 Hz and `prh13.mat` at 12.5 Hz): verified against pinned SHA-256 digests before parsing. We check little-endian MATLAB v5 header (`IM`), `fs in {10.0, 12.5}`, equal vector lengths for `p`, `pitch`, `head`, radians bounds (`|pitch| <= pi/2 + 0.15`, `|head| <= pi + 0.15`), column-major `N x 3` accelerometer `A` (`0.85 <= median(||A||) <= 1.15`), and apply W02 conventions (`p[0] = p[1]`; cutoff at `W02_RELEASE[tag] - 30 s` for tags in `W02_RELEASE`, else 30 s before file end).

### Candidate same-date pairs and cross-tag clock alignment

We inspect all seven same-date multi-tag pairs in the Dominica 2014–2016 dataset:

- **Development dates:** `2014-04-16: (sw106a, sw106b)` (expected `< 5` matches, logged explicitly), `2014-04-29: (sw119a, sw119b)`, `2015-03-19: (sw078a, sw078c)`, `2015-03-31: (sw090a, sw090b)`.
- **Later (spent) dates:** `2015-04-01: (sw091a, sw091b)`, `2015-04-10: (sw100a, sw100b)` (expected `< 5` matches, logged explicitly), `2016-05-12: (sw133a, sw133b)` (`sw133a` at 10 Hz supplies `Focal == 1` anchors; `sw133b` at 12.5 Hz has blank `Focal` and supplies simultaneous `p`, `pitch`, `head`).

**Clock alignment rule (exact `Decimal`, matching `T-244` / `T-297`):**
1. For a canonical pair `(A, B)`, find all valid coda pairs `(r_A, r_B)` with `r_A.nclicks == r_B.nclicks >= 3`, equal gap counts, and `all(|g_A - g_B| <= Decimal("0.002"))`.
2. Let `d = r_B.tsto - r_A.tsto` for each candidate match. Sort `d` ascending and find the densest closed 3-second window `[d_i, d_i + Decimal("3")]` (tie-breaking by smallest span `d_j - d_i`, then earliest `d_i`).
3. Require `>= 5` matches in the densest 3-second window; otherwise mark the pair unsynchronized and exclude it from paired-sync scoring.
4. Set `offset_AB = median(d)` (exact `Decimal`) over all matches inside that densest 3-second window, so `t_B ≈ t_A + offset_AB` and `t_A ≈ t_B - offset_AB`.
5. **Cross-tag credit dispute screen:** Across every same-date pair `(A, B)`, take all gap-matched coda pairs within `|d - offset_AB| <= Decimal("1.5")` (or all gap-matched pairs if unsynchronized). Exclude both `r_A.row_id` and `r_B.row_id` as anchors whenever `r_A.focal == 1` and `r_B.focal == 1`.

### Anchors, causal prediction time, eligibility, and cue

- **Directed anchors pooled on pair clock:** For each synchronized pair `(A, B)`, consider every valid, non-disputed `Focal == 1` coda on tag `X in {A, B}` with partner tag `Y` (the other tag in the pair). Let `t_X1 = r.tsto`, `t_pred_X = t_X1 + Decimal("1")`, and map to partner clock via `t_Y1 = t_X1 + signed_offset` (`+offset_AB` if `X == A`, `-offset_AB` if `X == B`), `t_pred_Y = t_Y1 + Decimal("1")`. Map to the canonical pair clock (Tag A's clock): `t_pair = t_X1` if `X == A` else `t_X1 - offset_AB`.
- **Causal prediction time:** `t_pred = t_X1 + 1.000 s` (and mapped `t_pred_Y = t_Y1 + 1.000 s`). Every eligibility gate, cue value, and baseline feature uses **strictly** clicks and sensor samples at or before `t_pred`.
- **Two-tag simultaneous sensor coverage guard:** Require `t_X1 - 6.0 >= 0`, `t_Y1 - 6.0 >= 0`, and valid finite `p`, `pitch`, `head` (within `[0, end_idx)` and with 1-second trailing body-axis vector norm `>= 1e-6`) on BOTH Tag X and Tag Y over all trailing 1-second windows at `t - 5.0`, `t - 4.0`, `t`, `t + 1.0`, `t + 6.0`, and `t + 11.0` (covering `[t - 6.0, t + 11.0]` on both tags so both primary 5 s and secondary 10 s targets share an identical eligible cohort).
- **Active-exchange coverage guard:** Require at least one valid non-wearer (`Focal == 0`) coda on Tag X in the same `REC` starting in `[t_X1 - 15.0, t_X1 - 0.010]`.
- **Cue (`overlap_entry` in `{0, 1}`):**
  - On Tag X in the same `REC`, inspect all valid codas `o` (`o.row_id != r.row_id`):
    - If `o` starts in `(t_X1 - 0.010, t_X1 + 0.010)` with `o.focal == 0` or `o.focal is None`: abstain (exclude anchor).
    - If `o` starts in `[t_X1 + 0.010, t_X1 + 1.000]`:
      - If `o.focal is None`: abstain (exclude anchor).
      - If `o.focal == 0`: screen for echo/shared clicks using strictly clicks `<= t_pred_X` (`>= 2` clicks within `2 ms` of `r`'s clicks in `[t_X1, t_pred_X]`, OR equal click count `>= 3` in `[t_X1, t_pred_X]` with all gaps within `2 ms`). If flagged and no other clean entry exists, abstain (exclude anchor).
  - `cue = 1` if at least one clean `Focal == 0` entry starts in `[t_X1 + 0.010, t_X1 + 1.000]`; `cue = 0` otherwise.
  - **Partner-wearer confirmation tag (for sensitivity):** Mark a `cue = 1` anchor `confirmed_partner_wearer = 1` if at least one clean overlapping entry `o` on Tag X gap-matches a valid, non-disputed `Focal == 1` coda `r_Y` on Tag Y (equal `nClicks >= 3`, all gaps `<= 2 ms`, and `|(r_Y.tsto - o.tsto) - signed_offset| <= Decimal("1.5")`).
- **Pair-clock causal spacing:** Within each synchronized pair `(A, B)`, sort all eligible directed anchors chronologically by `(t_pair, tag, row_id)` (without inspecting `cue` or outcome) and retain greedily earliest-first with `t_pair_next >= t_pair_prev + Decimal("5")`. Any simultaneous overlap between wearers A and B is therefore anchored once by the earlier wearer, and no two primary 5 s outcome windows overlap.

### Two-whale geometry, targets, and 10 baseline features

- **1-second trailing mean body-axis vector `u_bar(t)`:** For sample index `i = floor(fs * t)` and `N1 = int(fs)` (`10` at 10 Hz, `12` at 12.5 Hz), average `u_k = (cos(pitch_k) cos(head_k), cos(pitch_k) sin(head_k), -sin(pitch_k))` over `k in [i - N1 + 1, i]` and normalize to unit length.
- **1-second trailing depth `depth(t)`:** Median of `p[k]` over `k in [i - N1 + 1, i]` (meters).
- **Inter-whale 3D body-axis angle:** `align(t) = degrees(arccos(clip(u_X(t_X) · u_Y(t_Y), -1, 1)))` in `[0, 180]` deg.
- **Vertical separation:** `vsep(t) = |depth_X(t_X) - depth_Y(t_Y)|` (meters).
- **Primary target (`Y_align`):** `align(t_pred + 5.0) - align(t_pred)` (deg; negative = body axes converge/align more closely).
- **Secondary target (`Y_vsep`):** `vsep(t_pred + 10.0) - vsep(t_pred)` (m; negative = vertical separation shrinks).
- **Pre-cue placebo targets:** `Y_align_pre = align(t_B1) - align(t_B1 - 5.0)` (deg) and `Y_vsep_pre = vsep(t_B1) - vsep(t_B1 - 5.0)` (m).
- **10 Baseline predictors (strictly `<= t_pred`):**
  1. `align_pred`: `align(t_pred)` (deg)
  2. `prior_align_change_5s`: `align(t_B1) - align(t_B1 - 5.0)` (deg)
  3. `during_align_change_1s`: `align(t_pred) - align(t_B1)` (deg)
  4. `vsep_pred`: `vsep(t_pred)` (m)
  5. `prior_vsep_change_5s`: `vsep(t_B1) - vsep(t_B1 - 5.0)` (m)
  6. `mean_depth_pred`: `0.5 * (depth_X(t_pred) + depth_Y(t_pred))` (m)
  7. `mean_vspeed_5s`: `0.5 * ((depth_X(t_pred) - depth_X(t_pred - 5.0)) / 5.0 + (depth_Y(t_pred) - depth_Y(t_pred - 5.0)) / 5.0)` (m/s)
  8. `other_calls_15s`: count of valid `Focal == 0` codas on Tag X in `[t_X1 - 15.0, t_X1 - 0.010]`
  9. `wearer_calls_15s`: count of valid `Focal == 1` codas on Tag X in `[t_X1 - 15.0, t_X1 - 0.010]`
  10. `prior_a_clicking`: `1.0` if any valid `Focal == 0` coda on Tag X starting `< t_X1` has a click in `[t_X1, t_pred_X]`, else `0.0`.
- **Cue model:** The 10 baseline predictors plus `cue` (11 predictors).
- **Estimator:** Date-equal-weighted standardized ridge linear regression (unpenalized intercept, training-only standardization, fixed `lambda = 10.0`).

## Evaluation protocol, support floor, and pass/fail/inconclusive gates

- **Reported splits (all reported explicitly):**
  1. **All-5-date LODO (primary paired-sync LODO):** Leave-one-date-out CV across all scorable synchronized pair dates (up to 5 dates: 3 dev + 2 spent later dates).
  2. **3-dev-date LODO:** Leave-one-date-out CV restricted strictly to the 3 development synchronized dates (`2014-04-29`, `2015-03-19`, `2015-03-31`).
  3. **Held-out later-date transfer (2 spent dates):** Frozen model fit once on the 3 dev synchronized dates and evaluated once on `2015-04-01` and `2016-05-12`.
- **Primary score:** Equal-date mean MSE gain `gain = mean_d [ MSE_base(d) - MSE_cue(d) ]` and relative MSE gain `rel_gain = gain / mean_d [ MSE_base(d) ]` on `Y_align`.
- **Support floor (verdict = `INCONCLUSIVE` if unmet):** At least **3 mixed dates** (each with `>= 3` `cue = 1` and `>= 3` `cue = 0` retained anchors) AND at least **25 total `cue = 1`** and **25 total `cue = 0`** retained anchors.
- **Pass gates (if support floor is met, ALL 5 must hold for `CANDIDATE POSITIVE`; otherwise `FAILED`):**
  1. **Relative MSE gain:** `rel_gain >= +1.0%` (`rel_gain >= 0.01` and `gain > 0`).
  2. **Direction consistency:** Negative fitted `beta_cue < 0` in at least a strict majority of LODO folds (`>= (K // 2) + 1` of `K` dates) AND in the full fit.
  3. **Delete-one-date jackknife:** Dropping each date in turn and refitting leaves `gain > 0` for every omitted date (`jk_min > 0`).
  4. **Within-tag cyclic rotation control:** Over 1,000 random non-zero cyclic shifts of `cue` within each tag (chronologically ordered), one-sided `p_rot = (1 + count(rot_gain >= obs_gain)) / 1001 < 0.05`.
  5. **Pre-cue convergence placebo:** Predicting `Y_align_pre = align(t_B1) - align(t_B1 - 5.0)` from `[align(t_B1 - 5.0), vsep_pred, prior_vsep_change_5s, mean_depth_pred, mean_vspeed_5s, other_calls_15s, wearer_calls_15s, prior_a_clicking]` + `cue` must yield strictly smaller MSE gain than the post-cue gain (`placebo_gain < post_gain`).

## Planned sensitivities and independent verification

1. **Synthetic `--selftest` (run before real data):** Linear solver exactness, bit-for-bit zero future sensor leakage (perturbing both tags strictly after `t_pred`), fast-rotation solver exactness vs full LODO, planted `-12 deg` convergence response recovery (`rel_gain >= 1%`, all folds `< 0`, `p_rot < 0.05`), and shared-state-only null check.
2. **Planned sensitivities (never used to rescue a failed primary verdict):**
   - Secondary target `Y_vsep` (10 s vertical separation change, full LODO + jackknife + 1,000-draw rotation + pre-cue placebo + 3-dev/2-later split).
   - Confirmed Tag Y wearer overlap subset (`cue = 1` restricted to cross-tag `Focal == 1` confirmed entries; and recoded binary `confirmed_partner_wearer` cue).
   - `10.0 s` causal pair-clock spacing and unspaced anchors.
   - Single-direction views (Tag A anchors only vs Tag B anchors only).
   - Immediate 1 s alignment change target `align(t_pred) - align(t_B1)` using pre-`t_B1` baseline.
   - Strict clean entry (`prior_a_clicking == 0`) and initially misaligned subset (`align(t_pred) >= 30 deg`).
   - Clock-offset jitter sensitivity (`offset ± 0.10 s`).
   - Ridge grid `lambda in {1.0, 10.0, 50.0}`, raw-degree MAE, and cosine-alignment target `cos(align(t_pred+5)) - cos(align(t_pred))`.
3. **Independent verification (`check.py`):** Zero shared imports with `score.py` or `overlap_turn.py`, independent MATLAB v5 parser, exact `Decimal` clock alignment and windowing, and independent **Cholesky** ridge solver, asserting `< 1e-6` parity on all counts, offsets, betas, and scores.
4. **Commands (pure Python 3.12 standard library):**
   ```sh
   python3 -I experiments/overlap-suite/iter11/score.py --selftest
   python3 -I experiments/overlap-suite/iter11/score.py "$D" --details
   python3 -I experiments/overlap-suite/iter11/check.py "$D"
   ```
