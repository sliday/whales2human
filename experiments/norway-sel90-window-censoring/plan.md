# `sel90 − ppeak` Window-Censoring Audit & Amplitude-Controlled Audit of `T-2513` (`S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-sel90-window-censoring`
**Stage:** Stage 3 (within-whale biosonar / detector-timing & integration-window audit; zero listener claim; derived summaries only)
**Parent work:**
- [`research/norway-plateau-recharge-vs-doublets`](https://github.com/sliday/whales2human/tree/research/norway-plateau-recharge-vs-doublets) (`c8f414fc4a`, `HYBRID_TIME_WALK_AND_RECHARGE`: `tw_est = +5.5706 ms/10 dB`, `γ_sum = +3.3634 ms/10 dB`; joint `sel90` dominated `ppeak` with `tw_est_s = +7.901` vs `tw_est_p = +1.438`).
- [`T-2513`](../../theories/current/buzz-phase-continuity.md) ([plan](../buzz-phase-continuity/plan.md), `51,474` windows, `23` days, `primary = +0.03068`, `level = +0.03515`, `UNRESOLVED`).

## Question & Hypotheses

In `research/norway-plateau-recharge-vs-doublets`, integrated energy (`sel90`) dominated peak pressure (`ppeak`) in explaining both detector trigger time-walk (`tw_est_s = +7.901` vs `tw_est_p = +1.438 ms / 10 dB`) and `span_2 = t_{i+1} − t_{i−1}` (`γ_sum_s = +2.215` vs `+0.921`). That raises two sharp questions about `S243C`:

1. **Part 1 — Integration-window censoring vs tail contamination (`dur_proxy = sel90 − ppeak`):** Does a shorter `ICI_next` truncate the `sel90` energy integration window (`α_next = ∂dur_proxy_i / ∂log10(ICI_next) > 0`, `α_asym = α_next − α_prev > 0`), and does this slope **saturate/collapse at long ICIs (`40–250 ms`)** where the next click falls outside the integration window? Or is `dur_proxy` dominated by trailing energy from the *previous* click (`α_prev < 0` or `α_asym < 0`)?
2. **Part 2 — Amplitude/energy-controlled audit of `T-2513`:** Because `S243C` exhibits a `~5.6 ms / 10 dB` trigger time-walk (up to `~7.9 ms / 10 dB` on `sel90`), could `T-2513`'s modest `+0.03068` disjoint-half short–long alternation phase agreement be produced by alternating click amplitudes/energies triggering earlier/later, or does it survive within-half linear residualization against both endpoint `ppeak` and `sel90`?

## Prior Inspection Disclosure

Before freezing this plan:
- **Blinded availability check only (Part 1):** Confirmed `dur_proxy = sel90 − ppeak` exists on `28/28` tags (`2,064,618` unclipped finite clicks); tag-median quantiles `p5 = +3.72 dB`, `p50 = +5.98 dB`, `p95 = +8.94 dB`. Zero `dur_proxy ~ ICI` correlations or regressions were computed.
- **Published baseline read (Part 2):** Read `experiments/buzz-phase-continuity/plan.md`, `score.py`, and `theories/current/buzz-phase-continuity.md` (`51,474` windows, `23` days, `primary = +0.03068`). Zero amplitude-parity or residualized `T-2513` phase scores were computed.
- **Exploration status:** Exploratory reanalysis of previously studied `S101B` / `S243C` recordings (zero new encounters, zero held-out dates, zero listener claim).

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S101B](../../SOURCES.md#s101b-buzz-tables) | `Data_Sheet_1.ZIP` (`IsojunnoMiller_2018_btab.csv`) | `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` | Part 1 buzz boundaries, `filtBool1`, `buzztype` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` (14 `C_table_*.mat`) | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | Click times (`sfromtot`), `ppeak`, `sel90`, `clipped` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` (14 `C_table_*.mat`) | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | Click times (`sfromtot`), `ppeak`, `sel90`, `clipped` |
| [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1 | `experiment_clean.RData` (primitive XDR `first_son` only) | `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9` | `G1` `pre-SON` boundary (no R objects loaded) |

Keep all source datasets outside git; publish derived summaries only; zero row locators printed. `SEED = 20261226`.

## Part 1 — `dur_proxy = sel90 − ppeak` Window Censoring & Tail Contamination

1. **Alignment & click cleanup:** Load `C_table_<tag>.mat` (`sfromtot`, `ppeak`, `sel90`, `clipped`), drop nonfinite `sfromtot`, sort stably by `sfromtot`. For each `btab.csv` row with finite `t0 = sfromtot` and `duration > 0`, slice clicks in `[t0, t0 + duration + 0.01]`, drop non-increasing timestamps (`dt <= 0`), require `>= 10` clicks.
2. **Plateau bounds (`Test 1A`):** Centered 5-ICI rolling median rate (`3` at edges `0, n−1`; `4` at `1, n−2`); `p90_r = percentile(rate, 90)`; plateau spans `[tmid[first], tmid[last]]` where `rate >= 0.75 * p90_r`.
3. **Test 1A (plateau interior quintuples):**
   - Qualifying quintuple `(i−2, i−1, i, i+1, i+2)`: `t_i in [ps, pe]`, all 4 ICIs (`ici_m2`, `ici_prev`, `ici_next`, `ici_p2`) in `[0.005, 0.15] s`, jump-clean (`|Δlog10(ICI)| <= 0.25` for all 3 adjacent ratios), `clipped == 0` and finite `ppeak`, `sel90` on clicks `i−1, i, i+1`. Require `>= 30` rows and `cond(Xc.T @ Xc) < 1e8`.
   - **Model 1A-i (`dur_proxy` regression, dB per decade / dB per dB):** Demeaned OLS of `Y = dur_proxy_i` on `X = [log10(ici_prev), log10(ici_next), p_i, p_{i−1}, p_{i+1}, log10(ici_m2), log10(ici_p2)]`. Report **`α_prev`**, **`α_next`**, **`α_asym = α_next − α_prev`**, **`α_ppeak`**.
   - **Model 1A-ii (orthogonal `ppeak` + `dur_proxy` decomposition, `ms / 10 dB`):** Demeaned OLS of `Y = 10000.0 * [ici_prev, ici_next, ici_prev + ici_next]` on `X = [p_i, dur_i, p_{i−1}, dur_{i−1}, p_{i+1}, dur_{i+1}, 1000.0 * ici_m2, 1000.0 * ici_p2]`. Report `g_prev_p, g_next_p, g_sum_p, tw_est_p` and `g_prev_d, g_next_d, g_sum_d, tw_est_d`. (`ici` controls scaled to `ms` to prevent `~1e6` unit-mismatch conditioning inflation, matching pre-scoring note `4ce27500aa`.)
4. **Test 1B (ICI-band saturation across full buzz `[t0, t0 + duration + 0.01]`):**
   - Same interior quintuple filters without plateau restriction, widening all 4 ICIs to `[0.005, 0.25] s` (still jump-clean `|Δlog10(ICI)| <= 0.25`, unclipped finite `ppeak` and `sel90` on `i−1, i, i+1`).
   - Stratify by `ici_next`: **Short `[0.005, 0.020) s`**, **Medium `[0.020, 0.040) s`**, **Long `[0.040, 0.250] s`**.
   - Per band and buzz, require `>= 15` rows and `cond(Xc.T @ Xc) < 1e8`; fit Model 1A-i demeaned OLS → `α_prev_<band>`, `α_next_<band>`, `α_asym_<band>`, `α_ppeak_<band>`.
   - Paired within-tag band contrasts (tags present in both bands): **`Δα_next_sl = α_next_short − α_next_long`**, `Δα_next_sm = α_next_short − α_next_med`, `Δα_next_ml = α_next_med − α_next_long`.
5. **Part 1 Inference:** Equal-tag mean (mean across buzzes within tag), `2,000` tag bootstraps (`95%` percentile CI), `10,000` two-sided sign flips (`+1` correction; exact enumeration if `n <= 16`), equal-date mean (`date = tag[:8]`, `23` dates) with `2,000` date bootstraps & `p_date`, leave-one-tag-out (`LODO`) range.

## Part 2 — Amplitude/Energy-Controlled Audit of `T-2513`

Exact windowing copied from [experiments/buzz-phase-continuity/plan.md](../buzz-phase-continuity/plan.md):
1. **Tags & runs:** Read `data_sheet_2.zip` and `data_sheet_3.zip` in sorted member order (`C_table_(sw\d{2}_\d{3}[a-z]+)\.mat`), validate equal 1-D arrays, finite `sfromtot`, `clipped in {0, 1}`. Keep **stored row order**. Break runs at gaps outside `(0, 0.200] s`. Require `>= 73` marks spanning `>= 3.0 s`. Trim to `[times[start] + 0.500, times[stop−1] − 0.500)` via `searchsorted`. Tile non-overlapping `34`-mark (`33`-gap) windows from `first` (`range(first, end−33, 34)`). Require all 34 marks `clipped == 0` and finite `ppeak` & `sel90`, and all 33 gaps in `[0.012, 0.100] s`.
2. **Aggregation & tests:** Date = `tag[:8]`. Retain days with `>= 10` runs and `>= 20` windows. Weight windows equally within run, runs within tag, tags within day, days equally. Use `999` independent run-wise sign flips of the second half (or paired window difference for `Δ`), `SEED = 20261226`, `+1` tail correction (report both upper-tail `p_flip_upper` matching `T-2513` and two-sided `p_flip_2s`), `2,000` day bootstraps (`95%` percentile CI), plus `LODO` and `LOYO` ranges.
3. **Half-window phase scores (threshold `±0.005`):**
   - `gaps = log(diff(times))`. Half 1: gaps `0..15` (`k_local = 0..15`). Half 2: **original** gaps `17..32` (`k_local = 0..15`). Separator gap `16` excluded so endpoints `0..16` and `17..33` are strictly disjoint.
   - `diff = mean(even original indices) − mean(odd original indices)`, i.e. `(tile([1, -1], 8) @ resid) / 8 * [1, -1]`. Sign = `0` if `|diff| <= 0.005`, else `±1`. Window score = `sign_h1 * sign_h2`.
   - **`score_raw`:** linear detrend on `[1, k_local]`. Verify reproduction of `T-2513` (`~51,474` windows, `23` days, `~+0.03068`).
   - **`score_resid_ppeak`:** within-half OLS residualization of `log(gap_k)` on `[1, k_local, p_k, p_{k+1}]`.
   - **`score_resid_both`:** within-half OLS residualization of `log(gap_k)` on `[1, k_local, p_k, p_{k+1}, s_k, s_{k+1}]`. (If `cond(XtX) >= 1e10`, use `np.linalg.lstsq` fallback and log the count.)
   - **Paired contrasts:** `Δ_ppeak = score_resid_ppeak − score_raw` and `Δ_both = score_resid_both − score_raw` (window-level paired difference aggregated identically, `999` run-wise sign flips, `2,000` day bootstraps).
4. **Test 2A (disjoint-half amplitude/energy parity, threshold `±0.05 dB`):** Within each 17-mark half (`0..16` and `17..33`), linearly detrend `ppeak` (and `sel90`, `dur_proxy`) on local mark index `0..16`, compute `mean(even) − mean(odd)` using **original mark indices** (`0..16`: 9 even, 8 odd; `17..33`: 8 even, 9 odd), assign sign (`0` if `|d| <= 0.05`), score `sign_h1 * sign_h2`.
5. **Test 2C (within-half gap-vs-amplitude parity correlation):** Using raw detrended `d_gap` and detrended `d_p`, `d_s`, `d_dur` from Test 2A, compute Pearson `r(d_gap, d_p)`, `r(d_gap, d_s)`, `r(d_gap, d_dur)` pooled across halves (and per half), plus tag-level and day-level sign counts.

## Guards `G1`–`G4`

- **`G1`:** `pre-SON` subset (`t1 < first_son` from `S2648R` primitive XDR) for Part 1A (Models 1A-i and 1A-ii).
- **`G2`:** `filtBool1 == TRUE` and `buzztype` breakdown (`shallow-sparse`, `mid-active`, `deep`, `deep-descent`, subsets `>= 20` buzzes) for Part 1A.
- **`G3`:** `T-2513` **omission-clean** (no gap `1.85–2.15×` median of 4 neighbors with `max/min <= 1.20`) and **level-balanced** (median `ppeak >= tag median` of finite unclipped `ppeak`, `|even−odd| <= 1.5 dB` for both `ppeak` and `sel90` over 34 marks) subsets scored with `score_raw`, `score_resid_ppeak`, `score_resid_both`, `Δ_both`.
- **`G4`:** Synthetic `T-2513` calibration (`2,000` sequences, seed `20261226`, `g = 0.040 * exp(0.30*x + 0.15*x^2) * exp(0.12*(-1)**(i+phase))`, `±1 ms` uniform jitter, independent `ppeak ~ N(180, 3^2)`, `sel90 = ppeak + 6 + N(0, 1^2)`): require `score_resid_both >= 0.70` (`>= 1,000` valid windows) to confirm residualization preserves true amplitude-independent alternation. Plus `LODO` and `LOYO` ranges for `score_raw`, `score_resid_ppeak`, `score_resid_both`.

## Frozen Verdicts

- **`VERDICT_CENSORING`:**
  - `WINDOW_CENSORING_CONFIRMED`: `α_next > 0` (`p_tag <= 0.01`, `p_date <= 0.05`) AND `α_asym > 0` (`p_tag <= 0.01`) AND `Δα_next_sl > 0` (`p_tag <= 0.01`, `p_date <= 0.05`) AND `α_next_long < 0.5 * α_next_short`.
  - `SCALE_INVARIANT_DURATION_COUPLING`: `α_next > 0` (`p_tag <= 0.01`, `p_date <= 0.05`) AND `α_asym > 0` (`p_tag <= 0.01`) AND NOT the band-saturation condition above.
  - `TAIL_CONTAMINATION_ONLY`: `α_prev > 0` (`p_tag <= 0.01`, `p_date <= 0.05`) AND `α_asym < 0` (`p_tag <= 0.01`).
  - `NO_DUR_PROXY_COUPLING`: `p_tag > 0.05` for both `α_next` and `α_prev`, OR `|α_next| < 0.2` and `|α_prev| < 0.2`.
  - `MIXED_DURATION_COUPLING`: otherwise.
- **`VERDICT_T2513_AUDIT`:**
  - `T2513_EXPLAINED_BY_AMPLITUDE`: `score_raw > 0` (`p_flip_upper <= 0.05`, `ci95_lo > 0`) AND (`score_resid_both <= 0.010` OR `ci95_lo_resid_both <= 0` OR `p_flip_upper_resid_both > 0.05`) AND `Δ_both < 0` (`p_flip_2s <= 0.05`).
  - `T2513_SURVIVES_AMPLITUDE_CONTROL`: `score_resid_both >= 0.020` AND `ci95_lo_resid_both > 0` AND `p_flip_upper_resid_both <= 0.01` AND `min(LOYO_resid_both) > 0` AND `G4` synthetic `>= 0.70`.
  - `T2513_MIXED_OR_INCONCLUSIVE`: otherwise.

## Verification

1. `test_score.py`: 4 synthetic unit tests (window-censoring recovery vs band saturation, trailing tail contamination, `T-2513` pure alternating-`ppeak` time-walk collapsing under `score_resid_ppeak`, `T-2513` true timing alternation surviving `score_resid_both`).
2. `check.py`: completely independent verifier (zero imports from `score.py`, `np.linalg.lstsq` / scalar formulas) matching `α_prev`, `α_next`, `α_next_short`, `α_next_long`, `n_windows`, `score_raw`, `score_resid_ppeak`, `score_resid_both`, and `r_gap_p` to `< 1e-9`.
