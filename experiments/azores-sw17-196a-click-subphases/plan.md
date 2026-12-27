# Pre-registered Plan — Azores `sw17_196a` Third-Ocean Click-Level Buzz Sub-Phases (`S-AZORES-ECHO`)

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/azores-sw17-196a-click-subphases` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct third-ocean out-of-sample test of the Norway vs Dominica sub-phase compartment divergence established in [`research/norway-s243c-click-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s243c-click-subphases) (Norway `log1p_term → log_next_ibi = -0.7063`, `dive` FE `-0.4571`, `log_pause_pos = -0.0045`; `log1p_ramp → log_pause_pos = +0.1192`), [`research/s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (Dominica `dive` FE `log1p_term → log_pause = -0.7521`, `log_next_search = -0.1185`; `log1p_ramp → log_next_search = -0.1335`), and [`research/cross-ocean-term-depth-interaction`](https://github.com/sliday/whales2human/tree/research/cross-ocean-term-depth-interaction) (raw-depth law falsified; matched `<550` / `550–750 m` bins still diverge sharply). Uses **Azores `sw17_196a`** (`S-AZORES-ECHO`, **`N = 1` whale**, `26` dives with buzzes, `20` dives with `>= 2` buzzes, `82` intra-dive pairs) — **zero shared encounters** with Norway `S101B`/`S243C` or Dominica `S590Z`. Prior repo work on `S-AZORES-ECHO` (`T-503` / `T-624`) tested echo-clock and echo-pace questions, not buzz sub-phase timing.

## 1. Discriminating Hypothesis (`H_THIRD_OCEAN`)

In a third independent ocean (`Azores`, **single tagged whale `sw17_196a`**, median buzz depth `585.4 m`, `64/82` pair buzzes with seafloor-echo `bottom_dist`), does a longer click-level terminal tail (`log1p_term`) compress the **post-pause search interval** (Norway-like) or the **immediate post-buzz silence** (Dominica-like), and does `log1p_ramp` lengthen pause (Norway-like) or shorten search (Dominica-like)?

| Test | Prediction under Norway-like | Prediction under Dominica-like | Failure / Null |
| --- | --- | --- | --- |
| **A1 (Compartment test — PRIMARY):** Compare `log1p_term → log_next_search` vs `log1p_term → log_pause` (`MAIN` pooled OLS, `dive_no` cluster bootstrap, `20` dives, `82` pairs). | `search` 95% dive CI `< 0` and `|search| > |pause|`. | `pause` 95% dive CI `< 0` and `|pause| > |search|`. | Both CIs span `0` (`AZORES_UNDERPOWERED_OR_NULL`), or both `< 0` (`AZORES_BOTH_NEGATIVE`). |
| **A2 (`ramp` sign check):** Compare `log1p_ramp → log_pause` (Norway `+0.1192`) vs `log1p_ramp → log_next_search` (Dominica `-0.1335`). | `pause` CI `> 0`. | `search` CI `< 0`. | Both CIs span `0` (`RAMP_NULL`). |
| **A3 (Descriptive seafloor / diurnal strata):** `bottom_dist < 0.133 s` (`~100 m` benthic, `n = 43` pairs) vs `>= 0.133 s` (off-bottom, `n = 21`), and `day` (`n = 51`) vs `night` (`n = 31`). | Benthic vs off-bottom reported descriptively alongside CIs (exploratory given small `n`). | Same — descriptive context only, no primary verdict weight. | Underpowered strata flagged explicitly. |
| **A4 (`depth_m` universal gradient):** `depth_m → log_next_search` (and `log_pause`). | `< 0` (matching Dominica `-0.001162` and Norway `-0.000691`). | `< 0` in both. | 95% dive CI spans `0` (`DEPTH_NULL_OR_POS`). |

**Hard boundaries & pseudoreplication caveat:** **`N = 1` whale (`sw17_196a`).** Every bootstrap CI clusters by **`dive_no` (`20` dives with pairs)** and cannot quantify between-whale variance; any match or mismatch is single-individual evidence only, not a population-level replication. Never run downloaded `.m` scripts. Single-whale kinematics only; zero listener/communication claim; no discovery-table or progress-bar edit.

## 2. Pinned Data Sources (Zero Outcomes Examined)

- [`S-AZORES-ECHO`](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) — Tønnesen, Oliveira, Johnson & Madsen (2020), *Biology Letters* (`10.1098/rsbl.2020.0134`), Dryad v1 (`10.5061/dryad.tqjq2bvwg`), CC0 1.0, Zenodo `3981161`:
  - `sw17_196a_buzz.mat` — SHA-256 `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2` (`108` buzzes across `26` dives, `dive_no` 1–27 excluding 16; `63` day, `45` night; `depth` `33.7–685.7 m`, med `585.4 m`).
  - `sw17_196a_data.mat` — SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004` (`whale` struct array, `27` dives, `CLreg` regular click times).
  - `sw17_196a_echo.mat` — SHA-256 `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf` (`echo` struct array, `27` dives, `prey` cell array of `(k, 3)` `[click_time, two_way_tt, echo_level]`).
- Non-outcome structural checks verified before freezing:
  - `108/108` buzzes have `>= 10` intervals with `dt > 1e-6`, `min(CLbz) == start` (`max |diff| = 0.000e+00`), `max(CLbz) == end` (`max |diff| = 0.000e+00`), `end - start == duration` (`max |diff| = 0.000e+00`), `bz_no` matches `start` order in every dive, `depth` finite on `108/108`.
  - **`82` consecutive intra-dive buzz pairs** across **`20` dives** (`1–7` pairs/dive, med `4.0`). `82/82` have strictly positive `pause` and `next_search` (`0` cases where `t_reg >= next_buzz.start`). `4` pairs have `ttnb > 600 s` (`78` pairs with `ttnb <= 600 s`).
  - Pair strata: `bottom_dist` finite `64/82` (`< 0.133 s`: `43`; `>= 0.133 s`: `21`); `diurnal` `day`: `51`, `night`: `31`.
  - Pre-buzz prey echo clicks in `[start - 10, start)`: `59/108` buzzes `> 0`, med `2.0`, max `40`.

## 3. Exact Algorithm, Covariates & Frozen Verdict Rules

- **Click-level sub-phase segmentation (verbatim from [`norway-s243c-click-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s243c-click-subphases)):**
  - Sort `CLbz` finite timestamps `t_clicks`. Compute `dt = diff(t_clicks)`, retain `mask = dt > 1e-6` (`>= 10` intervals required).
  - `t_left = t_clicks[:-1][mask]`, `t_right = t_clicks[1:][mask]`, `inst_rate = 1.0 / dt[mask]`.
  - `sig = rolling_median_5(inst_rate)` over window `[max(0, i-2) : min(m, i+3)]`.
  - `p90 = percentile(sig, 90.0)`, `med_rate = median(inst_rate)`, `theta = frac * p90` (`frac = 0.70` primary; `0.60` for `T60`; `0.80` for `T80`).
  - `hi = flatnonzero(sig >= theta)`, `i_start = hi[0]`, `i_end = hi[-1]`.
  - `ramp_s = t_left[i_start] - t_left[0]`, `plat_s = t_right[i_end] - t_left[i_start]`, `term_s = t_right[-1] - t_right[i_end]`.
  - Predictors: `log1p_ramp = log1p(ramp_s)`, `log1p_plat = log1p(plat_s)`, `log1p_term = log1p(term_s)`, `depth_m = buzz.depth`, `log_mrate = log(med_rate)`, `log_xrate = log(p90)`.
- **Causal forward outcomes within same `dive_no`:**
  - Sort buzzes in each `dive_no` by `start`. For consecutive pair `(k, k+1)`:
    - `t_reg = min(CLreg[dive_no] > buzz[k].end)`
    - `pause_s = t_reg - buzz[k].end` -> `log_pause = log(pause_s)`
    - `next_search_s = buzz[k+1].start - t_reg` -> `log_next_search = log(next_search_s)`
    - `ttnb_s = buzz[k+1].start - buzz[k].end = pause_s + next_search_s` -> `log_ttnb = log(ttnb_s)`.
- **Design matrix (`MAIN` — parsimonious for `n = 82`, zero individual FE since `N = 1`):**
  - Pooled OLS with intercept: `X_COLS = [log1p_ramp, log1p_plat, log1p_term, depth_m, log_mrate, log_xrate]`.
  - Weighting: equal weight per pair (`w = 1.0`, matching single-whale dive sampling); `S_DIVE_EQ` checks equal weight per dive (`w = 1 / n_pairs_in_dive`).
  - Uncertainty: **`2,000`-draw `dive_no` cluster bootstrap** (seed `20261227`) across the `20` dives with pairs, plus **`20`-fold leave-one-dive-out (`LOIO`)**.
- **Frozen verdicts (evaluated on `MAIN` pooled OLS `dive_no`-cluster 95% CIs):**
  - **A1 (`term_compartment`):**
    - `AZORES_NORWAY_LIKE` if `term→search` CI upper `< 0`, `term→pause` CI spans `0`, and `|term→search| > |term→pause|`.
    - `AZORES_DOMINICA_LIKE` if `term→pause` CI upper `< 0`, `term→search` CI spans `0`, and `|term→pause| > |term→search|`.
    - `AZORES_BOTH_NEGATIVE` if both CI uppers `< 0`.
    - Else `AZORES_UNDERPOWERED_OR_NULL`.
  - **A2 (`ramp_sign`):**
    - `RAMP_NORWAY_LIKE` if `ramp→pause` CI lower `> 0` and `ramp→search` CI spans `0` (or `> 0`).
    - `RAMP_DOMINICA_LIKE` if `ramp→search` CI upper `< 0` and `ramp→pause` CI spans `0` (or `< 0`).
    - `RAMP_BOTH_MIXED` if both CIs exclude `0` with opposite/same signs not covered above.
    - Else `RAMP_NULL`.
  - **A4 (`depth_gradient`):**
    - `DEPTH_SHORTENS_SEARCH` if `depth_m→log_next_search` CI upper `< 0`.
    - `DEPTH_LENGTHENS_SEARCH` if CI lower `> 0`.
    - Else `DEPTH_NULL`.
- **Also reported descriptively (secondary comparison to Iter 66–68):**
  - Total-duration carryover `z_log_dur_k → z_log_dur_{k+1}` (pooled vs `dive_no` FE) to test whether within-dive FE shifts carryover negative in this third ocean too.
  - `S_BOTTOM_CTRL`: add `log1p(bottom_dist)` on the `64` finite-`bottom_dist` pairs.

## 4. Sensitivities

- `S_CAP_600`: restrict to `0 < ttnb_s <= 600.0` (`78` pairs).
- `S_DIVE_FE`: within-`dive_no` fixed effects (demeaned by dive across `20` dives, `82` pairs; note effective df = `82 - 20 - 6 = 56`).
- `S_DIVE_EQ`: equal weight per dive (`1 / n_pairs_in_dive`).
- `S_DIURNAL_CTRL`: add `is_night` indicator (`0`/`1`).
- `S_PREY_CTRL`: add `log1p(n_prey_10s)` where `n_prey_10s` counts prey echo clicks in `[start - 10, start)`.
- `T60` (`frac = 0.60`), `T80` (`frac = 0.80`), `S_UNSMOOTH` (`smooth = False`).
- Strata (descriptive): `STRATA_BENTHIC` (`bottom_dist < 0.133 s`, `43` pairs), `STRATA_OFFBOTTOM` (`bottom_dist >= 0.133 s`, `21` pairs), `STRATA_DAY` (`51` pairs), `STRATA_NIGHT` (`31` pairs).

## 5. Verification

- `test_score.py`: 4 synthetic unit tests (exact `segment_buzz_clicks` ramp/plat/term recovery; `A1` `AZORES_NORWAY_LIKE` verdict; `A1` `AZORES_DOMINICA_LIKE` verdict; `A2`/`A4` sign verdicts + causal `CLreg` pairing).
- `check.py`: zero-import verifier independently loading all 3 `.mat` files (`sw17_196a_buzz.mat`, `sw17_196a_data.mat`, `sw17_196a_echo.mat`) and checking `10` headline quantities to `MAX ABS DIFF < 1e-12`.
