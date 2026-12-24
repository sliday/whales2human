# Frozen Plan · Post-Buzz Recovery in Regular Search-Click Pace (`S299R` Norway Pre-Exposure Baseline)

- **Branch:** `research/s299r-post-buzz-recovery`
- **Stage:** Stage 3 (within-whale acoustic state dynamics across consecutive foraging events; zero listener claim)
- **Source:** [S299R](../../SOURCES.md) (`s299r_supplement.csv` / `Supplement_data.csv`, Isojunno et al. 2021), SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d` (kept outside Git, verified at runtime).
- **Related tracks:** [T-2472](../../theories/current/s299r-search-to-buzz.md) tested the *forward* direction (whether a regular search train's acoustics forecast an imminent buzz `nextLabel == 'BUZZ'`). Here we test the complementary *post-buzz recovery* direction: does completing a feeding buzz (`prevLabel == 'BUZZ'` vs `prevLabel == 'RC'`) systematically reset the **next** regular search train's initial click pace (`ln ICI_first`), median pace (`ln ICI_med`), or intra-train acceleration (`ln ICI_first - ln ICI_med`) beyond concurrent 3D body kinematics and pause duration?

## 1. Eligibility, Grouping, and Feature Specification (Frozen)

1. Retain strictly pre-exposure baseline rows (`ExposureType == 'BP'`), sorted within each tag (`ind`) by ascending `sfromtot`.
2. For each row `i` with `label == 'RC'` that has an immediately preceding baseline row `i-1` in the same tag (`ind`) with `prevLabel in {'BUZZ', 'RC'}`:
   - Define `prev_gap = sfromtot[i] - (sfromtot[i-1] + duration[i-1])` (in seconds).
   - Require `0.0 <= prev_gap <= 300.0` (excludes negative overlaps and inter-dive surface breaks `> 5 min`), finite `depth_first`, `pitch_first`, `vspeed_mean`, `odba_rms`, `fluken`, `duration > 0`, `0.20 <= ICI_first <= 2.50 s`, and `0.20 <= ICI_med <= 2.50 s`.
3. **Day-clusters:** Group tags sharing the 8-character deployment-date prefix `ind[:8]` (keeping same-day pairs such as `sw17_182a/b` and `sw17_186a/b` in the same held-out fold). Require `>= 10` eligible trains per day-cluster.
4. **Cue:** `is_post_buzz = 1.0` if `prevLabel == 'BUZZ'`, `0.0` if `prevLabel == 'RC'`.
5. **Models (L2-regularized linear ridge regression, `lambda = 1.0`, unpenalized intercept, features z-scored strictly inside each training fold using training-fold mean and sample SD `ddof = 1`):**
   - **`M0` (kinematics + pause baseline):** `[depth_first, pitch_first, vspeed_mean, odba_rms, fluken, ln(duration), ln(prev_gap + 1.0)]`.
   - **`M1` (primary post-buzz model):** `M0 + [is_post_buzz]`.
6. **Targets:**
   - **Primary (`P1`):** `Y1 = ln(ICI_first)` (initial search-click range gate upon resuming regular clicking).
   - **Secondary (`S1`, `S2`):** `Y2 = ln(ICI_med)` and `Y3 = ln(ICI_first) - ln(ICI_med)` (`ln_accel`).

## 2. Evaluation, Nulls, and Guards (Frozen)

1. **Cross-validation:** Leave-One-Day-Cluster-Out (LODCO). Compute held-out `MSE(M0)` and `MSE(M1)` per day-cluster, `dMSE_c = MSE_c(M0) - MSE_c(M1)`, and relative MSE gain `rel_gain_c = 100 * dMSE_c / MSE_c(M0)`.
2. **Primary statistic:** Equal-day-cluster mean `rel_gain` (`%`), plus pooled `rel_gain`, equal-day-cluster mean `beta_post_buzz` (in log-ICI units per 1 SD of cue, and raw `ln ICI` shift), and fraction of day-clusters with `dMSE_c > 0`.
3. **Inference:**
   - **Exact day-cluster sign-flip `p_cluster`** (`2^C` exact for `C <= 16`, else `10,000` flips, two-sided) on `dMSE_c`.
   - **95% day-cluster bootstrap CI** (`2,000` resamples, linear quantiles, seed `20261224`).
   - **500-shift circular-shift null (`p_shift`, seed `20261224`):** Circularly shift `is_post_buzz` by a random non-zero offset within each tag (preserving tag-level buzz rate and bout autocorrelation), refit LODCO ridge, and compute `p_shift = (1 + count(rel_gain_shift >= rel_gain_obs)) / 501`.
4. **Placebo & Guards:**
   - **Strictly-future placebo (`nextLabel == 'BUZZ'`):** Fit `M0 + [is_pre_buzz]` on `Y1 = ln(ICI_first)` (restricted to rows where `nextLabel in {'BUZZ', 'RC'}`) to test whether `ln(ICI_first)` is driven by general foraging-patch state rather than post-buzz recovery.
   - **Short-gap guard:** `prev_gap <= 60.0 s`.
   - **Deep foraging guard:** `depth_first >= 200.0 m`.
5. **Verification:** `--self-test` (noise cue gives `rel_gain <= 0`, planted post-buzz shift gives `rel_gain > +5%` and `p_shift < 0.01`) plus independent pure-Python stdlib `check.py` (exact Gaussian elimination, zero `numpy`/`scipy`) verifying counts and all LODCO MSEs to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1: ln(ICI_first)`)

- **`SUPPORTED_POST_BUZZ`:** Equal-day-cluster `rel_gain >= +1.0%`, `p_cluster <= 0.01`, `p_shift <= 0.01`, positive on `>= 75%` of day-clusters, AND persists (`rel_gain > 0`) in BOTH the `prev_gap <= 60 s` and `depth_first >= 200 m` guards.
- **`NOT_SUPPORTED`:** `rel_gain <= 0%` OR `p_cluster > 0.05` OR `p_shift > 0.05`.
- **`INCONCLUSIVE`:** `0% < rel_gain < +1.0%` OR `0.01 < max(p_cluster, p_shift) <= 0.05` OR fails a guard.
