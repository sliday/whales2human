# Frozen Plan · Within-Buzz Biosonar Gain Control vs Pneumatic Depletion & Phase-Switch in Northern Norway Males (`S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-buzz-agc-vs-depletion`
**Stage:** Stage 3 (within-whale biosonar sound-production mechanics; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Status:** Frozen before any outcome scoring.

## Closest prior work, shared encounters, and distinguishing predictions

- **Closest prior work:** [`research/norway-within-buzz-profile`](https://github.com/sliday/whales2human/tree/research/norway-within-buzz-profile) (`d7897500f3`): across `28` Northern Norway male tags (`3,145` buzzes), unclipped `C_table` `ppeak` dropped `−2.8705 dB [−3.6957, −2.1170]` (`26/28` tags negative, `p_tag = 0.0001`) from `ramp_up` to `plateau`, stayed flat entering `terminal` (`+0.3204 dB, p_tag = 0.5865`), and vanished in `mid-active` buzzes (`+0.0106 dB, p_tag = 0.983`).
- **Shared encounters & license boundary:** **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`IsojunnoMiller_2018_btab.csv`), **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`28` `C_table_*.mat` files), and **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)** (`first_son` timestamps only for `G1`, primitive XDR vectors only). No R objects loaded; derived summaries only; zero raw rows redistributed; zero listener claim.
- **Three competing physical mechanisms (`~2.06 M` unclipped buzz clicks):**
  1. **Continuous range-lock AGC (`β_ici > 0`):** `ppeak` tracks `log10(ICI)` continuously inside each buzz (controlling for normalized elapsed time `u` and phase dummies), remains positive strictly inside `plateau`, recovers with lengthening `ICI` in `terminal`, and persists in click-to-click first differences `Δppeak` vs `Δlog10(ICI)`.
  2. **Pneumatic air-depletion / fatigue (`β_time < 0`):** `ppeak` drops progressively with normalized elapsed buzz time `u ∈ [0, 1]` controlling for `log10(ICI)` and phase, keeps decaying inside `plateau`, and fails to recover in `terminal`.
  3. **Discrete dual-power phase switch (`δ_plat_adj < 0`):** the `plateau − ramp_up` drop persists as a discrete step even after controlling for `log10(ICI)` and `u`, with weak or flat within-phase slopes.

## Blinded inventory and SHA-256 checksums (zero outcome correlations seen)

- `Data_Sheet_1.ZIP` (`S101B`): `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`
- `data_sheet_2.zip` (`S243C`, `12` tags): `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476`
- `data_sheet_3.zip` (`S243C`, `16` tags): `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`
- `S2648R` v1 `experiment_clean.RData`: `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`
- **Blinded counts:** `28` tags (`23` dates `tg[:8]`), `3,687` buzzes with `>= 10` valid unclipped clicks (`0 < ICI <= 0.5 s`, `clipped == 0`, finite `ppeak`), **`2,059,116` valid unclipped clicks** (`200` clipped = `0.01%`), `nonpos_ici = 0`, `ppeak ∈ [112.09, 197.86]` dB.

## Whole method (all constants fixed before scoring)

### 1. Buzz bounds & click-rate 3-phase segmentation (`frac = 0.75` primary; `0.65` / `0.85` in `G4`)

Identical to Iterations 46–47: skip `btab.csv` blank `NA` padding rows (`ind == "NA"`), extract finite `sfromtot` clicks inside `[t0, t0 + duration + 0.01]` (`#150` `+0.01 s` end offset), sort stably, keep strictly increasing (`ici > 0`), require `len(ici) >= 5`. Compute vectorized centered `5-ICI` median (`sliding_window_view` interior, exact edge medians for `0, 1, n−2, n−1`), `rate = 1 / med`, `t_mid = 0.5 * (cl[:-1] + cl[1:])`, `thr = frac * percentile(rate, 90)`, `hi = flatnonzero(rate >= thr)`, `ps = t_mid[hi[0]]`, `pe = t_mid[hi[-1]]`.

### 2. Valid click records per buzz

From sorted strictly increasing clicks `cl[0..M−1]` inside `[t0, t1]` (`M >= 6`), associate click `i >= 1` with `ici_i = cl[i] − cl[i−1]`, `log_ici_i = log10(ici_i)`, normalized elapsed buzz time `u_i = (cl[i] − cl[0]) / (cl[−1] − cl[0])`, phase `ramp` (`cl[i] < ps`), `plat` (`ps <= cl[i] <= pe`), `term` (`cl[i] > pe`), and keep `valid = (ici > 0.0) & (ici <= 0.5) & (clipped[1:] == 0) & isfinite(y[1:])` (where `y = ppeak` for primary, `y = sel90` for `G3b`).

### 3. Part 1 · Joint within-buzz decomposition (per-buzz demeaned OLS)

Require `>= 30` valid clicks, `>= 5` in `ramp`, `>= 10` in `plat`, `>= 5` in `term`, `std(log_ici) >= 0.05`, and `cond(Xc.T @ Xc) < 1e8` (demeaned design matrix):
- `M0` (phase-only): `y ~ α_b + δ_plat * I_plat + δ_term * I_term` → record `δ_plat`, `δ_term`, `R2_M0`.
- `M1` (full joint): `y ~ α_b + β_ici * log_ici + β_time * u + δ_plat_adj * I_plat + δ_term_adj * I_term` → record **`β_ici`** (dB/decade), **`β_time`** (dB across buzz), **`δ_plat_adj`**, `δ_term_adj`, `R2_M1`.
- Compute `attenuation_pct = 100 * (1 − mean_tag(δ_plat_adj) / mean_tag(δ_plat))` across qualifying tags (and equal-tag summary of `δ_plat − δ_plat_adj`).

### 4. Part 2 · Pure within-phase slopes (zero phase-boundary confounding)

Inside each phase `ph ∈ {ramp, plat, term}` separately, require `>= 10` valid clicks, `std(log_ici) >= 0.02`, phase time span `> 0`, and `cond(Xc.T @ Xc) < 1e8`. Define within-phase normalized time `u_ph = (t − t_min_ph) / (t_max_ph − t_min_ph)` and fit demeaned OLS `y ~ α + β_ici_ph * log_ici + β_time_ph * u_ph`:
- **Test 2A (`plateau` interior):** `β_ici_plat`, `β_time_plat`.
- **Test 2B (`ramp` vs `terminal` recovery):** `β_ici_ramp`, `β_time_ramp`, `β_ici_term`, `β_time_term`, and paired per-buzz difference `β_ici_term − β_ici_ramp`.

### 5. Part 3 · Click-to-click first differences & lead-lag

On consecutive clicks inside the buzz where both `valid[i−1]` and `valid[i]` hold (indices `1..M−1` of the `i >= 1` array; requiring `>= 20` valid adjacent pairs and `var(ΔL) > 1e−8`), compute `Δp = y_i − y_{i−1}` and `ΔL = log_ici_i − log_ici_{i−1}`:
- **Test 3A:** `β_fd = cov(ΔL, Δp) / var(ΔL)` (dB/decade on adjacent click changes).
- **Test 3B:** Lagged Pearson correlations `r(k) = corr(Δp[t], ΔL[t+k])` for `k ∈ {−2, −1, 0, +1, +2}` over valid consecutive pairs, plus paired asymmetry `r_asym = r(−1) − r(+1)` (`k = −1`: prior `ΔICI` predicts next `Δppeak`; `k = +1`: prior `Δppeak` predicts next `ΔICI`).

### 6. Aggregation, inference & guards

- Average per-buzz estimates within each tag; across qualifying tags compute equal-tag mean (`2,000` tag bootstraps 95% CI, seed `20261226`, `10,000` MC sign flips / exact `2^N` when `N <= 16`) AND date-clustered (`tg[:8]`, `23` dates) equal-date mean, 95% CI, and sign-flip `p_date`.
- **`G1`:** strictly `pre-SON` undisturbed subset (`t1 < first_son` from `S2648R`).
- **`G2`:** `filtBool1 == TRUE` AND breakdown by `buzztype` (`shallow-sparse`, `mid-active`, `deep`, `deep-descent`) for `β_ici`, `β_time`, `δ_plat`, `δ_plat_adj`, `β_ici_plat`, `β_fd`.
- **`G3`:** (a) jump-cleaned `0.005 <= ICI <= 0.15 s` & `|Δlog10(ICI)| <= 0.25` (excludes `2×` missed-click jumps) for Part 1 & Part 3, and (b) `sel90` replacing `ppeak` in Part 1 & Part 3.
- **`G4`:** `0.65` and `0.85` click-rate cutoffs + leave-one-tag-out (LOTO) ranges for `β_ici`, `β_time`, `δ_plat_adj`, `β_ici_plat`, `β_fd`.

## Frozen verdict rules

- **`VERDICT_AGC`:**
  - `CONTINUOUS_AGC_CONFIRMED`: `β_ici > 0`, `β_ici_plat > 0`, AND `β_fd > 0`, each with `p_tag <= 0.01` and `p_date <= 0.05`.
  - `PARTIAL_AGC_ONLY`: at least one (not all three) passes `> 0`, `p_tag <= 0.01`, `p_date <= 0.05`.
  - `NO_CONTINUOUS_AGC`: otherwise.
- **`VERDICT_DEPLETION`:**
  - `PNEUMATIC_DEPLETION_CONFIRMED`: `β_time < 0` AND `β_time_plat < 0`, each with `p_tag <= 0.01` and `p_date <= 0.05`.
  - `PARTIAL_TIME_DRIFT`: `β_time < 0` (`p_tag <= 0.01`, `p_date <= 0.05`) without `β_time_plat` passing.
  - `NO_PNEUMATIC_DEPLETION`: otherwise.
- **`VERDICT_PHASE_STEP`:**
  - `STEP_NOT_NEGATIVE`: raw `δ_plat >= 0` or `δ_plat.p_tag > 0.01`.
  - `EXPLAINED_BY_CONTINUOUS_FACTORS`: raw `δ_plat < 0` (`p_tag <= 0.01`), AND either `attenuation_pct >= 50.0` or `δ_plat_adj.p_tag > 0.01` or `δ_plat_adj.mean >= 0`.
  - `RESIDUAL_DISCRETE_STEP`: raw `δ_plat < 0` (`p_tag <= 0.01`), `δ_plat_adj < 0` (`p_tag <= 0.01`, `p_date <= 0.05`), and `attenuation_pct < 50.0`.

## Verification and limits

- `test_score.py`: 4 synthetic unit tests covering (1) pure AGC recovery, (2) pure pneumatic depletion + discrete step recovery, (3) lead-lag asymmetry recovery, and (4) all 3 frozen verdict families.
- `check.py` (zero imports from `score.py`): independent recomputation of equal-tag means of `β_ici`, `β_time`, `δ_plat`, `δ_plat_adj`, `β_ici_plat`, `β_time_plat`, and `β_fd` using `np.linalg.lstsq`, asserting agreement to `< 1e−9`.
- **Stage 3 limit:** Single-whale biosonar sound production; zero listener claim; derived summaries only; no discovery or progress-bar change.
