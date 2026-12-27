# Frozen Plan · Click-by-Click Pneumatic Recharge vs Detector Time-Walk & Doublet Alternation inside Northern Norway Buzz Plateaus (`S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-plateau-recharge-vs-doublets`
**Stage:** Stage 3 (within-whale biosonar sound-production / detector-timing audit; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Status:** Frozen before any outcome scoring.

## Closest prior work, algebraic invariant, and distinguishing predictions

- **Closest prior work:**
  - [`research/norway-buzz-agc-vs-depletion`](https://github.com/sliday/whales2human/tree/research/norway-buzz-agc-vs-depletion) (`edac0c8a6d`): across `28/28` tags (`2.06 M` unclipped clicks), jump-cleaned buzzes showed a universal click-to-click lag asymmetry: `r(+1) = +0.3663` (`28/28` tags positive, `p_tag = 0.0001`), `r(0) = −0.1708` (`25/28` neg), `r(−1) = +0.0703`, `r_asym = −0.2960` (`0/28` pos).
  - `T-2513` ([`theories/current/buzz-phase-continuity.md`](../../theories/current/buzz-phase-continuity.md)): documented weak short–long parity alternation (`+0.03068`) inside `S243C` buzz interiors.
- **Exact algebraic cancellation invariant:** Suppose detector trigger time-walk (or `p0`–`p1` multi-pulse trigger switching) pulls a louder click earlier: `t_i = t_i^* − α p_i`. Then `ICI_prev = t_i − t_{i−1}` shifts by **`−α p_i`** (`γ_prev < 0`) and `ICI_next = t_{i+1} − t_i` shifts by **`+α p_i`** (`γ_next > 0`), **cancelling identically** in the 2-click span **`span_2 = ICI_prev + ICI_next = t_{i+1} − t_{i−1}`** (`γ_sum = γ_prev + γ_next ≡ 0`). Conversely, genuine forward pneumatic recharge lengthens `ICI_next` without pulling `t_i` earlier (`γ_next > 0`, `γ_prev ≈ 0`, **`γ_sum > 0`**).
- **Shared encounters & license boundary:** **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`IsojunnoMiller_2018_btab.csv`), **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`28` `C_table_*.mat` files), and **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)** (`first_son` primitive XDR timestamps only for `G1`; no R objects loaded). Derived summaries only; zero raw rows redistributed; zero listener claim.

## Blinded inventory and SHA-256 checksums (zero outcome correlations seen)

- `Data_Sheet_1.ZIP` (`S101B`): `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`
- `data_sheet_2.zip` (`S243C`, `12` tags): `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476`
- `data_sheet_3.zip` (`S243C`, `16` tags): `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`
- `S2648R` v1 `experiment_clean.RData`: `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`
- **Blinded counts:** `28/28` tags (`23` dates `tg[:8]`), `3,619` buzzes with `>= 40` valid unclipped `plateau` clicks (`0.005 <= ICI <= 0.15 s`), **`1,666,679` valid `plateau` clicks**.

## Whole method (all constants fixed before scoring)

### 1. Buzz bounds & segmentation (`frac = 0.75` primary; `0.65` / `0.85` in `G4`)

Identical to Iterations 46–49: skip `btab.csv` blank `NA` padding rows (`ind == "NA"`), slice finite `sfromtot` clicks inside `[t0, t0 + duration + 0.01]` (`#150` `+0.01 s` end offset), sort stably, keep strictly increasing (`ici > 0`), vectorized centered `5-ICI` median (`np.sort(sliding_window_view(ici, 5), axis=1)[:, 2]` interior, exact edge medians for `0, 1, n−2, n−1`), `thr = frac * percentile(rate, 90)`, `ps = t_mid[hi[0]]`, `pe = t_mid[hi[-1]]`.

### 2. Qualifying interior `plateau` click quintuples

On strictly increasing clicks `cl[0..M−1]` (`M >= 10`), for each index `i ∈ {2, ..., M−3}`:
- `ici_m2 = cl[i−1] − cl[i−2]` (bracketing prior interval, independent of `t_i`)
- `ici_prev = cl[i] − cl[i−1]` (contains `+t_i`)
- `ici_next = cl[i+1] − cl[i]` (contains `−t_i`)
- `ici_p2 = cl[i+2] − cl[i+1]` (bracketing following interval, independent of `t_i`)
- `span_2 = ici_prev + ici_next = cl[i+1] − cl[i−1]` (strictly independent of `t_i`)
- Primary filter: `ps <= cl[i] <= pe`, all 4 intervals in `[0.005, 0.15] s`, clicks `i−1, i, i+1` unclipped (`clipped == 0`) with finite `ppeak`, AND jump-clean (`|log10(ici_prev/ici_m2)| <= 0.25`, `|log10(ici_next/ici_prev)| <= 0.25`, `|log10(ici_p2/ici_next)| <= 0.25`). Require `>= 30` qualifying quintuples per buzz and `cond(Xc.T @ Xc) < 1e8`.

### 3. Part 1 · Primary 4-way time-walk vs recharge decomposition (`ms / 10 dB`)

Within each qualifying buzz, fit demeaned OLS of `Y = 10000.0 * [ici_prev, ici_next, span_2]` (converting seconds/dB → `ms / 10 dB`) on `X = [p_i, p_{i−1}, p_{i+1}, ici_m2, ici_p2]` (in a single `np.linalg.solve` call):
- Record **`γ_prev`**, **`γ_next`**, **`γ_sum`** (`≡ γ_prev + γ_next` identically), and **`tw_est = 0.5 * (γ_next − γ_prev)`** (implied time-walk shift in `ms / 10 dB`).
- Across qualifying tags compute `frac_real = mean_tag(γ_sum) / mean_tag(γ_next)`.

### 4. Part 2 · Doublet / alternation stratification (`T-2513` rival) & lag-2 test

- Within each qualifying buzz, compute `ici_ac1 = corr(ici_prev, ici_next)` on the qualifying plateau pairs; split into **low-alternation (`ici_ac1 > −0.20`)** vs **high-alternation (`ici_ac1 <= −0.20`)** and summarize `γ_prev`, `γ_next`, `γ_sum` in each stratum.
- Lag-2 test: on quintuples also holding unclipped finite `p_{i+2}` (`>= 30` rows, `cond < 1e8`), regress `10000.0 * ici_p2` on demeaned `[p_i, p_{i−1}, p_{i+1}, p_{i+2}, ici_m2]` → **`γ_lag2`**.

### 5. Part 3 · Joint `ppeak` vs `sel90` energy test

On qualifying quintuples with finite `sel90` on `i−1, i, i+1` (`>= 30` rows, `cond < 1e8`), regress `10000.0 * [ici_prev, ici_next, span_2]` on demeaned `[p_i, s_i, p_{i−1}, s_{i−1}, p_{i+1}, s_{i+1}, ici_m2, ici_p2]` (`s = sel90`), comparing `γ_next_p`, `γ_next_s`, `γ_sum_p`, `γ_sum_s`, and `tw_est_p` vs `tw_est_s`.

### 6. Aggregation, inference & guards

- Within each tag average per-buzz metrics; across qualifying tags take equal-tag mean (`2,000` tag bootstraps 95% CI, seed `20261226`, `10,000` MC sign flips / exact `2^N` if `N <= 16`) AND date-clustered (`tg[:8]`, `23` dates) `date_mean`, 95% CI, `p_date`, plus LOTO ranges.
- **`G1`:** multiplicative `log10(ICI)` version (`10 * ∂log10(ICI)/∂p_i` per `+10 dB`, testing `log10(ici_prev) + log10(ici_next)`) AND strictly `pre-SON` (`S2648R` primitive XDR).
- **`G2`:** `filtBool1 == TRUE` AND breakdown by `buzztype` (`shallow-sparse`, `mid-active`, `deep`, `deep-descent`).
- **`G3`:** (a) nonlinear neighbor-amplitude controls adding centered `(p_{i−1} − mean)^2` and `(p_{i+1} − mean)^2` (`7` predictors) to verify zero second-order time-walk leakage into `γ_sum`, and (b) unfiltered (dropping the `|Δlog10| <= 0.25` jump filter, keeping `0.005 <= ICI <= 0.15 s`).
- **`G4`:** `0.65` and `0.85` click-rate cutoffs + LOTO ranges.

## Frozen verdict rule (`VERDICT_MECHANISM`)

With `sig_pos(d)` = `d.n_tags > 0 and d.mean > 0 and d.p_tag <= 0.01 and d.p_date <= 0.05` and `sig_neg(d)` analogously `< 0`:
- **`PURE_DETECTOR_TIME_WALK`:** `sig_pos(γ_next)` AND `sig_neg(γ_prev)` AND (NOT `sig_pos(γ_sum)` OR `abs(γ_sum.mean / γ_next.mean) < 0.20`).
- **`PURE_PNEUMATIC_RECHARGE`:** `sig_pos(γ_next)` AND `sig_pos(γ_sum)` AND `(γ_sum.mean / γ_next.mean) >= 0.70` AND NOT `sig_neg(γ_prev)`.
- **`HYBRID_TIME_WALK_AND_RECHARGE`:** `sig_pos(γ_next)` AND `sig_neg(γ_prev)` AND `sig_pos(γ_sum)` AND `(γ_sum.mean / γ_next.mean) >= 0.20`.
- **`REVERB_OR_BACKWARD_ONLY`:** `sig_neg(γ_prev)` AND `sig_neg(γ_sum)` AND NOT `sig_pos(γ_next)`.
- **`MIXED_OR_NULL`:** otherwise.

## Verification and limits

- `test_score.py`: 4 synthetic unit tests covering (1) pure detector time-walk cancellation, (2) pure forward pneumatic recharge, (3) hybrid recovery + exact `γ_prev + γ_next == γ_sum` identity, and (4) all 5 verdict branches.
- `check.py` (zero imports from `score.py`): independent recomputation via `np.linalg.lstsq` of `γ_prev`, `γ_next`, `γ_sum`, `tw_est`, low-alt `γ_sum`, `γ_lag2`, and Part 3 `γ_sum_p` / `γ_sum_s`, asserting agreement to `< 1e−9`.
- **Stage 3 limit:** Single-whale biosonar / detector timing audit; zero listener claim; derived summaries only; no discovery or progress-bar change.

### Pre-scoring numerical conditioning note (2026-12-27, before any real outcome scored)

Unit tests revealed that passing `ici_m2` and `ici_p2` in seconds alongside `ppeak` in dB inflates `cond(Xc.T @ Xc)` by `~1e6` purely from units mismatch, spuriously dropping `319/3,595` valid buzzes (blinded check: `3,276` in seconds vs **`3,595/3,595`** in milliseconds). Control columns `ici_m2`, `ici_p2` are therefore passed in **milliseconds** (`1000.0 * ici`) inside `X`, keeping all `ppeak` and `sel90` slopes mathematically identical (`ms / 10 dB`).
