# Pre-registered Plan — Norway `S243C` Click-by-Click ICI Sub-Phase Re-Segmentation (`H_BIOLOGY` vs `H_BIN_ARTIFACT`)

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/norway-s243c-click-subphases` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct follow-up resolving the mirror-image cross-ocean split between [`research/norway-s101b-ltab-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s101b-ltab-subphases) (`0.5 s` binned `ltab.csv`: `term → next_ibi = -0.9624`, `ramp → pause = +0.1458`) and [`research/s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (Dominica click-ICI split: `term → pause = -0.7521`, `ramp → search = -0.1335`; **zero shared encounters** with Norway). Reuses the same `28` Norway deployments (`S101B` + `S243C`) at **raw individual-click resolution**, adding the `548` `buzztype == 'NA'` buzzes absent from `ltab.csv`.

## 1. Discriminating Question (`H_BIOLOGY` vs `H_BIN_ARTIFACT`)

| Test | `H_BIOLOGY` (true foraging-mode difference) | `H_BIN_ARTIFACT` (`0.5 s` `ltab.csv` binning boundary artifact) |
| --- | --- | --- |
| **C1 (`log1p_term`: `log_next_ibi` vs `log_pause_pos`)** | At click-ICI resolution, `term_s` still sharply shortens **post-pause search** (`log_next_ibi < 0`, larger magnitude than `log_pause_pos`). | At click-ICI resolution, `term_s` shifts to shortening the **immediate post-buzz pause** (`log_pause_pos < 0`, matching Dominica `-0.7521`). |
| **C2 (`log1p_ramp → log_pause_pos`)** | `ramp_s` continues to extend positive post-buzz silence (`> 0`, `LOIO_min > 0`). | `ramp_s → log_pause_pos` collapses or flips once `0.5 s` start-bin truncation is removed. |
| **C3 (`pausedurl <= 60 s` linear conservation)** | Exact `term_s → pausedurl` slope in `S/S` units (`MAIN` and `S_FILT_TRUE`) compared to `S590Z` (`-0.2161`) and `S101B ltab` (`+0.0343` / `S_FILT_TRUE -0.2523`). | Identity check: `β_fpe(term_s) - β_pause(term_s) == 1.0`. |
| **C4 (`dive`-FE stability & `P4` carryover)** | Does `C1` hold under `gap > 600 s` pseudo-dive FE, and does `z_log_dur_k → z_log_dur_{k+1}` flip negative under `dive` FE across the expanded `~3,000`-pair click-matched sample? | Dive-level state / finite-`T` Nickell bias collapses carryover. |

**Scope & listener caveat:** Single tagged male sperm whales (`S101B`/`S243C`); zero recipient or acoustic-exchange claim; no discovery-table or progress-bar edit.

## 2. Pinned Data Sources & Verified Schema (Zero Outcomes Examined)

- [`S101B`](../../SOURCES.md#s101b-buzz-tables) — `Data_Sheet_1.ZIP`, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` (`IsojunnoMiller_2018_btab.csv` ONLY; `.Rd` never loaded).
- [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) — `data_sheet_2.zip`, SHA-256 `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` (`12` `C_table_*.mat` files) and `data_sheet_3.zip`, SHA-256 `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` (`16` `C_table_*.mat` files).
- Credit Isojunno & Miller (2018), Mark Johnson, Peter Madsen, and the 3S crews/teams.
- **Verified pre-scoring alignment:** `28/28` deployments overlap (`0` missing). `3,698 / 3,715` buzzes matched (`3,691 >= 10` clicks, `3,683 >= 20` clicks; `clicks/buzz`: `min=2, p10=135, med=449, p90=1110, max=5462`). All `3,150` classified buzzes matched (`1,061 shallow-sparse`, `1,046 deep`, `768 mid-active`, `275 deep-descent`) plus `548/565` `NA` buzzes (`17` `NA` unmatched).
- Each MAT file contains `sfromtot` (`float64`), `clipped` (`uint8`), `ppeak` (`float64`), `sel90` (`float64`).
- Exact backward-looking `IBI` identity from `S101B`: `next_ibi[k] = IBI[k+1]`, `ttnb[k] = pausedurl[k] + IBI[k+1]`.

## 3. Click-by-Click ICI Sub-Phase Algorithm (Frozen)

For each buzz `k` within deployment `ind`:
1. Select clicks with finite `sfromtot` in `[b_start - 1e-3, b_end + 1e-3]` (sorted chronologically, carrying matching `clipped` flag).
2. Compute `dt = np.diff(t)`, keep strictly positive intervals `dt > 1e-6` (`t_left = t[:-1][mask]`, `t_right = t[1:][mask]`, `dt = dt[mask]`, `inst_rate = 1.0 / dt`).
3. Require **`>= 10` valid click intervals**.
4. Smooth `inst_rate` with a **5-interval rolling median**: `r_smooth[i] = median(inst_rate[max(0, i-2) : min(m, i+3)])` (rejects single missed/echo click spikes without changing boundaries).
5. Primary anchor: **`r_ref = np.percentile(r_smooth, 90.0)`** (`> 0`). Primary threshold: **`theta = 0.70 * r_ref`**.
6. Let `i_start` = first index with `r_smooth >= theta`, `i_end` = last index with `r_smooth >= theta`:
   - `ramp_s = t_left[i_start] - t_left[0]`
   - `plat_s = t_right[i_end] - t_left[i_start]`
   - `term_s = t_right[-1] - t_right[i_end]`
   - Exact additive identity: `ramp_s + plat_s + term_s == t_right[-1] - t_left[0]`.
7. Click-level acoustic controls: `median_rate = median(inst_rate)` (`log_mrate = log(median_rate)`), `p90_rate = r_ref` (`log_xrate = log(r_ref)`), `clipped_frac = mean(clipped)`.

## 4. Pair Eligibility, Weighting & Frozen Verdict Rules

- **Primary `MAIN` pairs:** consecutive `(k, k+1)` within `ind`, valid click-ICI split for buzz `k`, finite `duration[k] > 0`, `pausedurl[k] >= 0`, `IBI[k+1] > 0`, `ttnb[k] = pausedurl[k] + IBI[k+1] <= 600.0 s`, and finite `depth_mean[k]`, `depth_mean[k+1]`, `odba_rms[k] > 0`, `vspeed_mean[k]`, `pitch_var[k] >= 0`, `head_var[k] >= 0`.
- **Design matrix (`X_COLS`):** `[log1p_ramp, log1p_plat, log1p_term, depth_m, log_mrate, log_xrate, log_odba, abs_vs, log_pv, log_hv]`. (Linear `C3`: `[ramp_s, plat_s, term_s, depth_m, log_mrate, log_xrate, log_odba, abs_vs, log_pv, log_hv]`.)
- **Weighting & bootstrap:** Equal weight per deployment (`w_i = 1 / n_ind`), demeaned within `ind` (or `dive_id` for `gap > 600 s` pseudo-dive FE). `2,000`-draw dep-cluster bootstrap (seed `20261227`), `2,000`-draw day-cluster bootstrap (`ind[:8]`, seed `20261228`), and exact `LOIO` (`28` folds).
- **Verdicts:**
  - **C1:** `BIOLOGY_SEARCH_CONFIRMED` if `log1p_term → log_next_ibi` 95% dep CI upper `< 0`, `LOIO_max < 0`, AND `|β(term→next_ibi)| > |β(term→pause_pos)|`; `BIN_ARTIFACT_PAUSE_SHIFT` if `log1p_term → log_pause_pos` 95% dep CI upper `< 0`, `LOIO_max < 0`, AND (`log_next_ibi` CI spans `0` OR `|β(term→pause_pos)| > |β(term→next_ibi)|`); `COMPARTMENT_BOTH_NEGATIVE` if both CIs upper `< 0`; else `COMPARTMENT_NULL_OR_MIXED`.
  - **C2:** `RAMP_PAUSE_SURVIVES_CLICKS` if `log1p_ramp → log_pause_pos` 95% dep CI lower `> 0` AND `LOIO_min > 0`; else `RAMP_PAUSE_BIN_ARTIFACT`.
  - **C3 (`pausedurl <= 60 s`):** `PARTIAL_COMPENSATION` (CI strictly in `(-1, 0)`), `EXACT_COMPENSATION` (CI includes `-1`, upper `< 0`), `TERM_EXTENDS_PAUSE` (CI lower `> 0`), else `NO_TERM_COMPENSATION`.
  - **C4 (`dive`-FE stability):** `DIVE_FE_CONFIRMS_C1` if `dive`-FE `log1p_term → log_next_ibi` (or `log_pause_pos` if `BIN_ARTIFACT_PAUSE_SHIFT`) has 95% dep CI excluding `0` with matching sign; else `DIVE_FE_ATTENUATES_C1`.

## 5. Pre-registered Sensitivities

- `T60` (`0.60 * p90`), `T80` (`0.80 * p90`), `T_RAW` (unsmoothed `inst_rate`, `0.70 * p90`), `T_FIX25` (fixed `25.0 Hz` cutoff on `r_smooth`).
- `S_FILT_TRUE` (`filtBool1 == TRUE`), `S_NO_CLIP` (`clipped_frac == 0`).
- `S_LTAB_MATCHED` (`buzztype != 'NA'`, exact `ltab` subset), `S_NA_ONLY` (`buzztype == 'NA'`, out-of-`ltab` buzzes).
- `S_DAY_EQ` (`day` equal weight), `S_UNWEIGHTED`.

## 6. Verification

- `test_score.py`: 4 synthetic unit tests (click-level `ramp`/`plat`/`term` split rejecting a 1-click echo outlier; `C1` verdict logic; `C2` `ramp→pause` recovery; `C3` `from_plat_end` identity).
- `check.py`: zero-import verifier independently reading all 3 ZIPs and checking `10` headline quantities to `MAX ABS DIFF < 1e-12`.
