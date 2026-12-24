# Plan: Cross-ocean transfer of intra-train search-click acceleration forecasting feeding buzzes (Norway S299R -> Azores 2017 S744A)

**Status:** Frozen before computing any `ln_accel` or model score on `S744A`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/s744a-search-to-buzz-transfer`
**Parent track:** [T-2472](https://github.com/DenisSergeevitch/whales2human/pull/2472) (`S299R` Norway intra-train search-click acceleration forecasting imminent buzzes)

## Frozen prediction from T-2472

In [T-2472](https://github.com/DenisSergeevitch/whales2human/pull/2472), across 4,791 baseline regular search trains on 15 Norway tags (`S299R`), **intra-train acceleration (`ln_accel = ln(ICI_first) − ln(ICI_med)`, starting slower and speeding up during the train)** improved out-of-day LODO log-loss for predicting `nextLabel == 'BUZZ'` vs `'RC'` by **`+0.01689` nats/train (`p = .0135`, 9/12 day-clusters, `ΔAUROC = +0.0241`, standardized slope `+0.392`)** beyond 3D kinematics, while raw median click pace (`ln ICI_med`) added zero skill (`−0.00030`, `p = .695`).

Here we test whether that exact frozen **intra-train acceleration** signal transfers across oceans to an unseen Azores 2017 deployment (`S744A`, `sw17_196a`, CC0, 27 dives) — **and** whether it persists after controlling for seafloor distance (`bottom_dist`) and prey-echo presence (`echo_per_click`).

## Pinned input and version

File stays outside Git and is SHA-256 verified before scoring:
- **`S744A`** (`sw17_196a_data.mat`, Tønnesen et al. 2020, Zenodo `3981161`, CC0): SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`.

## Eligibility, features, and evaluation

1. For each of the 27 dives in `sw17_196a_data.mat`, read regular search click times `CLreg`, regular click depths `CLreg_depth`, `buzz_start`, and match each `CLreg` click to `CLclean` (exact nearest timestamp within `0.01 s`) to obtain `pitch_per_click`, `bottom_dist`, and `echo_per_click`.
2. Segment `CLreg` into regular search trains: a train ends at click `i` whenever a `buzz_start` falls inside `[CLreg[i], CLreg[i+1]]` (`y = 1`, `RC -> BUZZ`) OR the gap `CLreg[i+1] - CLreg[i] > 2.50 s` (`y = 0`, `RC -> RC` pause). Retain trains with `>= 5` clicks, `0.20 <= ICI_first <= 2.50 s`, `0.20 <= ICI_med <= 2.50 s`, and `duration > 0` (blinded coverage: ~594 trains across 24 dives with both classes).
3. For each train, compute:
   - **Kinematics (`M_kin`):** `depth_last`, `vspeed_mean = (depth_last - depth_first) / duration`, `pitch_mean`, `ln_dur = ln(duration)`.
   - **Frozen acoustic cue (`ln_accel`):** `ln(ICI_first) − ln(ICI_med)` (positive = starts slower, speeds up — exact sign predicted by `T-2472`).
   - **Reference pace (`ln_ici_med`):** `ln(ICI_med)` (predicted near-zero by `T-2472`).
   - **Echo/environment guard (`M_kin_env`):** `M_kin + [bottom_dist_mean, echo_frac]` (where `echo_frac` = fraction of train clicks with finite `echo_per_click > 0`).
4. **Two pre-specified tests (Leave-One-Dive-Out CV across all dives containing `>= 1` `BUZZ` and `>= 1` `RC` train, L2 logistic ridge `lambda = 1.0`, unpenalized intercept, z-scored inside each training fold):**
   - **Primary 1 (LODO log-loss gain `ΔLL`):** `LL(M_kin) − LL(M_kin + ln_accel)` (positive = `ln_accel` improves out-of-dive prediction), requiring positive fitted slope `beta(ln_accel) > 0` matching `T-2472`.
   - **Primary 2 (Prey-echo & seafloor control):** `LL(M_kin_env) − LL(M_kin_env + ln_accel)`.
   - **Secondary (within-dive mean difference `Δ_accel`):** Equal-dive mean of `mean(ln_accel | BUZZ) − mean(ln_accel | RC)` (model-free nonparametric check).

## Uncertainty and frozen verdict criteria

- **Significance & uncertainty:** Two-sided dive sign-flip permutation test (10,000 flips, seed `20261224`) and 10,000-resample dive-cluster bootstrap 95% CI (seed `20261224`). Note: all 24 dives belong to one Azores whale (`sw17_196a`), so dive-level `p` tests within-whale consistency across dives rather than population generalization across whales.
- **Transfer supported (`TRANSFER_SUPPORTED`):** Primary LODO `ΔLL >= +0.005` nats/train with two-sided dive sign-flip `p <= 0.025`, positive slope `beta(ln_accel) > 0` on all folds, AND positive `ΔLL > 0` after controlling for `bottom_dist` and `echo_frac`.
- **Transfer failed (`TRANSFER_FAILED`):** Primary `ΔLL <= 0` or wrong sign (`beta <= 0`) or `p > 0.05`.
- **Inconclusive:** `0 < ΔLL < +0.005` or `0.025 < p <= 0.05` or eliminated by `echo_frac`/`bottom_dist`.

## Verification

Write a primary scorer (`experiments/s744a-search-to-buzz-transfer/score.py`, Newton-Raphson ridge + `--self-test`) and an independent checker (`experiments/s744a-search-to-buzz-transfer/check.py`, zero shared code, `scipy.optimize.minimize` L-BFGS-B) verifying the SHA-256 digest, train/buzz/dive counts, and all LODO `LL` / `ΔLL` and model-free `Δ_accel` values to `< 1e-6`.
