# Pre-registered Plan — Norway `S101B` Cross-Ocean Replication of Dominica `S590Z` Buzz-Timing Laws

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/norway-s101b-cross-ocean-buzz-timing` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** This tests four quantitative buzz-timing laws discovered on Dominica `S590Z` (Zaffina et al. 2026) in [`research/s590z-terminal-pause-and-comeback`](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback) and [`research/s590z-buzz-phase-carryover`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-carryover) on an **independent ocean and population** (North Atlantic / Norway, `S101B`, Isojunno & Miller 2018), sharing **zero encounters** with `S590Z`. Prior `S101B` analyses in this repository (`T-119`, [`T-3205`](../../theories/failed/next-pursuit-effort.md)) examined subsets of deployments for different outcomes (peak buzz rate and next-pursuit effort); this is the first cross-ocean test of `depth_mean → log(time_to_next_buzz)`, `duration → log(pause + 0.1)`, `|Δdepth|` wait-control, and `k → k+1` duration/rate carryover across all `28` `S101B` deployments.

## 1. Acoustic / Behavioral Question & Rivals

Does a tagged male sperm whale foraging off Norway exhibit the same within-whale buzz-timing relationships observed in Dominica (`S590Z`)?

| Hypothesis | `S590Z` Dominica Benchmark | Strongest Rival / Failure Condition |
| --- | --- | --- |
| **P1 (`depth → shorter wait`):** Deeper buzzes are followed by shorter time-to-next-buzz (`log_ttnb`). | DSWP `-0.0009 [-0.001, -0.000]`, CETI 2024 `-0.0020 [-0.003, -0.000]` per meter | Prey patch density / depth-stratified foraging mode differs in Norway males; depth slope is `>= 0` or CI spans `0`. |
| **P2 (`duration → pause`):** Buzz duration shifts post-buzz pause (`log(pausedurl + 0.1)`). | `S590Z` split buzzes into `plateau` (`+0.1729 s/s` longer pause, `+0.3157` `log_ttnb`) vs `terminal` (`-0.2161 s/s` shorter pause) | `S101B` pools total `duration` without a `plateau`/`terminal` split; cancellation between opposing sub-phases yields null or reversed sign. |
| **P3 (`|Δdepth|` wait-control):** Next-buzz depth displacement `log1p(\|depth_{k+1} - depth_k\|)` tracks elapsed wait time (`log_ttnb`), not buzz duration. | DSWP `log_ttnb +0.4339 [+0.355, +0.510]`, phase slopes null (`NO_PHASE_DEPTH_JUMP`) | Longer buzzes independently precede large vertical excursions even after controlling for `log_ttnb`. |
| **P4 (`k → k+1` carryover):** Consecutive buzzes share positive `duration` self-autocorrelation under deployment FE. | DSWP `ind` FE `plat→plat +0.0695`, `term→term +0.0625` (note: Nickell / dive-state bias possible) | Zero or negative within-whale autocorrelation once current depth and movement covariates are controlled. |

**Scope & listener caveat:** Every row describes one tagged whale's own buzz sequence (`sfromtot`, `duration`, `pausedurl`, `IBI`, movement sensors). No recipient or acoustic exchange is tested.

## 2. Data Source, Checksum, & Verified Schema Identity (Zero Outcomes Examined)

- **Source:** [`S101B`](../../SOURCES.md#s101b-buzz-tables) — Isojunno & Miller (2018), *Data Sheet 1* (`Data_Sheet_1.ZIP`), SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
- **Member read:** **`IsojunnoMiller_2018_btab.csv` ONLY**. `IsojunnoMiller_2018_data.Rd` is never loaded or executed. No source rows are redistributed.
- **Schema facts inspected prior to freezing (no correlations or regression outcomes viewed):**
  - `103,294` total CSV rows; `3,715` rows with non-empty `sfromtot` across `28` deployments (`ind`) and `23` recording-date clusters (`ind[:8]`: `sw05_196..sw17_191`).
  - `sfromtot` is strictly non-decreasing within all `28` deployments (`0` unsorted deployments).
  - **Exact accounting identity verified on all `3,687` consecutive within-`ind` pairs with finite `IBI[k+1]` and `pausedurl[k]`:**
    `IBI[k+1] = sfromtot[k+1] - (sfromtot[k] + duration[k] + pausedurl[k])`
    (`med |diff| = 4.263e-14 s`, `p99 = 6.503e-11 s`, `max = 7.776e-11 s`).
  - Consequently, `IBI` in `S101B` is **backward-looking** (it belongs to the interval *preceding* the row on which it sits). To enforce strict causal ordering from buzz `k` to its subsequent outcome:
    - `pausedurl[k]` = post-buzz pause immediately after buzz `k` (`n = 3,712`, `1,457` zeros).
    - `next_ibi[k] = IBI[k+1]` = search-click interval **after** buzz `k`'s post-buzz pause until buzz `k+1` starts.
    - `ttnb[k] = pausedurl[k] + IBI[k+1] = sfromtot[k+1] - (sfromtot[k] + duration[k])` = exact end-to-start time to next buzz (directly comparable to `S590Z` `time_to_next_buzz_s`).
    - `prev_ibi[k] = IBI[k]` = pre-buzz search interval (available at buzz start; used only in sensitivity `S5`).
  - Missing/non-finite counts across the `3,715` buzz rows: `IBI` (`28` NA, `2` negative, `4` zero), `pausedurl` (`3` NA), `rMax` (`13` NA, `20` zero), `repChange` (`20` NA, `27` zero), `ppeak_max` (`13` NA, `20` `-Inf` — guarded with `np.isfinite` and excluded from primary specification), `depth_mean`/`odba_rms`/`vspeed_mean`/`pitch_var`/`head_var` (`4` NA each; `pitch_var` and `head_var` each have `1` zero).
  - `filtBool1`: `TRUE = 1,891`, `FALSE = 1,824`. `buzztype`: `shallow-sparse = 1,061`, `deep = 1,046`, `mid-active = 768`, `deep-descent = 275`, `NA = 565`.

## 3. Exact Eligibility, Transformations & Estimation Rules

### Primary sample (`MAIN`)
For each consecutive pair `(k, k+1)` within the same `ind` (ordered by `sfromtot`):
1. Require finite values for: `duration[k]`, `pausedurl[k]`, `IBI[k+1]`, `depth_mean[k]`, `depth_mean[k+1]`, `odba_rms[k]`, `vspeed_mean[k]`, `pitch_var[k]`, `head_var[k]`, `rMax[k]`, `repChange[k]`. (For `P4`, also require finite `duration[k+1]`, `rMax[k+1]`, `repChange[k+1]`.)
2. Require positivity / domain bounds: `duration[k] > 0`, `pausedurl[k] >= 0`, `IBI[k+1] > 0`, `odba_rms[k] > 0`, `pitch_var[k] >= 0`, `head_var[k] >= 0`, `rMax[k] >= 0`, `repChange[k] >= 0`.
3. Define `ttnb[k] = pausedurl[k] + IBI[k+1]`. Require **`0 < ttnb[k] <= 600.0` s** (10-minute within-foraging-bout horizon; excludes inter-dive surface intervals and rare multi-hour gaps).
4. Record exact excluded counts by reason (`last_buzz`, `na_or_nonfin`, `nonpos_ibi`, `gt_600s`, `p4_na_next`).

### Transformations
- `log_ttnb = log(ttnb)`
- `log_next_ibi = log(next_ibi)`
- `log_pause01 = log(pausedurl + 0.1)` (constant `0.1 s` frozen to handle exact zeros)
- `log_dur = log1p(duration)`
- `log_rmax = log1p(rMax)`
- `log_repc = log1p(repChange)`
- `depth_m = depth_mean` (meters; matches `S590Z` units)
- `log_odba = log(odba_rms)`
- `abs_vs = abs(vspeed_mean)`
- `log_pv = log(pitch_var + 1e-4)`
- `log_hv = log(head_var + 1e-4)`
- `log_djump = log1p(abs(depth_mean[k+1] - depth_mean[k]))`
- For `P4`, standardize `log_dur`, `log_rmax`, `log_repc` (both `k` and `k+1`) to mean `0`, std `1` (`ddof=0`) across the `P4` eligible sample before within-`ind` demeaning.

### Weighting, fixed effects & uncertainty
- **Primary weighting:** equal weight per deployment (`w_i = 1 / n_ind`), demeaned within `ind` (weighted `ind`-FE OLS, solving `(X_w' X_w) β = X_w' y_w` where `X_w, y_w` are `sqrt(w)`-scaled within-`ind` demeaned matrices).
- **Sensitivity weighting:** equal weight per recording-date cluster (`ind[:8]`, `23` clusters), plus unweighted pooled `ind`-FE OLS.
- **Bootstrap:** `2,000`-draw deployment-cluster bootstrap (NumPy `default_rng(20261227)`), resampling the `28` deployments with replacement and computing percentile `[2.5%, 97.5%]` CIs. Also compute a `2,000`-draw day-cluster (`ind[:8]`, `23` clusters) bootstrap (seed `20261228`) and exact leave-one-deployment-out (`LOIO`, `28` folds) min/max for every primary headline coefficient.

## 4. Regression Specifications & Frozen Verdict Rules

- **P1 (`log_ttnb` and secondary `log_next_ibi`):** regress on `[depth_m, log_dur, log_rmax, log_repc, log_odba, abs_vs, log_pv, log_hv]`.
  - `DEPTH_SHORTENS_REPLICATED`: `β(depth_m)` on `log_ttnb < 0`, 95% dep-bootstrap CI upper `< 0`, AND `LOIO_max < 0`.
  - `DEPTH_LENGTHENS_REVERSED`: `β(depth_m)` on `log_ttnb > 0`, 95% dep-bootstrap CI lower `> 0`.
  - `DEPTH_NULL_OR_MIXED`: otherwise.
- **P2 (`log_pause01`, plus secondary `log_ttnb` and `log_next_ibi`):** same design matrix as P1.
  - `DURATION_EXTENDS_PAUSE`: `β(log_dur)` on `log_pause01 > 0`, 95% dep-bootstrap CI lower `> 0`, AND `LOIO_min > 0`.
  - `DURATION_SHORTENS_PAUSE`: `β(log_dur)` on `log_pause01 < 0`, 95% dep-bootstrap CI upper `< 0`, AND `LOIO_max < 0`.
  - `DURATION_PAUSE_NULL`: otherwise.
- **P3 (`log_djump`):** regress on `[log_ttnb, log_dur, log_rmax, log_repc, depth_m, log_odba, abs_vs, log_pv, log_hv]`.
  - `WAIT_DOMINATES_DEPTH_JUMP`: `β(log_ttnb) > 0`, 95% dep-bootstrap CI lower `> 0`, `|β(log_ttnb)| > 2 * |β(log_dur)|`, AND (either `log_dur` 95% CI spans `0` OR `|β(log_dur)| < 0.15`).
  - `DURATION_PREDICTS_DEPTH_JUMP`: `log_dur` 95% CI excludes `0` AND `|β(log_dur)| >= 0.15`.
  - `DEPTH_JUMP_MIXED`: otherwise.
- **P4 (`z_log_dur_{k+1}`, plus full `3×3` matrix for `z_log_dur`, `z_log_rmax`, `z_log_repc`):** regress on `[z_log_dur_k, z_log_rmax_k, z_log_repc_k, depth_m_k, log_odba_k, abs_vs_k, log_pv_k, log_hv_k]`.
  - `CARRYOVER_SELF_POSITIVE`: `β(z_log_dur_k → z_log_dur_{k+1}) > 0`, 95% dep-bootstrap CI lower `> 0`, AND `LOIO_min > 0`.
  - `CARRYOVER_NULL_OR_NEGATIVE`: otherwise.

## 5. Pre-registered Sensitivity Checks & Strata

- `S1_PAUSE_POS`: restrict `MAIN` to `pausedurl[k] > 0` and also fit `log(pausedurl[k])`.
- `S2_FILT_TRUE`: restrict `MAIN` to `filtBool1[k] == TRUE` (Isojunno & Miller's audited quality subset).
- `S3_PPEAK`: restrict `MAIN` to `np.isfinite(ppeak_max[k])` and add `ppeak_max[k]` covariate.
- `S4_UNCAPPED`: remove the `ttnb[k] <= 600.0` cap (keep all `IBI[k+1] > 0`).
- `S5_PREV_IBI`: restrict to pairs with finite `IBI[k] > 0` and add `log(IBI[k])` as pre-buzz pace control.
- `S6_DAY_EQ`: equal weight per recording-date cluster (`ind[:8]`, `23` clusters).
- `S7_UNWEIGHTED`: unweighted pooled `ind`-FE OLS.
- `S8_BUZZTYPE`: separate `MAIN` fits inside `shallow-sparse`, `mid-active`, `deep`, `deep-descent`, and `NA` (descriptive strata; no verdict override).
- `S9_LINEAR_PAUSE`: fit raw `pausedurl[k]` (s) on `duration[k]` (s) + linear controls within `pausedurl[k] <= 60 s` for direct comparison with `S590Z`'s `s/s` pause slopes.

## 6. Independent Verification & Tests

- `test_score.py`: 4 synthetic unit tests (exact `IBI` accounting identity & backward-lag guard; weighted `ind`-FE slope recovery with `-Inf` `ppeak_max` guard; `P3` wait-control dominance; `P4` carryover matrix recovery).
- `check.py`: standalone zero-import verifier re-reading `Data_Sheet_1.ZIP` directly and confirming `10` headline quantities to `MAX ABS DIFF < 1e-12`.
- Hygiene & privacy: commit derived summaries only; zero raw CSV rows; zero local paths; never touch `README.md` or `assets/progress.json`.
