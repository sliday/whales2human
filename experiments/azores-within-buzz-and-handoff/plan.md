# Frozen Plan · Within-Buzz `25 Hz` Braking & Prey-Echo Handoff Range in Azores Male `sw17_196a` (`S-AZORES-ECHO` / `S744A`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/azores-within-buzz-and-handoff`
**Stage:** Stage 3 (single-whale `N = 1` mechanistic acoustic-kinematic-prey test across `27` dives; dives are correlated clusters within one animal; no population generalization; zero listener claim; no discovery or progress-bar change)
**Status:** Frozen before any outcome scoring.

## Closest prior work, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - [`research/azores-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-buzz-phase-transfer) (`56d06404ec`): on `sw17_196a` (`102`b / `20` multi-buzz dives), `vertical_speed` split `ramp +0.0481` vs `post −0.0802` (`diff = −0.1283 m/s, p = 0.002`), pre-buzz `pre_v` (`[−10, −2] s`) already tilted (`−0.0983, p = 0.041`), and `log_pause` split `plat +0.1440` vs `term −0.3853` (`diff = −0.5293, p = 0.039`).
  - [`research/norway-within-buzz-profile`](https://github.com/sliday/whales2human/tree/research/norway-within-buzz-profile) (`d7897500f3`): across `28` Norwegian males (`3,145`b), strictly within-buzz vertical speed monotonically braked (`vz_pr = −0.0727 m/s`, `vz_tp = −0.0818 m/s`, `p_tag <= 0.001`).
  - `T-1400` ([`theories/current/buzz-tempo-transfer.md`](../../theories/current/buzz-tempo-transfer.md)): tested whole-buzz `log_rate_bin05` with `has_prey_echo` / `log_min_prey_range`, not 3-phase within-buzz braking or prey-handoff mediation of `ramp_up` vs `plateau` vs `terminal`.
- **Shared encounters:** **[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces)** and **[S744A](../../SOURCES.md#s744a-azores-click-trains)** (Tønnesen, Oliveira, Johnson & Madsen 2020, Dryad v1 `tqjq2bvwg` / Zenodo `3981161`, CC0 1.0) — one already studied deployment (`sw17_196a`, `27` dives). Zero new encounters; zero population generalization; zero listener claim.
- **Distinguishing predictions:**
  1. If the vertical slowdown is genuinely an intra-buzz braking transition (as in Norway), then `plateau − ramp_up` `|Δz|/Δt` will be negative **strictly within the same buzz** (`25 Hz` downsampled to `0.40 s`), eliminating across-buzz confounding.
  2. If prey-detection handoff range governs the `ramp_up` phase and explains Iteration 45's vertical-speed split (and `pre_v` tilt), then longer pre-buzz prey two-way travel time (`twtt_last`) will extend `ramp_up` (relative to `post_ramp`) and attenuate the `post_ramp − ramp_up` `vertical_speed` difference when added as a covariate.

## Blinded inventory and SHA-256 checksums (zero outcome correlations seen)

- `sw17_196a_buzz.mat`: `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2`
- `sw17_196a_data.mat`: `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`
- `sw17_196a_dive.mat`: `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`
- `sw17_196a_echo.mat`: `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf`
- **Blinded counts:** `108` buzzes across `26` active dives (Dive 16 has no buzzes; all `108/108` lie within `[dive_start, dive_end]` and hold `len(CLbz) >= 6`). Dives `17, 21, 23` lack `echo.prey` arrays (scalar `NaN`), leaving `105` buzzes in `24` echo-scored dives; **`80/105`** hold a strictly positive pre-buzz raw prey trace ending in `[start − 30, start]` (`twtt_last` in `[0.0120, 0.0797] s`, median `0.0393 s` ≈ `29.5 m`); `72/108` hold positive `handoff_near_30s_dist` (`8` linearly extrapolated negative values in `[−0.014, −0.0005] s`); `77/108` hold positive `bottom_dist`. `diving[d]['pitch_data']` is already in degrees.

## Whole method (all constants fixed before scoring)

### 1. Click-rate 3-phase segmentation (`frac = 0.75` primary; `0.65` / `0.85` in `G4`)

Sort finite `CLbz`, keep strictly increasing (`ici > 0`), require `len(ici) >= 5`; vectorized centered `5-ICI` median (`sliding_window_view` interior, exact edge medians for indices `0, 1, n−2, n−1`), `rate = 1 / med`, `t_mid = 0.5 * (cl[:-1] + cl[1:])`, `thr = frac * percentile(rate, 90)`, `hi = flatnonzero(rate >= thr)`, `ps = t_mid[hi[0]]`, `pe = t_mid[hi[-1]]`, `ramp = ps − cl[0]`, `plat = pe − ps`, `term = cl[-1] − pe`, `post_ramp = cl[-1] − ps`. Phase of timestamp `t`: `ramp` (`t < ps`), `plat` (`ps <= t <= pe`), `term` (`t > pe`).

### 2. Part 1 · Strictly within-buzz `25 Hz` kinematic profiles (zero across-buzz confounding)

For each buzz with valid segmentation (`t0 = cl[0]`, `t1 = cl[-1]`), slice `diving[dive_no − 1]` (`fs = 25 Hz`, `ds0 = dive_start`, `dep = depth_data`, `pit = pitch_data` in degrees) at `i0 = max(0, int(round((t0 − ds0) * fs)))`, `i1 = min(n, int(round((t1 − ds0) * fs)))`.
- Primary resolution `step = 10` samples (`Δt = 0.40 s`, matching Norway's `0.5 s` bin scale): `idx = np.arange(i0, i1, step)`, require `len(idx) >= 3`; `vz = |diff(dep[idx])| / (step / fs)`, `dp = |diff(pit[idx])| / (step / fs)`, interval midpoint `t_iv = ds0 + 0.5 * (idx[:-1] + idx[1:]) / fs`; filter finite `vz` and `dp`.
- Per-buzz paired diffs (requiring `>= 1` interval in each compared phase):
  - **Test 1A (primary):** `vz_pr = mean(vz_plat) − mean(vz_ramp)` and secondary `vz_tp = mean(vz_term) − mean(vz_plat)`.
  - **Test 1B:** `dp_pr = mean(dp_plat) − mean(dp_ramp)` and `dp_tp = mean(dp_term) − mean(dp_plat)`.
- Aggregate by equal-dive mean across qualifying dives (`2,000` dive-bootstrap 95% CI, seed `20261226`, exact `2^N` sign flips if `N <= 16` else `10,000` MC sign flips).

### 3. Part 2 · Prey-handoff range & mediation of Iteration 45's splits (dive-FE OLS)

All dive-FE OLS models require multi-buzz dives (`>= 2` rows per dive) and run `2,000` dive-cluster bootstraps via exact cluster sufficient statistics (`XtX_c`, `Xty_c`, seed `20261226`), z-scoring continuous predictors within each estimation sample (`ddof = 0`).
- Reuse Iteration 45's exact definitions: `pause` (first `CLreg > buzz.end`, require `pause >= 0`), `log_pause = log1p(pause)`, `vertical_speed` (mean `25 Hz` `|diff(dep)| * fs` over `[buzz.start, buzz.end]`), `pre_v` (mean `25 Hz` `|diff(dep)| * fs` over `[buzz.start − 10, buzz.start − 2]`), and `depth = float(b["depth"])`.
- For each buzz in echo-scored dives (`echo[dive_no − 1]['prey']` is non-scalar list/ndarray; handle both object arrays of 2D arrays and single 2D arrays), find all valid traces (`arr.ndim == 2 and arr.shape[0] >= 1 and arr.shape[1] >= 2`) with `start − 30.0 <= arr[-1, 0] <= start` and `arr[-1, 1] > 0`; choose the trace minimizing `start − arr[-1, 0]` and record `twtt_last = float(arr[-1, 1])` (`log_twtt = math.log(twtt_last)`, `has_pre30 = True`).
- **Test 2A (Prey-handoff range → phase durations):** On `has_pre30` buzzes with `ramp > 0`, `post_ramp > 0`, finite `depth`, `pre_v` (multi-buzz dives):
  - `log_ramp ~ α_dive + z_log_twtt + z_depth + z_pre_v` → `β_ramp`
  - `log_post_ramp ~ α_dive + z_log_twtt + z_depth + z_pre_v` → `β_post`
  - `(log_ramp − log_post_ramp) ~ α_dive + z_log_twtt + z_depth + z_pre_v` → `β_diff` (`== β_ramp − β_post`).
- **Test 2B (Prey-handoff mediation of Iteration 45's speed & pause splits):** On `has_pre30` buzzes matching Iteration 45's exact filters (multi-buzz dives):
  - Speed: `vertical_speed ~ α_dive + z_log_ramp + z_log_post_ramp + z_depth + z_log_pause` (`diff = post − ramp`) **base** vs **+ `z_log_twtt`**; compute `attenuation_pct = 100 * (1 − diff_med / diff_base)` when `diff_base != 0`.
  - Pause: on 3-phase subset (`plat > 0`, `term > 0`, `has_pre30`, multi-buzz dives), `log_pause ~ α_dive + z_log_ramp + z_log_plat + z_log_term + z_depth` (`diff = term − plat`) **base** vs **+ `z_log_twtt`**.

### 4. Guards (`G1`–`G4`, no primary vote)

- **`G1`:** Replace `twtt_last` with positive `buzz.handoff_near_30s_dist > 0` in Tests 2A & 2B.
- **`G2`:** Full Iteration 45 sample (restricted to the `24` echo-scored dives) adding binary `has_pre30` (`1/0`), AND `bottom_dist > 0` (`z_log_bottom_dist`) mediation on `vertical_speed` and `log_pause`.
- **`G3`:** Pre-buzz `pre_v` check — dive-FE OLS of `pre_v ~ z_log_twtt + z_depth`, and `pre_v ~ z_log_ramp + z_log_post_ramp + z_depth` before vs after `+ z_log_twtt`.
- **`G4`:** Sensitivity — within-buzz `step = 1` (`0.04 s`) and `step = 25` (`1.0 s`), click-rate cutoffs `0.65` and `0.85`, plus leave-one-dive-out (LODO) ranges for Part 1A `vz_pr`, Part 2A `β_diff`, and Part 2B mediated speed `diff`.

## Frozen verdict rules

- **`VERDICT_WITHIN_BUZZ`:**
  - `WITHIN_BUZZ_BRAKING_TRANSFERRED`: `vz_pr.mean < 0`, `vz_pr.ci95[1] < 0`, `vz_pr.p_dive <= 0.05`.
  - `WITHIN_BUZZ_ACCEL`: `vz_pr.mean > 0`, `vz_pr.ci95[0] > 0`, `vz_pr.p_dive <= 0.05`.
  - `WITHIN_BUZZ_FLAT_OR_UNDERPOWERED`: otherwise.
- **`VERDICT_HANDOFF_RANGE`:**
  - `RANGE_EXTENDS_RAMP`: `β_ramp.est > 0`, `β_ramp.boot_p < 0.05`, `β_diff.est > 0`, `β_diff.boot_p < 0.05`.
  - `RANGE_EXTENDS_BOTH_OR_POST`: `β_post.est > 0`, `β_post.boot_p < 0.05`.
  - `NO_HANDOFF_RANGE_EFFECT`: otherwise.
- **`VERDICT_MEDIATION`:**
  - `SUBSET_UNDERPOWERED_FOR_MEDIATION`: baseline `vertical_speed` `diff.est >= 0` or `diff.boot_p >= 0.05`.
  - `HANDOFF_EXPLAINS_SPEED`: mediated `diff.boot_p >= 0.05` or `attenuation_pct >= 25.0`.
  - `SPEED_INDEPENDENT_OF_HANDOFF`: otherwise.

## Verification and limits

- `test_score.py`: 4 synthetic unit tests covering (1) within-buzz `step = 10` slicing & `vz_pr`/`dp_pr`, (2) raw pre-buzz prey-trace selection & scalar `NaN` dive skip, (3) dive-FE `β_diff == β_ramp − β_post` identity & synthetic mediation recovery, and (4) all 3 frozen verdict rules.
- `check.py` (zero imports from `score.py`): independent recomputation of Part 1A `vz_pr`, Part 1B `dp_pr`, Part 2A `β_ramp` and `β_diff`, and Part 2B mediated `vertical_speed` `diff` and `log_pause` `diff`, asserting agreement to `< 1e-9`.
- **Single-whale limit (`N = 1`):** All `27` dives belong to one mature Azores male (`sw17_196a`). Stage 3 mechanistic check only; no discovery or progress-bar change.
