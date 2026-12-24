# Plan (Iteration 10 — `matched-overlap`): Does a rhythm-matched overlapping coda entry predict a different 5-second body turn by the tag wearer?

Frozen before inspecting any overlap rhythm-match counts or body-turn outcomes for this hypothesis.

- **Iteration:** `iter10` (`matched-overlap`) in the `overlap-suite` series.
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S01`, `S06`). Although every definition, feature, threshold, support floor, and pass/fail gate below is frozen before scoring this hypothesis on real data, these recordings have been analyzed in earlier studies and prior iterations of this suite, so a positive result here cannot count as independent biological replication.

## Scientific question and competing explanations

Schulz et al. (2008, `S131S`) proposed that overlapping while **matching** another whale's coda rhythm ("chorusing the same coda type") serves a distinct social-bonding or coordination function compared with unmatched overlaps or alternating exchanges. Here we test whether a **causal rhythm-matched overlapping entry**—judged strictly from clicks observed at or before `t_pred = t_B1 + 1.0 s`—predicts a different 5-second body turn by the tag wearer than an unmatched overlap or non-overlap, **above and beyond** generic overlapping entry (`overlap_entry`) and baseline movement/context predictors.

- **Tested prediction (rhythm-matched chorusing reorientation):** When a non-wearer companion (A) enters during the first second of tag wearer B's coda and matches B's opening relative click rhythm and tempo by `t_pred = t_B1 + 1.0 s`, wearer B reorients its body axis more over the next 5 s (`[t_pred, t_pred + 5.0 s]`) than after an unmatched overlap or non-overlap in the same active exchange. Adding `matched_overlap` to the Iteration 1 baseline **plus** `overlap_entry` reduces held-out LODO prediction MSE on `ln(1 + theta_post)` with a **positive** fitted coefficient `beta_matched > 0`. (If the fitted effect is negative—e.g. calmer/stabilized heading during matched chorusing—it will be reported transparently without retroactively flipping the primary directional gate.)
- **Strongest competing explanation (generic overlap / shared behavioral state):** Any movement difference around overlapping codas reflects shared group maneuvering, social excitement, or generic overlap timing rather than specific opening rhythm matching. Once we control for wearer B's prior 5 s turn, prior 5 s peak path excursion, 1 s turn during `[t_B1, t_pred]`, depth, vertical speed, pitch, B's opening click count, recent calling rates, prior companion clicking, and the generic `overlap_entry` indicator, `matched_overlap` adds no out-of-sample forecast gain—or any apparent gain already appears *before* `t_B1` (pre-cue placebo) or fails within-tag timing rotation.

## Exact definitions (frozen before scoring)

### Sources and checksums (external input directory `$D`)

1. **`S19A`** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `Whale`, and (for a clearly labeled non-causal retrospective sensitivity only) `guy_coda_type`. All click times and inter-click intervals are computed in exact `decimal.Decimal`.
2. **`S06` v2** (`prh10.mat` at 10 Hz and `prh13.mat` at 12.5 Hz under `$D/S06/`): 21 pinned tag sensor files (identical SHA-256 digests and W02 release cutoffs as `experiments/overlap_turn.py`). Every `.mat` file is verified for little-endian MATLAB v5 (`IM`) header, pinned SHA-256, `fs in {10.0, 12.5}`, equal vector lengths `N` for `p`, `pitch`, `roll`, `head`, radian range checks (`|pitch| <= pi/2 + 0.15`, `|roll| <= pi + 0.15`, `|head| <= pi + 0.15`), accelerometer norm check on column-major `N x 3` matrix `A` (`0.85 <= median(||A||) <= 1.15`), and W02 first-sample depth fix `p[0] = p[1]`.

### Anchor eligibility, coverage guards, and spacing (identical to Iteration 1)

- **Anchor:** One tag-wearer coda B (`Focal == 1`, `nClicks >= 3`, finite `TsTo`, all `min(nClicks - 1, 40)` gaps finite and `> 0`, at least 2 gaps) on a primary tag, starting at `t_B1 = TsTo`.
- **Causal prediction time:** `t_pred = t_B1 + 1.0 s`. Every eligibility gate, baseline feature, and cue uses **strictly** clicks and sensor samples at or before `t_pred`.
- **Cross-tag credit dispute screen:** Identical to Iteration 1: exclude any wearer anchor matched across simultaneous same-date tags (`equal nClicks >= 3`, all ICIs within `0.002 s`, within `±1.5 s` of the modal rounded clock offset when `>= 5` matches exist at that offset) where both tags mark `Focal == 1`.
- **Sensor coverage and tag-release guard:** Apply W02 release cutoffs minus `30 s` (`30 s` before file end if not in W02). Require finite `p`, `pitch`, `head` and non-degenerate 1 s trailing mean axes (`norm >= 1e-6`) over all windows needed in `[t_B1 - 6.0 s, t_pred + 5.0 s]`.
- **Active-exchange coverage guard:** Require at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starting in `[t_B1 - 15.0 s, t_B1 - 0.010 s]`.
- **Generic overlap entry (`overlap_entry` in `{0, 1}`):**
  - Scan valid rows `o` in the same `REC` (`o.row_id != B.row_id`) with `dt = o.tsto - t_B1`:
    - If `-0.010 < dt < 0.010` and (`o.focal == 0` or `o.focal is None`): mark `ambiguous = True`.
    - If `0.010 <= dt <= 1.000` and `o.focal is None`: mark `ambiguous = True`.
    - If `0.010 <= dt <= 1.000` and `o.focal == 0`: inspect clicks observed at or before `t_pred` (`a_clicks_obs`, `b_clicks_obs`). Flag as echo/shared-click if `>= 2` clicks of `a_clicks_obs` fall within `0.002 s` of any click in `b_clicks_obs`, OR if `len(a_clicks_obs) >= 3` and `len(a_clicks_obs) == len(b_clicks_obs)` and all observed opening gaps match within `0.002 s`. Otherwise add `o` to `clean_entries`.
  - Exclude (abstain) if `ambiguous` or (`not clean_entries` and `flagged_echo`).
  - `overlap_entry = 1` if `clean_entries` is non-empty, else `0`.
- **Non-overlapping 5 s spacing:** Greedily keep eligible anchors earliest-first within each tag with `t_B1_next >= t_B1_prev + 5.0 s`.

### Causal rhythm-match cue (`matched_overlap` in `{0, 1}`)

Zero clicks strictly after `t_pred = t_B1 + 1.0 s` are used.

- Let `b_clicks_obs = [c for c in B.clicks if c <= t_pred]` and `gaps_B_obs = [b_clicks_obs[k+1] - b_clicks_obs[k]]`.
- For each clean overlapping entry `A` in `clean_entries`:
  - Let `a_clicks_obs = [c for c in A.clicks if c <= t_pred]` and `gaps_A_obs = [a_clicks_obs[k+1] - a_clicks_obs[k]]`.
  - Let `m = min(len(gaps_B_obs), len(gaps_A_obs), 3)`.
  - If `m >= 2` (i.e. both B and A have `>= 3` clicks observed at or before `t_pred`):
    - Let `sum_B = sum(gaps_B_obs[:m])` and `sum_A = sum(gaps_A_obs[:m])`.
    - Relative opening rhythm vectors: `r_B[k] = gaps_B_obs[k] / sum_B`, `r_A[k] = gaps_A_obs[k] / sum_A` for `k = 0..m-1`.
    - `L1_dist = sum(|r_B[k] - r_A[k]| for k in 0..m-1)`.
    - `tempo_rel = |sum_B - sum_A| / sum_B`.
    - Entry `A` is a **causal rhythm match** iff `L1_dist <= 0.15` AND `tempo_rel <= 0.25` (evaluated in exact `Decimal` via cross-multiplication so there is zero division rounding ambiguity).
- Anchor-level categories (mutually exclusive, summing to `N`):
  1. `no_overlap`: `overlap_entry == 0`.
  2. `matched_overlap = 1`: `overlap_entry == 1` and **at least one** clean overlapping entry `A` has `m >= 2` and satisfies `L1_dist <= 0.15` and `tempo_rel <= 0.25`.
  3. `unmatched_overlap_ge2`: `overlap_entry == 1`, `matched_overlap == 0`, and at least one clean overlapping entry `A` has `m >= 2`.
  4. `unmatched_overlap_lt2`: `overlap_entry == 1`, and NO clean overlapping entry `A` has `m >= 2` (tracked explicitly in counts, broken down into B having `< 2` gaps vs A having `< 2` gaps by `t_pred`).
- `unmatched_overlap = 1` iff `overlap_entry == 1` and `matched_overlap == 0` (union of categories 3 and 4).

### Target, models, and estimation

- **Body-axis and target:** Identical to Iteration 1.
  - `u_k = (cos(pitch_k) * cos(head_k), cos(pitch_k) * sin(head_k), -sin(pitch_k))`.
  - 1 s trailing unit mean axis `u_bar(t)` over `k in [floor(fs * t) - N1 + 1, floor(fs * t)]` (`N1 = int(fs)`).
  - `theta_post = degrees(arccos(clip(u_bar(t_pred) · u_bar(t_pred + 5.0), -1, 1)))`.
  - `Y = ln(1 + theta_post)`.
- **Iteration 1 baseline features (`Base10`, 10 predictors):**
  `prior_turn_5s`, `prior_path_5s`, `during_turn_1s`, `depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`.
- **Three planned nested comparisons:**
  1. **Primary test (rhythm-matching beyond generic overlap):**
     - Baseline: `Base10 + overlap_entry` (11 predictors).
     - Cue model: `Base10 + overlap_entry + matched_overlap` (12 predictors).
     - Evaluated on all spaced eligible anchors (`N`).
  2. **Baseline-only comparison:**
     - Baseline: `Base10` (10 predictors).
     - Cue model: `Base10 + matched_overlap` (11 predictors).
     - Evaluated on all spaced eligible anchors (`N`).
  3. **Secondary test (within overlaps with `m >= 2` only):**
     - Sample: strictly `overlap_entry == 1` anchors with `m >= 2` observed gaps on both B and at least one clean overlapping entry A (`matched_overlap == 1` vs `unmatched_overlap_ge2 == 1`, excluding `no_overlap` and `unmatched_overlap_lt2`).
     - Baseline: `Base10` (10 predictors).
     - Cue model: `Base10 + matched_overlap` (11 predictors).
- **Estimation:** Date-equal-weighted standardized ridge regression (`lambda = 10.0`, unpenalized intercept, training-fold weighted mean/SD standardization, training weights normalized to sum to `N_train` with equal total weight per training date).

## Date split (frozen, matching Iteration 1)

- **Development primary (7 dates, LODO CV):** `sw106a` (2014-04-16), `sw114b` (2014-04-24), `sw119a` (2014-04-29), `sw061b` (2015-03-02), `sw078a` (2015-03-19), `sw085a` (2015-03-26), `sw090a` (2015-03-31).
- **Development alternate (4 swapped multi-tag dates):** `sw106b`, `sw114b`, `sw119b`, `sw061b`, `sw078c`, `sw085a`, `sw090b`.
- **Held-out later primary (7 dates, frozen 7-date dev model scored once):** `sw091b` (2015-04-01), `sw097a` (2015-04-07), `sw100b` (2015-04-10), `sw103a` (2016-04-12), `sw115b` (2016-04-24), `sw133b` (2016-05-12), `sw134a` (2016-05-13).
- **Held-out later alternate (3 swapped multi-tag dates):** `sw091a`, `sw097a`, `sw100a`, `sw103a`, `sw115b`, `sw133a`, `sw134a`.

## Score, support floor, and pass/fail gates (Primary test)

- **Primary score:** Equal-date mean MSE gain in 7-date LODO CV: `eq_gain = mean_d [ MSE_base(d) - MSE_cue(d) ]`.
- **Support floor (verdict = `INCONCLUSIVE (underpowered)` if unmet):**
  - At least **4 development dates** each with `>= 3` `matched_overlap = 1` AND `>= 3` `matched_overlap = 0`.
  - At least **25 total `matched_overlap = 1`** (and `>= 25` total `matched_overlap = 0`) on the 7 primary development tags.
- **Pass criteria (ALL must hold for `CANDIDATE POSITIVE`; if support floor is met and any gate fails, verdict = `FAILED (retire prediction)`):**
  1. **Gain:** `eq_gain >= +0.005` AND relative MSE reduction `rel_gain >= +1.0%`.
  2. **Consistent sign (frozen primary direction `beta_matched > 0`):** `beta_matched > 0` in at least **5 of 7** LODO folds AND in the full 7-date development fit.
  3. **Delete-one-date jackknife:** Dropping each development date in turn and refitting leaves `eq_gain > 0` for all 7 omissions (`jk_min > 0`).
  4. **Within-tag cyclic rotation control (1,000 draws):**
     - Primary conditional rotation (preserving `matched_overlap <= overlap_entry` and exact overlap-entry structure): on each draw, within each tag, cyclically shift `matched_overlap` by a random non-zero shift along that tag's time-ordered `overlap_entry == 1` anchors (keeping `matched_overlap = 0` wherever `overlap_entry == 0`), refit all LODO folds, and compute one-sided `p_rot = (1 + count(rot >= obs)) / 1001 < 0.05`.
     - We also report an unconditional all-anchor cyclic rotation of `matched_overlap` as a diagnostic.
  5. **Pre-cue placebo & held-out later-date guard:**
     - **Pre-cue placebo:** Predicting `y_pre = ln(1 + theta_pre)` from `[depth, vspeed_5s, abs_pitch, b_clicks_1s, other_calls_15s, wearer_calls_15s, prior_a_clicking, overlap_entry]` + `matched_overlap` must satisfy `placebo_gain < primary_gain`.
     - **Held-out later-date transfer:** When the 7 later primary tags meet the transfer floor (`>= 3` later dates with both `matched_overlap = 1` and `0`, and `>= 15` total `matched_overlap = 1`), `later_gain > 0` is required; otherwise later-date scores are reported descriptively without upgrading or failing the verdict.

## Planned sensitivities and verification

1. **Synthetic `--selftest` (run before real data):**
   - Linear solver accuracy (`< 1e-12`) and exact parity between fast precomputed rotation solver and full `lodo_score` (`< 1e-12`).
   - Bit-for-bit zero future sensor leakage AND zero future click leakage (perturbing sensor samples strictly after `t_pred` and perturbing/adding coda clicks strictly after `t_pred` leaves all baseline features, `overlap_entry`, and `matched_overlap` bit-for-bit identical).
   - Planted positive recovery: synthetic 7-date dataset where `matched_overlap` adds `+10°` beyond an `overlap_entry` effect and shared state -> `gain > 0.005`, `7/7` positive folds, `p_rot < 0.05`.
   - Shared-state + generic-overlap null: synthetic 7-date dataset where shared state and `overlap_entry` drive turning, but `matched_overlap` has zero true effect beyond `overlap_entry` -> does not falsely trigger `gain >= 0.005` with `p_rot < 0.05`.
2. **Sensitivities (reported alongside primary, never used to rescue a failed verdict):**
   - Alternate dev tags (`DEV_ALT`) and alternate later tags (`LATER_ALT`).
   - Looser rhythm-match threshold `L1_dist <= 0.25` (with `m >= 2`, `tempo_rel <= 0.25`).
   - **Non-causal retrospective diagnostic:** `S19A` `guy_coda_type` exact match (`overlap_entry == 1` and clean entry shares non-empty `guy_coda_type` with B; explicitly non-causal because full coda type uses clicks after `t_pred`).
   - Unspaced dev anchors (without 5.0 s greedy spacing).
   - Ridge regularization grid `lambda in {1.0, 10.0, 50.0}`.
   - Raw-degree MAE and raw turn summaries across `matched_overlap`, `unmatched_overlap_ge2`, `unmatched_overlap_lt2`, and `no_overlap`.
3. **Independent second implementation (`check.py`):** Zero imports from `score.py` or `overlap_turn.py`; independent MATLAB v5 parser (including `A` norm check), exact `Decimal` timestamps and exact cross-multiplied `Decimal` rhythm-match checks, and Cholesky ridge solver (`L L^T x = b`); must match `score.py` on all counts and scores within `< 1e-6`.
4. **Reproducible commands (pure Python 3.12 standard library):**
   ```sh
   python3 -I experiments/overlap-suite/iter10/score.py --selftest
   python3 -I experiments/overlap-suite/iter10/score.py "$D" --details
   python3 -I experiments/overlap-suite/iter10/check.py "$D"
   ```
