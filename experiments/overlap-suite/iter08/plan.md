# Plan (Iteration 08 — `reverse-causality`): Does pre-call kinematic steadiness prospectively predict companion overlap entry?

Frozen before running any analysis script on the input data or inspecting reverse-causality outcomes.

- **Iteration:** `overlap-suite/iter08` (`reverse-causality`).
- **Motivation:** Iteration 1 (`overlap_turn.py`) tested whether a companion's overlapping coda entry predicts a larger 5 s post-call turn by the tag wearer. Its pre-cue placebo check unexpectedly found that wearers whose codas were subsequently overlapped were *already turning less* in the 5 s **before** starting their own coda (`6.89°` vs `9.34°`, placebo MSE gain `+0.0112`, `beta = -0.218`). Iteration 08 directly and prospectively tests that reverse-causality hypothesis.
- **Status of recordings:** Exploratory on reused Dominica recordings (`S19A`, `S06`, plus `S01` role-check reference). Although this plan and scoring code are frozen before computing reverse-causality scores, the recordings have been examined in prior studies and in Iteration 1, so even a passing result cannot count as independent biological replication.

## Scientific question and competing explanations

When a tag-wearing sperm whale (B) starts a coda at `t_B1` during an active vocal exchange, a companion whale (A) sometimes initiates an overlapping coda in `[t_B1 + 0.010 s, t_B1 + 1.000 s]` (`overlap_entry = 1`) rather than abstaining in that window (`overlap_entry = 0`).

- **Tested prediction (prospective kinematic steadiness predicts overlap entry):** The tag wearer's own pre-call kinematic steadiness—measured strictly at or before `t_B1`—prospectively predicts whether a companion whale will overlap B's upcoming coda, beyond bout calling rate, depth, vertical speed, and pitch. Specifically, adding `prior_turn_5s` (primary single-feature model) or the 3-feature steadiness block (`prior_turn_5s`, `prior_path_5s`, `prior_odba_5s`; secondary model) to a strictly pre-`t_B1` bout-and-posture baseline improves held-out probabilistic forecast accuracy (Brier score, log-loss, AUC) for `P(overlap_entry = 1)`, with a **negative** fitted coefficient on `prior_turn_5s` (steadier wearer -> higher overlap probability).
- **Strongest competing explanations:**
  1. **Bout-context confounding:** Apparent steadiness differences are explained by depth, vertical movement, pitch posture, or local vocal exchange density (`other_calls_15s`, `wearer_calls_15s`). Controlling for those five pre-call covariates eliminates the predictive gain of pre-call turning and dynamic acceleration.
  2. **Symmetric steady bout state (rather than a specific pre-call trigger):** Even if pre-call steadiness genuinely forecasts overlap entry beyond bout rate and posture, the association may reflect a slow behavioral regime (e.g., calm, steady socializing/milling stretches spanning tens of seconds) rather than a specific pre-call kinematic cue that invites overlap. Under this rival account, **post-call** turning steadiness (`post_turn_5s` over `[t_B1 + 1.0 s, t_B1 + 6.0 s]`, strictly after the overlap window) predicts `overlap_entry` just as well as (or better than) `prior_turn_5s`, and conditioning on `post_turn_5s` removes or severely attenuates `prior_turn_5s`.

## Exact definitions (frozen before scoring)

### Verified external inputs (stored outside checkout in `$D`)

Every script verifies pinned SHA-256 checksums before parsing any file:
1. **`S19A`** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): click onset times reconstructed with exact `decimal.Decimal` arithmetic from `TsTo` and cumulative `ICI1..ICI40`.
2. **`S06` v2** (21 tag `.mat` files in `$D/S06/`, little-endian MATLAB v5 `IM` header, exact SHA-256 digests matching Iteration 1): `fs` (`10.0` or `12.5` Hz), `p`, `pitch`, `head` (vectors of length `N`; `pitch` and `head` verified in radians), and `A` (`N x 3` double matrix in MATLAB column-major order: column 0 = `vals[0:N]`, column 1 = `vals[N:2*N]`, column 2 = `vals[2*N:3*N]`, verified `0.85 <= median(||A||) <= 1.15`). Replace `p[0] = p[1]` (W02 convention).

### Anchor eligibility, prediction time, and causal guards

- **Exact anchor set parity with Iteration 1:** Every anchor eligibility rule, cross-tag double-credit screen, active-exchange guard, echo/simultaneous-start abstention rule, W02 release cutoff (with 30 s safety margin), sensor coverage window `[t_B1 - 6.0 s, t_B1 + 6.0 s]`, and causal 5.0 s greedy spacing (`t_B1_next >= t_B1_prev + 5.0 s`) matches Iteration 1 (`experiments/overlap_turn.py`), plus verifying finite `A` samples over the pre-call 5 s window `[i_b1 - N5 + 1, i_b1]` (and over `[i_pred + 1, i_pred + N5]` for post-call diagnostic only). Expected exact anchor counts: **427 development primary anchors (`121` overlap / `306` non-overlap)** across 7 dates and **93 held-out later primary anchors (`28` overlap / `65` non-overlap)** across 6 active later dates (7 tags loaded).
- **Causal prediction time:** **`t_pred_rev = t_B1`** (the exact instant wearer B emits click 1 of its anchor coda).
  - **Zero future leakage invariant:** ZERO sensor samples with timestamp `> t_B1` (index `> floor(fs * t_B1)`) and ZERO coda clicks with timestamp `>= t_B1` (other than knowing the anchor begins at `t_B1`) enter any baseline or steadiness predictor.
- **Binary outcome (`Y = overlap_entry` in `{0, 1}`):**
  - `Y = 1` if at least one valid non-wearer (`Focal == 0`) coda in the same `REC` starts at `t_A1 in [t_B1 + 0.010 s, t_B1 + 1.000 s]` and passes the shared-click/echo screen (fewer than 2 clicks within `2 ms` of B's clicks in `[t_B1, t_B1 + 1.000 s]`, and not matching all observed inter-click intervals within `2 ms` when both have `>= 3` clicks in `[t_B1, t_B1 + 1.000 s]`).
  - `Y = 0` if no non-wearer coda starts in `(t_B1 - 0.010 s, t_B1 + 1.000 s]` (and no blank-`Focal` row starts in that window, and no echo-flagged row occurs without a clean entry). Ambiguous rows are excluded identically to Iteration 1.

### Predictor definitions (strictly `<= t_B1`)

Let `fs` be the exact `Decimal` sampling rate (`10` or `12.5`), `N1 = int(fs)` (`10` at 10 Hz, `12` at 12.5 Hz), `N5 = int(fs * Decimal("5"))` (`50` at 10 Hz, `62` at 12.5 Hz), and `i(t) = floor(fs * t)`.
- Forward body-axis unit vector at sample `k`: `u_k = (cos(pitch_k) cos(head_k), cos(pitch_k) sin(head_k), -sin(pitch_k))`.
- 1 s trailing mean unit axis at time `t`: `u_bar(t) = normalize(sum_{k=i(t)-N1+1}^{i(t)} u_k)`.
- 1 s trailing depth and pitch at time `t`: `depth(t) = median(p[i(t)-N1+1 : i(t)+1])`, `abs_pitch(t) = abs(mean(pitch[i(t)-N1+1 : i(t)+1]))`.

**Baseline model (5 features, strictly `<= t_B1`):**
1. `depth_b1`: `depth(t_B1)` (m).
2. `vspeed_pre_5s`: `(depth(t_B1) - depth(t_B1 - 5.0)) / 5.0` (m/s, positive = descending).
3. `abs_pitch_b1`: `abs_pitch(t_B1)` (rad).
4. `other_calls_15s`: count of valid non-wearer (`Focal == 0`) codas in the same `REC` with `TsTo in [t_B1 - 15.0 s, t_B1 - 0.010 s]`.
5. `wearer_calls_15s`: count of valid wearer (`Focal == 1`) codas in the same `REC` with `TsTo in [t_B1 - 15.0 s, t_B1 - 0.010 s]`.

**Pre-call kinematic steadiness features (3 features, strictly `<= t_B1`):**
6. `prior_turn_5s`: `ln(1 + angle_deg(u_bar(t_B1 - 5.0), u_bar(t_B1)))`.
7. `prior_path_5s`: `ln(1 + max_{m=1..10} angle_deg(u_bar(t_B1 - 0.5 * m), u_bar(t_B1)))`.
8. `prior_odba_5s`: `ln(0.01 + odba_pre_5s)`, where `odba_pre_5s` is the causal 5 s mean L1 dynamic acceleration over `k in [i(t_B1) - N5 + 1, i(t_B1)]`: subtracting the window mean `mean_c = (1/N5) sum_k A_c[k]` on each axis `c in {0, 1, 2}` and averaging `|A_0[k] - mean_0| + |A_1[k] - mean_1| + |A_2[k] - mean_2|`.

**Model variants evaluated:**
- **Baseline:** Features `1..5` (5 features).
- **Primary steadiness model (`+ prior_turn_5s`):** Features `1..5` + `prior_turn_5s` (6 features).
- **Secondary steadiness model (`+ steadiness_3feat`):** Features `1..5` + `prior_turn_5s`, `prior_path_5s`, `prior_odba_5s` (8 features).

### Estimator and scoring metrics

- **Model:** Date-equal-weighted L2-regularized logistic regression predicting `P(overlap_entry = 1)`.
  - Training weights: `w_i = (N_train / D_train) / n_{d(i)}`, summing to `N_train` with equal total weight per training date.
  - Predictors standardized (weighted mean `0`, weighted SD `1`) on **training dates only**; intercept unpenalized.
  - Penalized negative log-likelihood with fixed `lambda = 10.0`:
    `L(theta) = sum_i w_i [ log(1 + exp(eta_i)) - y_i eta_i ] + (lambda / 2) sum_{j=1}^p beta_j^2`.
  - Solved via damped Newton-Raphson / IRLS with Armijo backtracking line search until `||grad||_2 < 1e-10`.
- **Cross-validation & transfer:**
  - Development primary: 7-date leave-one-date-out (LODO) CV on `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`.
  - Held-out later primary: frozen full 7-date development model scored once on `sw091b`, `sw097a`, `sw100b`, `sw103a`, `sw115b`, `sw133b`, `sw134a`.
- **Scores (all equal-date weighted across test dates):**
  - **Primary score:** Equal-date Brier score gain `gain_Brier = mean_d [ Brier_base(d) - Brier_model(d) ]` (positive = better) and relative Brier gain `gain_Brier / Brier_base`.
  - **Secondary scores:** Equal-date log-loss gain in bits `mean_d [ LL_base(d) - LL_model(d) ]` (positive = better), equal-date ROC AUC (mean over dates with both classes), and pooled out-of-fold ROC AUC.

## Support floor and decision gates (frozen)

- **Support floor (verdict = `INCONCLUSIVE` if unmet):** At least 4 development dates each with `>= 3` `Y = 1` and `>= 3` `Y = 0` anchors, and total `>= 30` `Y = 1` and `>= 30` `Y = 0` anchors (exact parity with Iteration 1's 427 dev / 93 later anchors checked).
- **Pass gates (evaluated on the Primary single-feature model `+ prior_turn_5s`; Secondary 3-feature model `+ steadiness_3feat` also reported against all gates):**
  1. **Support floor met.**
  2. **Brier gain:** Equal-date LODO Brier gain `>= +0.002` AND relative Brier gain `>= 1.0%`.
  3. **Direction consistency:** Negative `beta_prior_turn < 0` (steadier wearer -> higher overlap probability) in `>= 5/7` LODO folds AND in the full 7-date development fit.
  4. **Delete-one-date jackknife:** Dropping each development date in turn and refitting yields equal-date LODO Brier gain `> 0` for EVERY omitted date (`min_jk_gain > 0`).
  5. **Within-tag cyclic rotation control:** Over 1,000 random non-zero cyclic shifts of the steadiness feature(s) within each development tag (preserving within-tag autocorrelation while keeping baseline features and `Y` fixed, refitting on every draw), one-sided `p_rot = (1 + count(rot >= obs)) / 1001 < 0.05`.
  6. **Held-out later-date transfer:** Frozen 7-date development model achieves equal-date Brier gain `> 0` on the held-out later dates (subject to transfer floor `>= 3` mixed dates and `>= 15` `Y = 1` anchors).
- **Verdict rule:**
  - If support floor fails -> `INCONCLUSIVE`.
  - If all 6 gates pass on the primary `+ prior_turn_5s` model -> `CANDIDATE POSITIVE (prospective on reused dates)` (with mechanism qualified by the post-call rival diagnostic below).
  - If primary fails but secondary 3-feature passes all 6 gates -> report primary `FAILED`, secondary `PASS` transparently without rescuing primary.
  - Otherwise -> `FAILED (retire prediction)`.

## Crucial rival diagnostic & planned sensitivities

1. **Future-placebo / steady-bout-state diagnostic (`post_turn_5s`):**
   - Replace `prior_turn_5s` with `post_turn_5s = ln(1 + angle_deg(u_bar(t_B1 + 1.0), u_bar(t_B1 + 6.0)))` (strictly after the overlap window) and evaluate identical LODO CV, 1,000-draw cyclic rotation, and held-out later-date transfer.
   - Also evaluate the 3-feature future placebo (`post_turn_5s`, `post_path_5s`, `post_odba_5s` over `[t_B1 + 1.0, t_B1 + 6.0]`) and the **joint model** (`Baseline + prior_turn_5s + post_turn_5s`) to test whether pre-call steadiness adds incremental signal over post-call steadiness or whether both tap a shared slow steady-bout regime.
2. **Planned sensitivities (never used to rescue a failed primary verdict):**
   - Alternate tags (`DEV_ALT` in LODO CV; `LATER_ALT` under frozen primary dev model).
   - Depth stratification: shallow vs deep split at development median depth and at `20.0 m`.
   - Unspaced anchors (removing the 5.0 s greedy spacing).
   - Regularization grid: `lambda in {1.0, 10.0, 50.0}`.
   - Single-feature ablation: `+ prior_turn_5s`, `+ prior_path_5s`, `+ prior_odba_5s` separately.
   - Clean-entry subset (`prior_a_clicking == 0`) and IPI-verified distinct-caller subset (`|dIPI| >= 0.15 ms` for `Y = 1`).
3. **Self-tests (`score.py --selftest`) and independent verification (`check.py`):**
   - `--selftest`: verifies IRLS/Newton convergence (`||grad|| < 1e-10`) against analytical/finite-difference optimality, bit-for-bit zero future sensor & click leakage after `t_B1`, planted prospective steadiness recovery (`beta < 0`, `gain > +0.002`, `p_rot < 0.05`), and shared-confounder null rejection.
   - `check.py`: zero imports from `score.py` or `overlap_turn.py`; independent MATLAB v5 parser (including `A` column-major extraction), exact `Decimal` timestamps, and independent Cholesky-Newton / BFGS solver, asserting `< 1e-6` parity on all anchor counts, coefficients, Brier/log-loss/AUC scores, jackknife range, future placebo, and later-date transfer.

## Repeatable commands

```sh
python3 -I experiments/overlap-suite/iter08/score.py --selftest
python3 -I experiments/overlap-suite/iter08/score.py "$D" --details
python3 -I experiments/overlap-suite/iter08/check.py "$D"
```
