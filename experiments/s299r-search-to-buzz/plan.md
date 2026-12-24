# Plan: Do regular search-train acoustics forecast an imminent feeding buzz beyond 3D body kinematics? (S299R Norway, 15 baseline tags)

**Status:** Frozen before computing any feature-outcome correlation or fitting any model on `S299R`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/s299r-search-to-buzz`
**Related tracks:** [T-1420](../../theories/failed/caller-ascent.md) (regular clicks -> ascent onset, failed), [T-1400](../../theories/current/buzz-tempo-transfer.md) (buzz tempo), [T-1939](https://github.com/DenisSergeevitch/whales2human/pull/1939) (buzz click-rate cue)

## Question and competing explanations

On deep foraging dives, sperm whales alternate between regular search-click trains (`RC`) and terminal prey-capture buzzes (`BUZZ`). Does a search train's own acoustic signature — median click pace (`ln ICI_med`), intra-train acceleration (`ln ICI_first - ln ICI_med`), and click peak level (`zpeak0`) — forecast whether that train ends in an imminent feeding buzz (`nextLabel == 'BUZZ'`) versus another search train (`nextLabel == 'RC'`) **beyond** full concurrent 3D body kinematics (`depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken`, `ln duration`)?

Competing explanations:
1. **Kinematics-sufficient foraging (`ΔLL <= 0`):** Prey-capture readiness is already encoded by depth, vertical speed, pitch, stroking (`fluken`), body acceleration (`odba_rms`), and train duration; adding regular-click acoustics adds no out-of-tag log-loss skill.
2. **Acoustic target-locking / range-gating (`ΔLL > 0`):** As a hunting whale closes on a detected prey target during a regular search train, its sonar pace (`ICI_med`), intra-train speeding (`ICI_first -> ICI_med`), and/or source-level gain control (`zpeak0`) shift systematically ahead of the buzz, improving out-of-tag log-loss beyond kinematics alone.

## Pinned input and version

File stays outside Git and is SHA-256 verified before scoring:
- **`S299R`** (`Supplement_data.csv`, Isojunno et al. 2021): SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`.

## Eligibility, features, and cross-validation

1. Retain only baseline pre-exposure rows (`ExposureType == 'BP'`, strictly excluding all sonar exposures), `label == 'RC'`, and `nextLabel in {'BUZZ', 'RC'}`.
2. Require finite `depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken`, `duration > 0`, `0.20 <= ICI_med <= 2.50 s`, `0.20 <= ICI_first <= 2.50 s`, and finite `zpeak0` (blinded coverage: **4,791 trains across all 15 Norway tags — 13 distinct day-clusters — with 1,330 `BUZZ` and 3,461 `RC`**).
3. Target: `y = 1` if `nextLabel == 'BUZZ'`, `0` if `nextLabel == 'RC'`.
4. **Models (L2-regularized logistic regression, `lambda = 1.0`, unpenalized intercept, features z-scored strictly inside each training fold):**
   - **`M_kin` (baseline):** `[depth_last, vspeed_mean, pitch_mean, odba_rms, fluken, ln(duration)]`.
   - **`M_full` (primary test):** `M_kin + [ln(ICI_med), ln(ICI_first) - ln(ICI_med), zpeak0]`.
   - **Single-channel ablations:** `M_kin + pace`, `M_kin + accel`, `M_kin + level`.
5. **Cross-validation:** Leave-One-Day-Cluster-Out (LODO across 13 distinct day-clusters, keeping paired tags `sw17_182a/b` and `sw17_186a/b` together in the same held-out fold to prevent same-day leakage!).
6. **Primary metric:** Equal-day-cluster mean log-loss reduction `ΔLL = LL(M_kin) − LL(M_full)` (nats/train; positive = acoustics improve out-of-day prediction), plus pooled `ΔLL`, equal-day-cluster `ΔAUROC`, and **per-tag-standardized `zpeak0` guard** (subtracting each tag's own baseline median `zpeak0`? Wait — to stay strictly causal/out-of-tag without peeking at the held-out tag's future, also run a **no-`zpeak0` timing-only guard** `M_kin + [ln(ICI_med), ln(ICI_first) - ln(ICI_med)]` AND a **no-duration guard** dropping `ln(duration)`!).

## Uncertainty and frozen verdict criteria

- **Significance & uncertainty:** Two-sided day-cluster sign-flip permutation test (10,000 flips, seed `20261224`) and 10,000-resample day-cluster bootstrap 95% CI (seed `20261224`).
- **Acoustic forecast skill supported (`SUPPORTED_EXPLORATORY`):** Equal-day-cluster `ΔLL >= +0.010` nats/train with two-sided `p <= 0.01`, positive on at least **10 of 13** day-clusters, AND persists (`ΔLL > 0`) in the **timing-only guard** (without `zpeak0`, ruling out tag-placement gain differences).
- **Null / no acoustic gain (`FAILED_NULL`):** `ΔLL <= 0` or `p > 0.05` or `< 8/13` positive day-clusters.
- **Inconclusive:** `0 < ΔLL < 0.010` or `0.01 < p <= 0.05` or driven solely by `zpeak0` without timing gain.

## Verification

Write a primary scorer (`experiments/s299r-search-to-buzz/score.py`, Newton-Raphson logistic ridge + `--self-test` proving `ΔLL ≈ 0` on noise features and `ΔLL > +0.05` on synthetic acoustic signal) and an independent checker (`experiments/s299r-search-to-buzz/check.py`, zero shared code, pure-Python CSV parser + `scipy.optimize.minimize` L-BFGS-B) verifying the SHA-256 digest, row/buzz counts, and all LODO `LL` / `ΔLL` values to `< 1e-6`.
