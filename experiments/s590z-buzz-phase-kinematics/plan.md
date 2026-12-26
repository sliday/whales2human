# Frozen Plan · Which Buzz Phase Drives Swimming Speed: Approach (`ramp_up`) or Capture (`plateau + terminal`)? (`S590Z` Cross-Cohort Transfer)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/s590z-buzz-phase-kinematics`
**Stage:** Stage 3 (within-whale acoustic-biomechanical structure; zero listener claim; crosswalk boundary respected)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - Our sibling branches [`research/s590z-buzz-braking-regimes`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-braking-regimes) (`5c73f5760`) and [`research/buzz-dur-vs-pause-transfer`](https://github.com/sliday/whales2human/tree/research/buzz-dur-vs-pause-transfer) (`a48f439f3`, `OPPOSING_EFFECTS_CONFIRMED`) showed across **both** `DSWP 2014–2018` (`20` individuals) and `CETI 2024` (`9`–`10` units, zero tuning) that longer **`buzz_duration_s`** goes with **faster** swimming (`+0.092 m/s, 19/19` DSWP; `+0.263 m/s, 8/9` CETI) and higher roll rate, whereas longer **`post_buzz_pause_s`** goes with **slower** swimming (`−0.064 m/s, 18/20` DSWP; `−0.221 m/s, 8/9` CETI).
  - Neither study tested **which phase inside the buzz** creates the speed/roll link. Open PRs `#3527` / `#3529` compare *buzz vs RC train* on `S299R` — completely disjoint from within-buzz phase decomposition on `S590Z`.
- **Shared encounters & license boundary:** Uses **[S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes)** (Zaffina et al. 2026, release `8ae26d84773c1748a65d23e0a3a6799161f6f79e`, CC BY 4.0): `DSWP 2014–2018` (`buzz_events.csv`) and `CETI 2024` (`ceti2024_buzz_features.csv`). **Does NOT attempt to deanonymize `D001..` deployment IDs.** Zero listener claim.
- **Distinguishing predictions (`diff = β(z_log_post_ramp) − β(z_log_ramp)` on `speed_3d`, controlling for depth and `post_buzz_pause_s`):**
  - **`POST_RAMP_CHASE_TRANSFERRED`:** prolonged **`post_ramp`** (`plateau + terminal`) drives faster swimming more strongly than `ramp_up` (`diff > 0`, 95% cluster-CI `> 0`) in **both** `DSWP 2014–2018` and `CETI 2024`.
  - **`RAMP_UP_APPROACH_TRANSFERRED`:** prolonged **`ramp_up`** (initial approach/lock phase) drives faster swimming more strongly than `post_ramp` (`diff < 0`, 95% cluster-CI `< 0`) in **both** cohorts.
  - **`DSWP_ONLY_OR_OPPOSITE`:** `diff` 95% CI excludes `0` in DSWP, fails to transfer in the same direction with CI excluding `0` in `CETI 2024`.
  - **`SHARED_OR_MIXED`:** otherwise (both phases contribute comparably, or DSWP CI includes `0`).

## Blinded inventory and SHA-256 checksums (zero outcome correlations seen)

- `buzz_events.csv`: SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a`.
- `ceti2024_buzz_features.csv`: SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27`.
- `trajectory_index.csv`: SHA-256 `441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6` (recorded for provenance; not required for tabular scoring).
- **`DSWP 2014–2018` complete rows:** `3,452` of `3,686` buzzes (`20` individuals, `226` dives).
  - `ramp_up_duration_s`: median `1.90 s`, IQR `[1.15, 3.15]`, max `31.70 s`.
  - `plateau_duration_s`: median `2.10 s`, IQR `[1.70, 2.65]`, max `25.45 s`.
  - `terminal_duration_s`: median `0.56 s`, IQR `[0.41, 0.74]`, max `28.02 s`.
  - `post_ramp = buzz_duration_s − ramp_up_duration_s == plateau + terminal` (max abs diff `7.1e-15`): median `2.70 s`.
  - `corr(ramp_up, post_ramp) = 0.274`; `corr(plateau, terminal) = 0.098`.
  - `comeback_buzz == True`: `113` events.
- **`CETI 2024` complete rows (`has_kinematics == True`):** `227` of `336` buzzes (`10` units, `19` dives).
  - `ramp_up_duration_s`: median `2.25 s`, IQR `[1.45, 3.67]`, max `12.15 s`.
  - `post_ramp = buzz_duration_s − ramp_up_duration_s`: median `2.74 s`, min `1.14 s`.
  - `corr(ramp_up, post_ramp) = 0.327`.

## Whole method (fixed before scoring)

### 1. Eligibility & transformations

- Retain rows with finite required fields, `ramp_up_duration_s > 0`, `post_ramp > 0`, `post_buzz_pause_s >= 0` (and in DSWP `plateau_duration_s > 0`, `terminal_duration_s > 0`). Report exact dropped-row counts.
- Define `log_ramp = log(ramp_up_duration_s)`, `log_post_ramp = log(post_ramp)`, `log_pause = log1p(post_buzz_pause_s)`, and in DSWP `log_plateau = log(plateau_duration_s)`, `log_terminal = log(terminal_duration_s)`.
- Standardize predictors (`z_log_*`, `depth_z`) within each cohort to population mean `0`, SD `1` (`ddof = 0`), so `β(z_log_post_ramp)` and `β(z_log_ramp)` are directly comparable per 1-SD log-duration shift.

### 2. Primary cross-cohort 2-phase fixed-effects OLS

For each cohort (`DSWP`: demeaned within `individual_id`; `CETI 2024`: demeaned within `unit_id`; exact Frisch-Waugh-Lovell fixed effects):
- `y_{i,b} = α_i + β_ramp * z_log_ramp + β_post_ramp * z_log_post_ramp + β_depth * depth_z + β_pause * z_log_pause + ε_{i,b}`
- Primary outcomes: **`speed_3d`** (`avg_speed_3d_m_s` / `speed_3d_mps`) and **`vertical_speed`** (`avg_vertical_speed_m_s` / `vertical_speed_mps`).
- Secondary outcomes: **`roll_speed_deg_s`** (`avg_roll_speed_deg_s` in DSWP; `roll_speed_radps * 180/π` in CETI — noting ~`10×` absolute scale difference across archives) and **`log1p(post_buzz_pause_s)`** (predicted by `z_log_ramp`, `z_log_post_ramp`, `depth_z`).
- Contrast: **`diff_post_minus_ramp = β_post_ramp − β_ramp`**.
- Uncertainty: **cluster bootstrap** (`2,000` resamples of whole `individual_id` / `unit_id` with replacement, seed `20261226`, linear 2.5/97.5% quantiles, two-sided bootstrap `p`).

### 3. Guards (no primary vote)

- **`G1` (DSWP 3-phase decomposition):** replace `z_log_post_ramp` with **`z_log_plateau`** and **`z_log_terminal`** (controlling for `depth_z` and `z_log_pause`) on `speed_3d`, `vertical_speed`, `roll_speed_deg_s`, and `log1p(post_buzz_pause_s)`.
- **`G2` (raw seconds):** rerun the 2-phase FE model using unlogged `(ramp_up_duration_s, post_ramp)` in seconds.
- **`G3` (unadjusted & dive-FE):** rerun 2-phase FE (a) dropping `depth_z` and `z_log_pause`, and (b) demeaning within **`dive_id`** instead of `individual_id`/`unit_id`.
- **`G4` (DSWP behavioral events):** paired within-individual contrasts for (a) `comeback_buzz == True` vs `False`, and (b) vertical reversal (`vertical_direction_before != vertical_direction_after`) vs no reversal across `ramp_up`, `plateau`, and `terminal` durations (exact/MC sign-flip `p`).
- **`G5` (kinematic robustness & leave-one-cluster-out):** rerun DSWP with `pitch_adaptive_speed_3d_m_s`; compute leave-one-individual-out (DSWP) and leave-one-unit-out (CETI) range of `diff_post_minus_ramp` on `speed_3d`. Also report CETI `pre_buzz_vertical_speed_mps` vs `vertical_speed_mps` and DSWP `pre_buzz` vs `post_buzz_vertical_velocity_m_s`.

## Frozen decision rules (applied to `speed_3d` `diff_post_minus_ramp`)

- **`POST_RAMP_CHASE_TRANSFERRED`:** `diff > 0` AND 95% cluster-CI `> 0` in **both** DSWP and CETI 2024.
- **`RAMP_UP_APPROACH_TRANSFERRED`:** `diff < 0` AND 95% cluster-CI `< 0` in **both** DSWP and CETI 2024.
- **`DSWP_ONLY_OR_OPPOSITE`:** 95% cluster-CI excludes `0` in DSWP, fails to match sign with CI excluding `0` in CETI 2024.
- **`SHARED_OR_MIXED`:** otherwise.

## Verification and limits

- `test_score.py`: unit tests verifying (1) exact `post_ramp == plateau + terminal`, (2) exact cluster-FE OLS recovery on planted `post_ramp`-only vs `ramp_up`-only synthetic data, (3) `z`-standardization (`mean=0, sd=1`), and (4) `G4` paired comeback contrast.
- `check.py` (zero imports from `score.py`): independent recomputation of DSWP and CETI 2-phase FE `(β_ramp, β_post_ramp, diff_post_minus_ramp)` on `speed_3d` and DSWP 3-phase FE `(β_ramp, β_plateau, β_terminal)` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 acoustic-biomechanical structure only; zero listener claim; `D001..` never deanonymized).
