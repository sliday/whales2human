# Plan · High-power continuous positive control across S23, S148M, and S160W

Frozen before any behavioral outcome, buzz rate, depth residual, or exposure comparison was computed on any of the three datasets. Owner: `@meowfield`. Track ID: `[NEW]` until a draft PR number exists.

## Why

[T-89](../theories/failed/positive-control.md) applied the repository's onset-based listener test to the 2005–2010 Norwegian sonar and killer-whale exposures ([S23](../SOURCES.md#s23-norway-sonar-states)). Prior-state foraging eligibility (20/31 lost) and local ±120 min baseline requirements (10/31 lost) left **1 of 31** exposures scorable, so the control was inconclusive. Open follow-up [#449](https://github.com/DenisSergeevitch/whales2human/pull/449) removed onset eligibility but still required per-tag past `Baseline` rows, leaving **14 of 31** (structural ceiling 15/31 because `sw05_199a/b/c` carry no `Baseline` label in S23).

[T-478](../theories/failed/sonar-rate.md) applied #449's past-only 5-min-buzz-stratum rate rule to the 2019 exposures ([S160W](../SOURCES.md#s160w-norway-2019-paired-tags)). Coverage reached 26 of 27 sonar passes, yet `O/E` was **1.026** (sign-flip `p = 0.832`). A post hoc placebo on unexposed 41-min windows showed why: extrapolating a rate conditioned on the prior 5 minutes over a 41-min horizon produced `O/E = 5.351` (stratum `0`) and `0.512` (stratum `2+`). The repository still lacks a calibrated, placebo-clean positive control.

This plan freezes a **non-eligibility-gated, 1-minute-ahead continuous forecasting test** that predicts each whale's next-minute feeding buzz (`buzz_t in {0, 1}`) from its own prior 5-minute buzz and depth kinematics (`H0`), fitted strictly out-of-cluster on pure `Baseline` minutes. It is evaluated separately and pooled across three **completely non-overlapping** Norwegian controlled-exposure datasets (2005–2019):

1. **A · S23** (Isojunno et al. 2016, CC0, 2005–2010): 12 tags, 10 experiment clusters, 33 active runs (31 observable transitions), 4 control runs, 4,425 pure `Baseline` minutes.
2. **B · S148M 2016–2017** (Isojunno et al. 2020, CC BY 4.0, 2016–2017 only — all 12 pre-2016 tags excluded because they overlap S23): 16 tags, 14 experiment clusters (12 with active sonar), 39 active sonar runs (`CAS`, `CAS2`, `MPAS`, `HPAS`), 12 `NS` vessel-pass control runs.
3. **C · S160W** (Wensveen et al. 2025, 2019; double-tags `sw19_248a`, `sw19_250b` excluded): 15 unique-whale tags, 9 experiment clusters, 27 active sonar runs, 3 `NS` control runs, 6,943 clean pre-first-event `Baseline` minutes.

Combined: **43 unique tagged whales, 33 independent experiment clusters (28 active-exposure clusters, 5 baseline-only), 99 active exposure runs, and 19 control runs**, with zero duplicated whales across collections.

### Other sources screened (not scored as positive controls)

- **S1090S** (SAMOS underway ship track, *Oscar Elton Sette*, 18–19 July 2017): surface vessel speed/course/heading only, paired with passive distant detections (7–29 km) and no individual tagged listener traces.
- **S400M** (Madsen et al. 2006 Table I PDF, SWSS 2002–2003 air-gun timing): metadata table only; no released public minute-by-minute behavioral series aligned to those pulses.
- **S09** (WhaleSonic 2023–2024 hydrophone array): 12 overview rows mention speakers/playbacks/pingers (mostly array calibration or opportunistic orca/vessel encounters), with no controlled playback behavioral log and no individual tagged whales.
- **SADEON** (ADEON 4-channel bottom-landers): passive audio with hourly presence worksheets; no controlled vessel-exposure log paired with individual tagged listener kinematics.

## Inputs and SHA-256 verification

Full 64-character checksums are pinned in `experiments/continuous-pos-control-archives.sha256` and verified before reading:

- `S23/spermwhale_sonar_state_series.csv`: `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`
- `S148M/Manuscript_mtab_etab.Rd`: `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`
- `S148M/README.txt`: `8606fbf638d88f5d49b99e3ed9c5ddeda60530c1aabe3a26ef2734bbcf49b1bd`
- `S160W/Supplementary_data.Rdata`: `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`

`Manuscript_mtab_etab.Rd` (RDX2) and `Supplementary_data.Rdata` (RDX3) are parsed directly with a pure-Python XDR reader. No R code from providers is executed and no objects are unpickled.

## Data already inspected before freezing

Only schema, column names, row counts, missingness counts, UTC timestamp overlaps, overall `depth` min/max (S23 and S148M 16–17), and episode/label counts were inspected. **No buzz fraction, state distribution, vertical velocity, residual, dose-outcome correlation, or exposure-versus-baseline outcome was computed on any dataset.** The published findings of Isojunno et al. (2016, 2020) and Wensveen et al. (2025) are already known (that is why these datasets serve as a positive control), so this benchmark is an **exploratory methodological calibration**, not a discovery about sperm whale codas.

## Exact definitions

### Prediction target, caller, recipient, and prediction time

- **Stimulus source:** experimental naval sonar transmitter, killer-whale playback speaker, or control vessel/noise playback (`active` vs `control`).
- **Recipient:** the tag-wearing male sperm whale (S23/S148M `Focal` and simultaneous companion tags; S160W unique-whale tags inside fit masks).
- **Prediction time:** end of minute `t - 1`, forecasting minute `t` strictly from minutes `t - 5 .. t - 1` (zero future information, zero exposure information inside `H0`).
- **Primary behavior (`y_t`):** binary feeding buzz occurrence in minute `t`:
  - S23: `1` if `buzz == "1"` else `0`.
  - S148M 2016–2017: `1` if `nBUZZ > 0` else `0` (`NA`/`NaN` treated as a missing row).
  - S160W: `1` if `BUZZ_pres > 0` else `0` (`NA`/`NaN` treated as a missing row).
- **Depth (`d_t`):** `depth` (S23) or `depth_first` (S148M 16–17, S160W) in metres, clamped at `max(0.0, d_t)` inside `log1p`.
- **Expected direction:** fewer buzz minutes than forecast by `H0` during active exposures (`O/E < 1`, negative residuals, positive out-of-fold log-loss gain `ΔLL > 0`).
- **Strongest competing explanation:** dive-cycle scheduling / state regression to the mean (the artifact that broke T-478), or non-acoustic vessel disturbance (`Control approach`, `Noise control PB`, `NS`).

### Labels, clusters, and episodes

Consecutive minutes mean `m[i] - m[i-1] == 1` (S23, `m = round(sfromtot / 60)`) or `abs((t[i] - t[i-1]) - 60) <= 1` (S148M `Start_UTC`, S160W `datetime`), with non-missing `buzz` and `depth` at both rows.

- **S23:**
  - `active`: `SON 05`, `MFAS`, `LFAS`, `LFAS-DS`, `Killer whale sound PB`
  - `control`: `Control approach`, `Noise control PB`
  - `baseline`: `Baseline`
  - `excluded`: all `post`/`Post` rows and `Post secondary tagging`
  - Clusters (10 total; 7 active): `sw05_196a`, `sw05_199` (`199a+b+c`, confirmed overlapping in UTC via S148M timestamps), `sw08_152a`, `sw09_141a`, `sw09_142a`, `sw09_153a`, `sw09_160a`, `sw10_147a`, `sw10_149a`, `sw10_150a`.
  - Secondary dose: `RL` (finite float).
- **S148M 2016–2017 (`sw16_*`, `sw17_*` only):**
  - `active`: `CAS`, `CAS2`, `MPAS`, `HPAS`
  - `control`: `NS`
  - `baseline`: `Baseline`
  - `excluded`: all `Post ...`, `Biopsy`, `Post Biopsy`, `Tagging`, `Post Tagging`
  - Clusters (14 total; 12 active): `sw16_126a`, `sw16_130a`, `sw16_131a`, `sw16_134a`, `sw16_134b`, `sw16_135a`, `sw16_136a`, `sw17_179a`, `sw17_180a`, `sw17_182` (`182a+b`, overlap 12.4 h), `sw17_184a`, `sw17_186` (`186a+b`, overlap 12.0 h), `sw17_188a`, `sw17_191a`.
  - Secondary dose: `SELmax_incr` (finite float).
- **S160W (unique tags inside fit masks; excludes `sw19_248a`, `sw19_250b`):**
  - `active`: finite `SEL_max_incr > 0`
  - `control`: `bool(NS)` and not `active`
  - `baseline`: `fitBool_baseline` and not `bool(TS)` and not `active` and not `control` and row index strictly before that tag's first `active` or `control` row
  - `excluded`: all other rows
  - Clusters (9 total; 9 active): `241` (`241a+b`), `243` (`243a`), `244-245` (`244a+245a`), `248` (`248b`), `250` (`250a`), `253` (`253b+c`), `254` (`254a`), `255` (`255b+c+d`), `259` (`259a+b`).
  - Secondary dose: `SEL_max_incr` (finite float).

An **episode** is a maximal consecutive run on one tag with the same `label` (`active` or `control`) and identical raw session label (`SON`/`NS` in S160W). A minute `t` is **eligible** for scoring if its 5 immediately preceding minutes `t - 5 .. t - 1` exist consecutively with non-missing `buzz` and `depth`. An episode is **scored** if it has ≥ 1 eligible minute (even if the episode starts at minute 0 of a record, minutes from index 5 onward are scored; both total-run coverage and observable-transition-start coverage are reported). **No prior-state foraging eligibility gate and no ±120 min local baseline gate are applied.**

For pure `baseline` training minutes and pure `baseline` placebo minutes, **all 6 rows `t - 5 .. t`** must carry label `baseline` and be consecutive.

### Forecasting models (fitted strictly out-of-cluster)

For each held-out experiment cluster `c` inside a dataset, `H0` is trained strictly on pure `baseline` minutes from all **other** clusters `c' != c` in that dataset:

1. `b1 = buzz_{t-1}`
2. `b2 = buzz_{t-2}`
3. `b3_5 = (buzz_{t-3} + buzz_{t-4} + buzz_{t-5}) / 3`
4. `ld = log(1 + max(0, depth_{t-1}))`
5. `ld2 = (ld - mean_ld_train)^2`
6. `v1 = (depth_{t-1} - depth_{t-2}) / 100`
7. `v4 = (depth_{t-1} - depth_{t-5}) / 400`
8. `abs_v1 = abs(depth_{t-1} - depth_{t-2}) / 100`

Features are standardized using training-fold mean and SD (constant columns dropped). `H0` is L2-regularized logistic regression (`lambda = 1.0` on slopes, unpenalized intercept) solved by Newton-Raphson to gradient norm `< 1e-10`.

`H1_exp` adds one scalar exposure offset `beta`: `p1_t = sigmoid(logit(p0_t) + beta * is_active_t)`, where `beta` is fit strictly on the `active` minutes of all **other** exposed clusters `c' != c` with their out-of-fold `logit(p0_t)` fixed and L2 penalty `lambda_beta = 1.0` (Newton-Raphson). Out-of-fold log-loss gain on cluster `c`'s active minutes is `ΔLL = (LL_H0 - LL_H1) / n_scored` (nats per minute; `> 0` indicates genuine out-of-cluster forecasting gain).

### Unit of inference and test statistics

Cluster `c` is the unit of inference (aggregating all eligible minutes of a given kind inside `c`):

- `O_c = sum y_t`, `E_c = sum p0_t`, `V_c = sum p0_t (1 - p0_t)` (exact Bernoulli variance of the 1-step martingale difference residual under `H0`).
- `Z_c = (O_c - E_c) / sqrt(V_c)` (clusters with `V_c == 0` omitted from `Z` sum and noted).
- **One-sided cluster sign-flip p-value:** share of sign vectors `s in {-1, +1}^K` with `sum s_c Z_c <= sum Z_c + 1e-12`. Exact enumeration for `K <= 16`; `100,000` deterministic draws (`random.Random(0)`) for `K > 16`.
- **Cluster bootstrap 95% CI on `O/E`:** `10,000` draws of clusters with replacement (`random.Random(0)`), percentile 2.5% and 97.5%.
- **Leave-one-cluster-out (LOCO):** minimum and maximum total `O/E` when omitting each cluster in turn.

Pooled statistics combine all 28 active-exposure clusters (and 15 control-bearing clusters) across A, B, and C, keeping each dataset's own out-of-cluster `H0` and `beta` predictions.

### Controls and calibration checks

1. **Quiet-period 41-min placebo windows:** Tile every contiguous run of pure `baseline` minutes (after its first 5 rows) into non-overlapping 41-min windows. Score using out-of-cluster `H0` overall **and stratified by T-478's prior-5-min buzz count (`0`, `1`, `2+`)**.
2. **Quiet-period random pseudo-exposure false-positive rate (FPR):** `1,000` replicates (seed `0`) per dataset and pooled. In each replicate, for every tag that holds ≥ 1 real active run and has a contiguous pure `baseline` stretch long enough, draw a contiguous `L`-minute window (where `L` is the median active run length on that tag, capped at 41 min) strictly inside pure `baseline` (after 5 prior baseline minutes). Run the detection criteria (`O/E < 1`, one-sided sign-flip `p < 0.05`, cluster bootstrap UB `< 1.0`, LOCO max `< 1.0`). Record FPR and Wilson 95% CI.
3. **Pre-onset shifted placebo:** For each active episode starting at `t0` with length `L`, shift to `[t0 - L - 10, t0 - 11]`. Keep only windows where every minute in `[t0 - L - 15, t0 - 11]` is `baseline` (strictly unexposed pre-onset period). Run the exact detection criteria.
4. **Experimental control runs:** Score `Control approach`, `Noise control PB` (S23), and `NS` (S148M 16–17, S160W) identically.

## Decision rule (frozen)

For each dataset (A, B, C) and for the pooled ensemble (A+B+C), the positive control **PASSES** if and only if **all four** gates hold:

1. **Coverage:** ≥ 80% of all active exposure runs scored (and ≥ 80% of observable-transition starts scored).
2. **Calibration (quiet-period placebo):**
   - Pooled 41-min `baseline` placebo `O/E` inside `[0.90, 1.10]`;
   - Every prior-5-min buzz stratum (`0`, `1`, `2+`) with ≥ 20 windows has `O/E` inside `[0.80, 1.20]`;
   - Random pseudo-exposure FPR `<= 0.08` (for datasets with ≥ 5 baseline-eligible exposed clusters; report exact FPR and Wilson CI always).
3. **Detection (active exposures):**
   - Total `O/E < 1.0`;
   - One-sided cluster sign-flip `p < 0.05`;
   - Cluster bootstrap 95% CI upper bound for `O/E < 1.0`;
   - Every leave-one-cluster-out `O/E < 1.0`;
   - Out-of-fold log-loss gain `ΔLL > 0`.
4. **Specificity:**
   - Pooled experimental `control` runs do NOT satisfy all of `O/E < 1.0`, `p < 0.05`, bootstrap UB `< 1.0`, LOCO max `< 1.0` (if they do, verdict is `CONFOUNDED_OR_VESSEL_EFFECT` and we inspect active vs control directly);
   - Pre-onset shifted placebo windows (when ≥ 3 clusters qualify) do NOT satisfy those same four detection conditions.

If Gate 1 fails: `INCONCLUSIVE_FOR_COVERAGE`. If Gate 2 fails: `FAIL_PLACEBO_CALIBRATION`. If Gate 3 fails: `FAIL_DETECTION`. If Gate 4 fails: `CONFOUNDED_OR_PLACEBO_FAIL`. No threshold adjustments or dropped clusters after scoring.

## Pre-registered secondary analyses (no vote on primary verdict)

1. **Cross-dataset transfer (6 directed pairs):** Train `H0` and `beta` strictly on study X, score study Y's active exposures and 41-min `baseline` placebo windows.
2. **Exposure-type breakdown:** `SON 05`, `MFAS`, `LFAS`, `LFAS-DS`, `Killer whale sound PB` (S23); `CAS`/`CAS2`, `MPAS`, `HPAS` (S148M 16–17); first vs later sessions and focal vs non-focal (S148M 16–17, S160W).
3. **Buzz-only baseline (`H0_buzz`):** `b1, b2, b3_5` only (no depth kinematics) to check whether depth mediates or sharpens the signal.
4. **Vertical-speed kinematic target (`y_abs_v = |depth_t - depth_{t-1}| / 100`):** Ridge OLS (`lambda = 1.0`) on `(v1, v4, abs_v1, ld, ld2, b1, b2, b3_5)` trained out-of-cluster on pure `baseline`; report two-sided cluster sign-flip `p`, mean residual, RMSE change, and 41-min placebo check.
5. **Received-level dose slope:** Fit one scalar slope `gamma` for standardized dose (`RL` in S23, `SELmax_incr` in S148M 16–17, `SEL_max_incr` in S160W) on top of `logit(p0_t)` within active minutes (out-of-cluster), plus unconditional median low-dose vs high-dose split (directly testing T-478's hypothesis for S160W).
6. **Sensitivities:** Merge `sw16_134a` + `sw16_134b` into one cluster in S148M 16–17; evaluate S23 excluding `sw05_199`; evaluate T-478-style flat 5-min-stratum baseline on the exact same 41-min placebo windows side-by-side with `H0`.
7. **Statistical power and minimum detectable effect size (`MDE80`):**
   - **Planted thinning on real pure `baseline` recordings (zero synthetic dive generator):** Using all baseline-eligible clusters across A+B+C (each tag contributing one 41-min pure `baseline` window, or shorter if its longest contiguous baseline run is `< 46` min and `>= 20` min; capped at 41 min), sample `N in {5, 8, 12, 20, 28}` clusters with replacement (`500` replicates, seed `0`). For each real observed `buzz_t == 1` inside a pseudo-exposure window, retain it with probability `r in {1.00, 0.85, 0.70, 0.55, 0.40, 0.25}` (representing 0%, 15%, 30%, 45%, 60%, 75% buzz suppression), **propagating thinned values into subsequent lag features `b1..b5`**. Score using the fixed out-of-cluster `H0` weights and report detection power (`O/E < 1`, sign-flip `p < 0.05`, bootstrap UB `< 1`, LOCO max `< 1`) with Wilson 95% intervals and linearly interpolated `MDE80`. (`r = 1.00` verifies null FPR.)
   - **Also** run a **single-window-vs-multi-episode** note plus **empirical cluster bootstrap power** on the real active clusters at `N in {5, 8, 10, 12, 15, 20, 28}` (`2,000` draws, seed `0`, if pooled passes).
   - **Also** compute non-propagated `r` thinning as a diagnostic note showing how much autoregressive propagation matters.

## Reproducibility and outputs

- `experiments/continuous-pos-control-archives.sha256`: full 64-character SHA-256 digests of the 4 source archive files.
- `experiments/continuous_pos_control.py`: primary scorer (pure-Python RDX2/RDX3 reader + NumPy, no R or external scripts executed). Includes `--selftest`.
- `experiments/continuous_pos_control_check.py`: independent zero-shared-code verifier written from this plan alone.
- `experiments/continuous-pos-control-rows.tsv`: derived per-episode summary table (aggregate episode counts and model sums only; zero raw audio, zero coordinates, zero minute-level source rows).
- `experiments/continuous-pos-control-placebo.tsv`: derived 41-min placebo stratum summary table and power curve table.
- `experiments/continuous_pos_control_replay_table.py`: stdlib-only offline replay script (<5 s) reproducing every primary, control, placebo, shift, and pooled score directly from the committed TSVs without downloading archives.

## What this cannot show

Controlled naval sonar, killer-whale playbacks, and vessel approaches are loud external stimuli with known effects in published studies. Passing this benchmark validates the **statistical instrument** (coverage, placebo calibration, specificity, and power/MDE) for `whales2human`'s forecasting framework. It is **not** evidence that sperm whales respond to conspecific codas. One-minute bins are coarser than 10 Hz tag kinematics. All three datasets are reused from published literature.
