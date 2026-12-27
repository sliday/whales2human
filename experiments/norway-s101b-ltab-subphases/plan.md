# Pre-registered Plan — Norway `S101B` `ltab.csv` Sub-Phase Decomposition & Pseudo-Dive Fixed-Effects Audit

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/norway-s101b-ltab-subphases` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct follow-up to [`research/norway-s101b-cross-ocean-buzz-timing`](https://github.com/sliday/whales2human/tree/research/norway-s101b-cross-ocean-buzz-timing) (same `S101B` `Data_Sheet_1.ZIP`, `28` deployments / `23` dates) and Dominica `S590Z` sub-phase tests [`research/s590z-terminal-pause-and-comeback`](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback) and [`research/s590z-buzz-phase-carryover`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-carryover) (**zero shared encounters** between Norway and Dominica). Prior `S101B` `ltab.csv` work (`buzz-tempo-transfer-plan.md`, `T-119`, `T-3205`) used scalar median/peak click rates; this analysis extracts deterministic intra-buzz `ramp`/`plateau`/`terminal` durations and `gap > 600 s` pseudo-dive fixed effects to test the exact three open questions left by the `btab.csv`-only replication.

## 1. Scientific Questions & Rivals

| Question | Hypothesis | Strongest Rival / Failure Condition |
| --- | --- | --- |
| **Q1 (`terminal_s → pausedurl` conservation):** Does a longer deceleration tail (`term_s`) shorten the following silence (`pausedurl`)? | `S590Z` partial compensation: `term_s → pause = -0.2161 s/s [-0.343, -0.077]`; `plat_s → pause = +0.1729 [+0.042, +0.253]`. | Exact conservation (`-1.0 s/s`), no compensation (CI spans `0`), or `term_s` extends pause (`> 0`). |
| **Q2 (`P2` extensive vs intensive pause margin):** Does decomposing total `duration` into `ramp`, `plateau`, and `terminal` resolve why `log_dur` drove `log_pause01 (+0.4382)` while collapsing on `pausedurl > 0 (+0.0562)`? | Opposite-sign sub-phases cancel on pooled `duration`, OR one sub-phase drives `1[pausedurl > 0]` (zero vs positive margin). | Sub-phases share identical signs on both extensive (`has_pause`) and intensive (`log(pausedurl)`) margins, or all CIs span `0`. |
| **Q3 (`P4` dive-FE / Nickell-bias test):** Does Norway's `k → k+1` duration carryover (`+0.1452` under `ind` FE) survive within-dive fixed effects (`gap > 600 s` pseudo-dives)? | In Dominica `S590Z`, `ind`-FE carryover vanished under `dive` FE (dive-level state / Nickell bias). | Genuine buzz-to-buzz carryover persists strictly positive under `dive` FE (`LOIO_min > 0`). |
| **Q4 (`P3` `filtBool1 == TRUE` diagnostic):** Which sub-phase carries the `S2_FILT_TRUE` depth-jump slope (`log_dur = +0.5787`)? | One specific sub-phase (`ramp`, `plat`, or `term`) predicts `log1p(\|Δdepth\|)` beyond `log_ttnb`. | Shared/collinear across sub-phases or null after `log_ttnb` and `dive` FE. |

**Scope & listener caveat:** Single tagged male sperm whales (`S101B`); zero recipient or acoustic-exchange claim. Reused `S101B` archive; no discovery table or progress-bar edit.

## 2. Data Source, Checksums & Schema Facts (Zero Outcomes Examined)

- **Source:** [`S101B`](../../SOURCES.md#s101b-buzz-tables) — Isojunno & Miller (2018), `Data_Sheet_1.ZIP`, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
- **Members read:** **`IsojunnoMiller_2018_btab.csv`** and **`IsojunnoMiller_2018_ltab.csv`** ONLY. `IsojunnoMiller_2018_data.Rd` is never loaded or executed.
- **Verified pre-scoring schema facts:**
  - `btab.csv`: `3,715` valid buzz rows across `28` deployments (`0` unsorted) / `23` dates (`ind[:8]`).
  - `ltab.csv`: `103,294` total rows (`6` NA, `103,288` valid), **100% matched** (`0` unmatched `ltab` rows) to the `3,150` classified buzzes (`1,061 shallow-sparse`, `1,046 deep`, `768 mid-active`, `275 deep-descent`); the `565` unmatched `btab` rows are exactly the `565` `buzztype == 'NA'` rows.
  - Bin counts per matched buzz: `min=1, p10=12, med=25, p90=66, max=392` (`3,147 >= 3`, `3,146 >= 5`, `3,143 >= 6`).
  - Non-`0.5 s` bins occur almost exclusively at buzz start (`first: 3,066`, `last: 3`, `mid: 0`; `med |sum(ltab.duration) - btab.duration| = 0.010 s`, `p99 = 0.217 s`).
  - Backward-looking `IBI` identity from Iteration 65: `IBI[k+1] = sfromtot[k+1] - (sfromtot[k] + duration[k] + pausedurl[k])` (`max |diff| = 7.776e-11 s`). Always use `pausedurl[k]`, `next_ibi[k] = IBI[k+1]`, `ttnb[k] = pausedurl[k] + IBI[k+1]`.
  - Pseudo-dive segmentation (`gap = sfromtot[i] - (sfromtot[i-1] + duration[i-1]) > 600.0 s`, matching `experiments/buzz-tempo-transfer-plan.md`): `645` pseudo-dives across `28` deployments (`min=1, med=4, max=48` buzzes/dive).

## 3. Sub-Phase Extraction & Eligibility Rules (Frozen)

### Deterministic `ltab.csv` alignment & sub-phase split
Within each `ind`, match `ltab` rows with finite `sfromtot`, `duration > 0`, and `clickrate >= 0` falling inside `[b_start - 1e-3, b_end + 1e-3]` (greedy sorted scan). Require **`>= 4` matched bins** and **`r_ref > 0`**, where:
- **Primary anchor (`P90`):** `r_ref = np.percentile(clickrates, 90.0)` (robust to single-bin peak artifacts).
- **Primary threshold (`T70`):** `theta = 0.70 * r_ref`.
- Let `i_start` = first bin index with `clickrate >= theta`, `i_end` = last bin index with `clickrate >= theta`.
- Additive durations (s):
  - `ramp_s = sum(d_i for i < i_start)`
  - `plat_s = sum(d_i for i_start <= i <= i_end)`
  - `term_s = sum(d_i for i > i_end)`
- Note: `ramp_s`, `plat_s`, `term_s >= 0` and `ramp_s + plat_s + term_s = sum(d_i)`.

### Primary `MAIN` pair eligibility
For consecutive pair `(k, k+1)` within the same `ind`:
- Finite `duration[k] > 0`, `pausedurl[k] >= 0`, `IBI[k+1] > 0`, `ttnb[k] = pausedurl[k] + IBI[k+1] <= 600.0 s`.
- Finite covariates: `depth_mean[k]`, `depth_mean[k+1]`, `odba_rms[k] > 0`, `vspeed_mean[k]`, `pitch_var[k] >= 0`, `head_var[k] >= 0`, `rMax[k] >= 0`, `repChange[k] >= 0`.
- Valid sub-phase split for buzz `k` (`>= 4` bins, `r_ref > 0`).
- Covariate transforms: `depth_m = depth_mean`, `log_rmax = log1p(rMax)`, `log_repc = log1p(repChange)`, `log_odba = log(odba_rms)`, `abs_vs = |vspeed_mean|`, `log_pv = log(pitch_var + 1e-4)`, `log_hv = log(head_var + 1e-4)`, `log1p_ramp = log1p(ramp_s)`, `log1p_plat = log1p(plat_s)`, `log1p_term = log1p(term_s)`, `log_dur = log1p(duration)`, `log_ttnb = log(ttnb)`, `log_pause01 = log(pausedurl + 0.1)`, `has_pause = 1[pausedurl > 0]`, `log_djump = log1p(|depth_mean[k+1] - depth_mean[k]|)`.
- For `Q3`, define `dive_id = f"{ind}_d{dive_idx}"` using **all** valid buzzes in `ind` (before filtering `ltab` matches) with gap `> 600.0 s` starting a new pseudo-dive; pair `(k, k+1)` is intra-dive iff `dive_id[k] == dive_id[k+1]` (automatically matches `ttnb <= 600 s`!). Standardize `log_dur`, `log1p_ramp`, `log1p_plat`, `log1p_term` (both `k` and `k+1`, `ddof=0`) on the `Q3` eligible sample (requiring valid next-buzz sub-phases and intra-dive pairs inside pseudo-dives with `>= 2` pairs so `ind`-FE and `dive`-FE run on the **exact same sample**!).

### Weighting, fixed effects & bootstrap
- Primary weighting: equal weight per deployment (`w_i = 1 / n_ind`), demeaned within `ind` (or within `dive_id` for `dive`-FE).
- Bootstrap: `2,000`-draw deployment-cluster bootstrap (seed `20261227`) + `2,000`-draw day-cluster bootstrap (`ind[:8]`, seed `20261228`) + exact leave-one-deployment-out (`LOIO`, `28` folds) min/max.

## 4. Frozen Verdict Rules

- **Q1 (`pausedurl <= 60 s`, linear `ramp_s, plat_s, term_s` + controls):**
  - `PARTIAL_COMPENSATION`: `term_s` 95% dep CI strictly inside `(-1.0, 0.0)`.
  - `EXACT_COMPENSATION`: `term_s` 95% dep CI includes `-1.0` and excludes `0.0`.
  - `TERM_EXTENDS_PAUSE`: `term_s` 95% dep CI lower `> 0.0`.
  - `NO_TERM_COMPENSATION`: otherwise.
  - Also report `from_plat_end = term_s + pausedurl` (identity check: `β_fpe(term_s) - β_pause(term_s) == 1.0`).
- **Q2 (`has_pause`, `log_pause_pos` on `pausedurl > 0`, `log_pause01`, `log_ttnb`):**
  - `SUBPHASES_SPLIT_PAUSE`: on `log_pause01` OR `log_pause_pos`, `log1p_plat` and `log1p_term` have opposite signs and both 95% dep CIs exclude `0`.
  - `PLAT_DRIVES_EXTENSIVE_MARGIN`: `has_pause` `log1p_plat` 95% dep CI lower `> 0` AND `log_pause_pos` `log1p_plat` 95% dep CI spans `0`.
  - `TERM_DRIVES_EXTENSIVE_MARGIN`: `has_pause` `log1p_term` 95% dep CI excludes `0` AND `log_pause_pos` `log1p_term` 95% dep CI spans `0`.
  - `SUBPHASE_PAUSE_MIXED`: otherwise.
- **Q3 (`z_log_dur_k → z_log_dur_{k+1}` on identical `>= 2`-pair pseudo-dive sample, `ind` FE vs `dive` FE):**
  - `CARRYOVER_SURVIVES_DIVE_FE`: `dive`-FE 95% dep CI lower `> 0` AND `LOIO_min > 0`.
  - `CARRYOVER_DIVE_STATE_ARTIFACT`: `ind`-FE 95% dep CI lower `> 0` AND (`dive`-FE 95% dep CI spans `0` OR upper `<= 0`).
  - `CARRYOVER_NULL_BOTH`: otherwise.
  - Also report full `3×3` `ramp`/`plat`/`term` carryover matrix under both `ind` FE and `dive` FE.
- **Q4 (`log_djump` on `S_FILT_TRUE`, `log_ttnb` + `[log1p_ramp, log1p_plat, log1p_term]` + controls):**
  - Identify sub-phases whose 95% dep CI excludes `0` on `S_FILT_TRUE`:
    - exactly `log1p_plat` → `PLAT_CARRIES_FILT_DJUMP`
    - exactly `log1p_term` → `TERM_CARRIES_FILT_DJUMP`
    - exactly `log1p_ramp` → `RAMP_CARRIES_FILT_DJUMP`
    - otherwise → `SUBPHASE_DJUMP_NULL_OR_SHARED`.

## 5. Pre-registered Sensitivities

- `T60` (`theta = 0.60 * p90`), `T80` (`theta = 0.80 * p90`), `T_MAX` (`theta = 0.70 * max`).
- `ONLY_HALF_S`: restrict `ltab` bins to exact `0.5 s` duration (`abs(d - 0.5) < 1e-6`).
- `S_FILT_TRUE`: restrict to `filtBool1 == TRUE`.
- `S_DAY_EQ` (`day` equal weight), `S_UNWEIGHTED`.
- `S_GAP_300` and `S_GAP_1200`: alternative pseudo-dive gap thresholds for `Q3` `dive`-FE check.

## 6. Independent Verification & Tests

- `test_score.py`: 4 synthetic unit tests (exact `ramp`/`plat`/`term` split on planted click-rate profile; `Q1` partial compensation & identity `β_fpe(term) = 1 + β_pause(term)`; `Q2` extensive vs intensive split; `Q3` `ind`-FE vs `dive`-FE recovery when true effect is dive-mean only).
- `check.py`: zero-import verifier reading `Data_Sheet_1.ZIP` directly and checking `10` headline quantities to `MAX ABS DIFF < 1e-12`.
