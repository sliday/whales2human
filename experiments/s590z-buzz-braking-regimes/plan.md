# Frozen Plan · Do Short- vs. Long-Gap Dominica Feeding Buzzes Explain `LONG_LESS_GLIDE` (`S590Z`)?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/s590z-buzz-braking-regimes`
**Stage:** Stage 3 (within-whale foraging kinematics; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - Sibling branch [`research/pause-phase-and-duration`](https://github.com/sliday/whales2human/tree/research/pause-phase-and-duration) (`833997fd2`) found **`LONG_LESS_GLIDE`** on `23` Dominica `S06` tags (`370` short `(5.0, 8.0] s` vs `375` long `> 8.0 s` transit pauses: `ODBA` plunged `−54%` on short vs `−18%` on long; paired `long − short = +0.5752, p = 0.0001`).
  - Sibling branch [`research/global-pause-duration-regimes`](https://github.com/sliday/whales2human/tree/research/global-pause-duration-regimes) (`3199d0505`) showed on `37` Norwegian `S2648R` tags that **short `(5.0, 8.0] s` transit pauses contain nearly double the feeding `BUZZ` fraction** (`36.56%` vs `20.24%` on long `> 8.0 s`, `p = 0.0005`).
  - Related `S590Z` work: [T-590](../../theories/current/tempo-pause.md) (`#590`) predicted `post_buzz_pause_s` from `median_click_rate_hz`; [T-2660](../../theories/current/last-tactic.md) (`#2660`) tested `Type B` at the end of a dive. Neither tested whether **short-gap vs long-gap feeding buzzes differ in vertical braking (`|v_post| − |v_pre|`) or 3D swimming/roll kinematics**.
- **Shared encounters & crosswalk boundary:** Uses [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes) (Zaffina et al. 2026, CC BY 4.0, pinned commit `8ae26d84773c1748a65d23e0a3a6799161f6f79e`): DSWP `2014–2018` `buzz_events.csv` + `trajectory_index.csv` (likely overlapping `S06` deployments in anonymized form — we strictly respect the restricted crosswalk boundary and **do NOT attempt to deanonymize `D001..` to `S06` tags**) and out-of-time `2024` Project CETI `ceti2024/buzz_features.csv`. Zero listener claim.
- **Distinguishing predictions:**
  - **`BUZZ_SHORT_BRAKES_MORE`:** short-gap buzzes (`5.0 < total_gap <= 8.0 s`) brake/slow *more* sharply than long-gap buzzes (`> 8.0 s`): `d_braking = delta_v_abs(long) − delta_v_abs(short) >= +0.08 m/s` (`p <= 0.01`) AND `d_speed3d >= +0.08 m/s` (`p <= 0.01`), surviving `100 m` depth matching (`p <= 0.05`). This would support feeding-buzz braking as a direct contributor to `S06`'s `−54%` short-pause `ODBA` drop.
  - **`BUZZ_LONG_BRAKES_MORE`:** long-gap buzzes brake *more* sharply (`d_braking <= −0.08 m/s, p <= 0.01`, or `d_speed3d <= −0.08 m/s, p <= 0.01` with `d_braking <= 0`).
  - **`BUZZ_REGIME_FLAT_OR_MIXED`:** otherwise (no consistent braking/speed asymmetry favoring short-gap braking; rules out buzz-length braking asymmetry as the main driver of `LONG_LESS_GLIDE`).

## Blinded inventory and SHA-256 checksums (zero kinematic outcomes seen)

- `data/dswp/buzz_events.csv`: SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a` (`3,686` rows, `34` deployments, `20` individuals, `243` dives).
- `data/dswp/trajectory_index.csv`: SHA-256 `441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6`.
- `data/ceti2024/buzz_features.csv`: SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27`.
- Blinded counts by detector-visible regular-click gap **`total_gap = buzz_duration_s + post_buzz_pause_s`**:
  - **DSWP `2014–2018`:** `3,453` rows with finite `buzz_duration_s`, `post_buzz_pause_s`, `avg_depth_m`, and `max_depth_m` (`20` individuals); **`1,086` short `(5.0, 8.0] s`**, **`1,991` long `> 8.0 s`** (transit `avg_depth_m <= 0.75 * max_depth_m`: **`144` short**, **`325` long** across `18` individuals).
  - **CETI `2024`:** `216` rows with finite `buzz_duration_s`, `post_buzz_pause_s`, `depth_mean_m`, `depth_max_dive_m` (`9` unit IDs); **`63` short `(5.0, 8.0] s`**, **`136` long `> 8.0 s`** (transit: **`12` short**, **`21` long** across `6` units).

## Whole method (fixed before scoring)

### 1. Partition and metrics

For every row with finite `buzz_duration_s`, `post_buzz_pause_s`, depth, and `max_depth_m`:
- **`total_gap = buzz_duration_s + post_buzz_pause_s`**.
- Partition into **`short`: `5.0 < total_gap <= 8.0 s`** and **`long`: `total_gap > 8.0 s`**.
- **DSWP `2014–2018` metrics (per row, requiring finite values for that metric):**
  - `braking` = `|post_buzz_vertical_velocity_m_s| − |pre_buzz_vertical_velocity_m_s|` (m/s; negative = vertical braking across the buzz).
  - `speed3d` = `avg_speed_3d_m_s` (m/s).
  - `vspeed` = `avg_vertical_speed_m_s` (m/s).
  - `roll_deg` = `avg_roll_speed_deg_s` (deg/s).
  - `dir_flip` = `1.0` if `vertical_direction_before != vertical_direction_after` else `0.0` (both non-empty/finite).
  - `depth` = `avg_depth_m` (m).
- **CETI `2024` shared metrics (lacks `post_buzz_vertical_velocity_m_s`):**
  - `speed3d` = `speed_3d_mps`, `vspeed` = `vertical_speed_mps`, `roll_deg` = `roll_speed_radps * (180.0 / pi)`, `dir_flip` = `vertical_direction_before != vertical_direction_after`, `depth` = `depth_mean_m`.

Within each individual (`individual_id` in DSWP; `unit_id` in CETI) holding at least `1` short AND `1` long event, compute the paired contrast **`d_<metric> = mean_long − mean_short`**, then take the equal-individual (or equal-unit) mean across all paired IDs. Also report overall DSWP `braking` (short and long separately) to quantify how much buzzes brake in absolute m/s.

### 2. Guards (no primary vote except `G2` depth-matching requirement)

- **`G1` (depth zone):** transit (`avg_depth_m <= 0.75 * max_depth_m`, `max_depth_m >= 200 m`) vs bottom (`avg_depth_m > 0.75 * max_depth_m`).
- **`G2` (`100 m` depth-stratum matched):** within each individual, bin by `floor(depth / 100.0)`, keep strata holding `>= 2` short AND `>= 2` long events, compute `mean_long − mean_short` weighted by `min(n_s, n_l)` for `braking`, `speed3d`, and `dir_flip`.
- **`G3` (decompose `buzz_duration_s` vs `post_buzz_pause_s` on DSWP):**
  - `long_buzz − short_buzz`: `buzz_duration_s > 5.0 s` vs `<= 5.0 s`.
  - `long_pause − short_pause`: `post_buzz_pause_s > 3.0 s` vs `<= 3.0 s`.
- **`G4` (deployment-clustered):** DSWP paired `long − short` across `deployment_id` (`<= 34` deployments).

### 3. Inference (seed `20261226`)

Two-sided sign-flip `p` (`10,000` MC flips, exact `2^N` when `N <= 16`) and 95% bootstrap CI (`2,000` resamples, linear quantiles).

## Frozen decision rules

### Primary verdict (DSWP `2014–2018`, `20` individuals)
- **`BUZZ_SHORT_BRAKES_MORE`:** `d_braking >= +0.08` (`p <= 0.01`) AND `d_speed3d >= +0.08` (`p <= 0.01`), AND both depth-matched `G2` `dm_braking > 0` (`p <= 0.05`) and `dm_speed3d > 0` (`p <= 0.05`).
- **`BUZZ_LONG_BRAKES_MORE`:** `d_braking <= -0.08` (`p <= 0.01`) OR (`d_speed3d <= -0.08` AND `p <= 0.01` AND `d_braking <= 0.0`).
- **`BUZZ_REGIME_FLAT_OR_MIXED`:** otherwise.

### Out-of-time CETI `2024` transfer check (`9` units, shared metrics `d_speed3d`, `d_vspeed`, `d_roll_deg`, `d_dir_flip`, `d_depth`)
- **`TRANSFERRED`:** every shared metric with `p <= 0.05` on DSWP has the same sign on CETI (with at least `1` passing `p <= 0.05` on CETI and `>= 3/4` overall sign agreement on non-depth metrics).
- **`DIVERGED_OR_UNDERPOWERED`:** otherwise.

## Verification and limits

- `test_score.py`: verifies `total_gap` split, `braking = |v_post| - |v_pre|`, `roll_speed_radps -> deg/s`, `dir_flip`, `G2` depth-matching confound removal, and `G1` transit/bottom partition.
- `check.py` (zero imports from `score.py`): independent recomputation of DSWP primary (`d_braking`, `d_speed3d`, `d_vspeed`, `d_roll_deg`, `d_dir_flip`, `d_depth`) and CETI (`d_speed3d`, `d_roll_deg`, `d_depth`) to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 foraging kinematics only; zero listener claim).
