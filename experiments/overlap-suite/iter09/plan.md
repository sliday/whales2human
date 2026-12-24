# Plan: Iteration 09 (`overlap-timing-dose`) — Do Tight Overlapping Entries or Higher Overlap Click Dose Predict a Larger 5 s Body Turn?

Frozen before running any code on real input data or inspecting timing-split/dose outcomes.

- **Iteration:** `overlap-suite/iter09` (`overlap-timing-dose`)
- **Reference baseline:** Iteration 1 (`experiments/overlap_turn.py`, `experiments/overlap-turn-plan.md`), which tested a coarse binary indicator (`overlap_entry = 1` iff any clean non-wearer coda started anywhere in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`).
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S06`, plus `S01` reference). Even if a prespecified cue passes all gates below, it can be upgraded at most to `CANDIDATE POSITIVE (exploratory on reused dates)`, not independent biological replication.

## Scientific Hypothesis & Competing Explanation

### Hypothesis (Timing Specificity & Overlap Intensity / Dose)
Iteration 1's coarse binary indicator pooled rapid, interrupting overlaps (where a companion jumps in within `0.010–0.350 s` of wearer B's opening click `t_B1`, typically before B's second or third click) together with late trailing overlaps (`0.350–1.000 s`), and treated a single faint trailing click identically to a dense burst of overlapping clicks arriving before `t_pred`. If sperm whales physically reorient specifically to **tight, rapid overlapping entries** or proportionally to **overlap click intensity (dose)** within the first second, Iteration 1's binary indicator could have diluted a real movement response.

We prespecify **two cues**, each tested cleanly against the exact Iteration 1 10-feature baseline for `Y = ln(1 + theta_post_5s)`:
1. **Primary cue (`tight_entry` in `{0, 1}`):** Binary `1` iff at least one clean non-wearer (`Focal == 0`) coda in the same `REC` starts in **`[t_B1 + 0.010 s, t_B1 + 0.350 s]`**, else `0`.
   - Compares rapid/interrupting overlapping entries against non-overlapping and late-overlapping anchors.
   - Complemented by a prespecified within-overlap sensitivity (`overlap_entry == 1` only) directly comparing tight (`[0.010, 0.350] s`) vs late (`(0.350, 1.000] s`) entries.
2. **Secondary cue (`overlap_click_dose` >= 0):** `ln(1 + n_other_clicks_1s)`, where `n_other_clicks_1s` is the total number of clicks arriving strictly at or before `t_pred = t_B1 + 1.000 s` across all clean overlapping non-wearer codas that started in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`.
   - Captures cumulative acoustic overlap intensity arriving during the 1 s observation window (`0.0` when no clean overlap entry occurs; strictly increasing with earlier entry and denser/multi-coda overlap clicks).

### Strongest Competing Explanation (Shared Behavioral State / True Null)
Tight overlaps and high overlap click counts occur during dense, close-range social chorusing when whales are already actively maneuvering together—or overlapping companion entries do not reliably trigger a stereotyped 5 s body turn at any latency or click dose. Once we control for B's prior 5 s turn, prior 5 s peak internal turn excursion, 1 s turn during `[t_B1, t_pred]`, depth, vertical speed, pitch, B's opening click count, and recent bout calling rates, neither `tight_entry` nor `overlap_click_dose` reduces out-of-date forecast MSE—or any apparent gain already appears in the pre-cue placebo (`prior_turn_5s`) or under within-tag cyclic rotations.

## Exact Definitions (Frozen Before Scoring)

### Data Sources & Integrity
All inputs live outside the repository under `$D` and are SHA-256 verified before reading:
- **S19A** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): provides `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1..ICI40`, `IPI1..IPI40`, `Focal`, `Whale`. All `TsTo`, `ICI`, and window boundary comparisons use exact `decimal.Decimal`.
- **S06** (`prh10.mat` at 10 Hz / `prh13.mat` at 12.5 Hz for all 21 primary and alternate tags, SHA-256 verified against the pinned digests from `experiments/overlap_turn.py`): provides `fs`, `p`, `pitch`, `head`, and `A` (`N x 3` column-major acceleration matrix in g for the ODBA sensitivity). Verify `pitch`/`head` in radians (`|pitch| <= pi/2 + 0.15`, `|head| <= pi + 0.15`), verify `0.85 <= median(||A||) <= 1.15`, replace `p[0] = p[1]`, and apply W02 release cutoffs minus 30 s (or file end minus 30 s when unlisted).

### Causal Anchor Eligibility, Coverage & Spacing (Identical to Iteration 1)
- **Anchor:** One wearer B coda (`Focal == 1`, `nClicks >= 3`, finite `TsTo`, valid positive `ICI`s) starting at `t_B1 = TsTo`.
- **Prediction time:** `t_pred = t_B1 + Decimal("1")`. Every eligibility check, baseline feature, and cue uses **strictly** clicks and sensor samples at or before `t_pred`.
- **Cross-tag credit dispute screen:** Identical to Iteration 1 (exclude any wearer anchor matched across simultaneous same-date tags with equal `nClicks >= 3`, all ICIs within `0.002 s`, within `±1.5 s` of modal rounded offset when `>= 5` matches exist, where both tags mark `Focal == 1`).
- **Sensor coverage guard:** Finite `p`, `pitch`, `head`, and non-degenerate 1 s trailing body-axis norms (`>= 1e-6`) over all samples required for `[t_B1 - 6.0 s, t_pred + 5.0 s]`. (Primary anchor eligibility does not alter Iteration 1's 427 dev / 93 later anchors; `A` finiteness is checked additionally inside the ODBA sensitivity.)
- **Active-exchange coverage guard:** At least one valid non-wearer (`Focal == 0`) coda in the same `REC` starting in `[t_B1 - 15.0 s, t_B1 - 0.010 s]`.
- **Echo/shared-click & ambiguity screen:**
  - Exclude (`excl_ambiguous_entry`) if any valid non-wearer or blank-focal coda starts in `(t_B1 - 0.010 s, t_B1 + 0.010 s)`, or any valid blank-focal coda starts in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`.
  - For each valid non-wearer (`Focal == 0`) coda `o` starting in `[t_B1 + 0.010 s, t_B1 + 1.000 s]`, compare its observed clicks `<= t_pred` against B's observed clicks `<= t_pred`. Flag `o` as echo/shared-click if it shares `>= 2` clicks within `0.002 s` of B's clicks OR (when both have `>= 3` observed clicks and equal counts) all observed ICIs match within `0.002 s`. Otherwise add `o` to `clean_entries`.
  - Exclude (`excl_ambiguous_entry`) if `clean_entries` is empty and at least one candidate was flagged as an echo/shared-click.
- **5.0 s greedy spacing:** Within each tag, sort eligible anchors by `(t_B1, row_id)` and retain greedily with `t_B1_next >= t_B1_prev + Decimal("5")`, strictly without inspecting cues or outcomes.

### Exact Cue Formulas (Strictly Causal `<= t_pred`)
Using `clean_entries` (already sorted by `(tsto, row_id)`):
- `overlap_entry = 1 if clean_entries else 0` (Iteration 1 reference indicator).
- **Primary cue (`tight_entry`):**
  `tight_entry = 1` iff `any(Decimal("0.010") <= (o.tsto - t_B1) <= Decimal("0.350") for o in clean_entries)` else `0`.
- **Secondary cue (`overlap_click_dose`):**
  `n_other_clicks_1s = sum(sum(1 for c in o.clicks if c <= t_pred) for o in clean_entries)`
  `overlap_click_dose = math.log1p(n_other_clicks_1s)`.

### Baseline Features (Exact Iteration 1 10-Feature Set) & Primary Target
- **1-s trailing unit body axis** `u_bar(t)`: average `u_k = (cos(pitch_k) cos(head_k), cos(pitch_k) sin(head_k), -sin(pitch_k))` over `k in [floor(fs*t) - int(fs) + 1, floor(fs*t)]`, normalized to unit length.
- **Primary target:** `theta_post = angle_deg(u_bar(t_pred), u_bar(t_pred + 5.0))`, `Y = ln(1 + theta_post)`.
- **10 baseline features:** `prior_turn_5s`, `prior_path_5s`, `during_turn_1s`, `depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`.
- **Pre-cue placebo:** Predict `Y_pre = ln(1 + theta_pre)` from the 7 pre-B1/context features (`depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) + cue.

### Date Split & Tag Lists (Identical to Iteration 1)
- **Development primary (7 dates, LODO CV):** `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`.
- **Development alternate:** `sw106b`, `sw114b`, `sw119b`, `sw061b`, `sw078c`, `sw085a`, `sw090b`.
- **Held-out later primary (7 dates, frozen dev model scored once):** `sw091b`, `sw097a`, `sw100b`, `sw103a`, `sw115b`, `sw133b`, `sw134a`.
- **Held-out later alternate:** `sw091a`, `sw097a`, `sw100a`, `sw103a`, `sw115b`, `sw133a`, `sw134a`.

## Model, Score, Support Floor & Pass/Fail/Inconclusive Gates

- **Model:** Date-equal-weighted standardized ridge regression (`lambda = 10.0`, unpenalized intercept). Within each training set, every training date gets equal total weight summing to `N_train`; predictors are standardized using training weighted mean and weighted SD only.
- **Score:** Equal-date mean MSE gain across LODO development folds:
  `eq_gain = mean_d [ MSE_base(d) - MSE_cue(d) ]`, `rel_gain = eq_gain / eq_base`.
- **Support floor (INCONCLUSIVE if unmet):**
  - Primary cue (`tight_entry`): `>= 4` mixed development dates (each with `>= 3` `tight_entry=1` and `>= 3` `tight_entry=0`), `>= 25` total dev `tight_entry=1`, and `>= 30` total dev `tight_entry=0`.
  - Secondary cue (`overlap_click_dose`): `>= 4` mixed development dates (each with `>= 3` `dose > 0` and `>= 3` `dose == 0`), `>= 25` total dev `dose > 0`, and `>= 30` total dev `dose == 0`.
  - Later-date transfer floor (for Gate 5b): `>= 3` later dates with both positive (`tight_entry=1` or `dose>0`) and zero (`0`) anchors, and `>= 15` total positive later anchors.
- **Pass gates (ALL must hold for `CANDIDATE POSITIVE (exploratory on reused dates)`; if support floor is met and any gate fails, `FAILED (retire prediction)`):**
  1. `eq_gain >= +0.005` AND `rel_gain >= +1.0%`.
  2. Positive unstandardized `beta_cue > 0` in `>= 5/7` LODO folds AND in the full 7-date development fit.
  3. **Delete-one-date jackknife:** Refitting LODO on each 6-date subset (omitting each dev date in turn) yields `min(jk_gain) > 0.0`.
  4. **Within-tag cyclic rotation control:** Over 1,000 random non-zero cyclic shifts of the cue vector within each development tag, one-sided `p_rot = (1 + count(rot >= obs - 1e-15)) / 1001 < 0.05`.
  5. **Placebo & held-out transfer guards:**
     - `placebo_gain < eq_gain`.
     - If later-date transfer floor is met, `later_gain > 0.0` (else reported descriptively without upgrading the verdict).

## Planned Sensitivities (Reported Beside Primary, Never Used to Rescue a Failed Verdict)
1. **Within `overlap_entry == 1` only:** Restrict to overlapping anchors (`len(clean_entries) >= 1`) and test `tight_entry` (`<= 0.350 s` vs `(0.350, 1.000] s`) and `overlap_click_dose` directly among overlapping entries.
2. **Alternate tags:** `DEV_ALT` LODO CV and frozen primary-dev transfer on `LATER_ALT` for both cues.
3. **Secondary movement target `ODBA_post_5s`:**
   - Using S06 `A` (`N x 3` g), compute window-local dynamic acceleration with a clamped `±N1` (`±1 s`) running mean strictly inside each window (zero cross-boundary leakage across `t_pred`):
     - `prior_odba_5s` over `[floor(fs*(t_B1 - 5)) + 1, floor(fs*t_B1)]`
     - `during_odba_1s` over `[floor(fs*t_B1) + 1, floor(fs*t_pred)]`
     - `post_odba_5s` over `[floor(fs*t_pred) + 1, floor(fs*(t_pred + 5))]`
   - Target `Y_odba = ln(1e-3 + post_odba_5s)`, tested with both (a) 12-feature baseline (Iteration 1 10 features + `ln(1e-3 + prior_odba_5s)` + `ln(1e-3 + during_odba_1s)`) and (b) exact 10-feature baseline.
4. **Unspaced anchors (`apply_spacing=False`):** All eligible dev anchors without 5.0 s spacing.
5. **Ridge penalty grid:** `lambda in {1.0, 10.0, 50.0}`.
6. **Immediate-turn / pre-B1 baseline check:** Drop `during_turn_1s` from baseline (9 features) for `Y_post`, and also score `Y_during = ln(1 + theta_during)` directly from the 9 pre-B1 features to check whether a tight entry triggers turning during `[t_B1, t_pred]`.

## Verification & Repeatable Commands
- Pure Python 3.12 standard library only (zero third-party packages).
- `score.py --selftest`: verifies linear solver accuracy, bit-for-bit zero future leakage on `p/pitch/head/A` and future clicks `> t_pred`, exact equivalence of fast precomputed cyclic-rotation engine vs full LODO solver (`< 1e-12`), recovery of planted responses for BOTH `tight_entry` and `overlap_click_dose`, and null behavior under a shared-state confound.
- `check.py`: completely independent second implementation (zero shared imports, independent MAT v5 parser, exact `Decimal` timestamps, Cholesky linear solver) asserting exact parity (`< 1e-6`) on all counts, cue distributions, baseline/cue MSEs, gains, coefficients, jackknife ranges, placebo, later-date transfer, and sensitivities.

```sh
python3 -I experiments/overlap-suite/iter09/score.py --selftest
python3 -I experiments/overlap-suite/iter09/score.py "$D" --details
python3 -I experiments/overlap-suite/iter09/check.py "$D"
```
