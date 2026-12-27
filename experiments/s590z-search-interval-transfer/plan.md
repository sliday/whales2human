# Pre-registered Plan — Dominica `S590Z` Cross-Ocean Test of Norway `S101B` `ramp → pause` & `terminal → post-pause search` Asymmetry

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/s590z-search-interval-transfer` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct cross-ocean confrontation of two new Norway `S101B` findings from [`research/norway-s101b-ltab-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s101b-ltab-subphases) (`ramp_s` extends positive post-buzz silence `+0.1458`, `term_s` sharply shortens post-pause search wait `-0.9624`, and pseudo-dive FE flips `dur→dur` from `+0.1212` to `-0.1423`) on **Dominica `S590Z`** (`20` whales, `243` **true** dives; **zero shared encounters** with Norway `S101B`). Prior `S590Z` analyses on this contributor's branches ([`research/s590z-terminal-pause-and-comeback`](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback), [`research/s590z-buzz-phase-carryover`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-carryover)) examined `post_buzz_pause_s`, `time_to_next_buzz_s`, `turn_around`, and `comeback_buzz`, **never** the separated post-pause search interval `next_search_s = (buzz_start_{k+1} - buzz_end_k) - post_buzz_pause_s` or total `z_log_dur_k → z_log_dur_{k+1}` under true `dive` FE.

## 1. Hypotheses & Rivals

| Test | Norway `S101B` Benchmark (Iter 66) | Rival / Failure Condition |
| --- | --- | --- |
| **R1 (`log1p_term → log_next_search`):** Does longer `terminal_duration_s` shorten the post-pause search interval `next_search_s`? | `log1p_term → log_next_ibi = -0.9624 [-1.2355, -0.6879]` (`log_ttnb = -0.7956`) | Norway's `ltab` threshold artifact or population-specific foraging mode; `S590Z` slope is `>= 0` or CI spans `0`. |
| **R2 (`log1p_ramp → log_pause`):** Does longer `ramp_up_duration_s` extend `log(post_buzz_pause_s)`? | `log1p_ramp → log_pause_pos = +0.1458 [+0.0868, +0.2224]` | `S590Z` slope is `<= 0` or vanishes under true `dive` FE. |
| **R3 (Phase separation on `log_pause`, `log_next_search`, `log_ttnb`):** Do `ramp`, `plateau`, and `terminal` split pause vs search asymmetrically under true `dive` FE? | `ramp` extends pause; `term` shortens search; `depth_m → log_next_ibi = -0.000861` | All three phases share the same sign/magnitude, or `plateau` dominates both outcomes. |
| **R4 (True-dive FE carryover reversal):** Does `z_log_dur_k → z_log_dur_{k+1}` flip from positive (`ind` FE) to negative (true `dive` FE), mirroring Norway's pseudo-dive FE? | `ind` FE `+0.1212 → dive` FE `-0.1423 [-0.2885, -0.0098]` | Positive buzz-to-buzz carryover persists strictly `> 0` under true `dive` FE. |

**Hard boundaries:** Never deanonymize `S590Z` `D001..` deployment IDs (use only `individual_id` and `dive_id`). Single-whale kinematics only; zero listener claim; no discovery table or progress-bar change.

## 2. Data Source, Checksum & Schema Verification (Zero Outcomes Examined)

- **Source:** [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina et al. (2026), CC BY 4.0, `buzz_events.csv`, SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a`.
- **Verified pre-scoring schema facts:**
  - `3,686` buzz rows across `20` individuals (`individual_id`), `34` deployments (never deanonymized), and `243` true dives (`dive_id`).
  - Exact additive phase identity: `ramp_up_duration_s + plateau_duration_s + terminal_duration_s == buzz_duration_s` (`med |diff| = 0.000e+00`, `max = 7.105e-15`).
  - Zero empty/zero phase or pause values: `n_zero_ramp = 0`, `n_zero_term = 0`, `n_zero_pause = 0`, `n_na_pause = 36`.
  - Within-dive consecutive pairs (`sorted by buzz_start_s`): `3,443` pairs with finite `post_buzz_pause_s`; **`3,443 / 3,443` have strictly positive `next_search_s = (buzz_start_s[k+1] - buzz_end_s[k]) - post_buzz_pause_s[k]`** (`min = 5.05 s, med = 92.26 s, p90 = 211.7 s, max = 720.0 s`; `7` pairs have `ttnb > 600 s`).
  - Covariate missingness across `3,686` rows: `avg_depth_m` (`0`), `max_click_rate_hz` (`0`), `median_click_rate_hz` (`1`), `avg_roll_speed_deg_s` (`66`), `avg_speed_3d_m_s` (`198`), `pre_buzz_vertical_velocity_m_s` (`0`).

## 3. Eligibility, Transformations & Estimation (Frozen)

### Primary sample (`MAIN`)
For each consecutive pair `(k, k+1)` within the same `dive_id` (sorted by `buzz_start_s`):
1. Require finite `ramp_up_duration_s > 0`, `plateau_duration_s > 0`, `terminal_duration_s > 0`, `buzz_duration_s > 0`, `post_buzz_pause_s > 0`, `avg_depth_m`, `median_click_rate_hz > 0`, `max_click_rate_hz > 0`, and strictly positive `next_search_s = ttnb - post_buzz_pause_s > 0` where `ttnb = buzz_start_s[k+1] - buzz_end_s[k]`.
2. **Note:** Primary sample keeps `avg_speed_3d_m_s` / `avg_roll_speed_deg_s` out to maximize coverage (`~3,442` pairs across all `20` whales); sensitivity `S_KIN_FULL` adds all three movement covariates (`avg_speed_3d_m_s`, `log1p(avg_roll_speed_deg_s)`, `|pre_buzz_vertical_velocity_m_s|`).
3. **Transformations:**
   - Outcomes: `log_pause = log(post_buzz_pause_s)`, `log_next_search = log(next_search_s)`, `log_ttnb = log(ttnb)`.
   - Predictors (primary `P_COLS`): `[log1p_ramp, log1p_plat, log1p_term, depth_m, log_mrate, log_xrate]`, where `log1p_* = log1p(*_s)`, `depth_m = avg_depth_m`, `log_mrate = log(median_click_rate_hz)`, `log_xrate = log(max_click_rate_hz)`.
4. **R4 carryover sample:** Intra-dive pairs belonging to `dive_id`s with `>= 2` eligible pairs (so `ind` FE and true `dive` FE run on the **exact same sample**). Standardize `log_dur`, `log1p_ramp`, `log1p_plat`, `log1p_term` (both `k` and `k+1`, `ddof=0`) across the `R4` sample before demeaning.
5. **Weighting & uncertainty:** Equal weight per individual (`w_i = 1 / n_ind`), demeaned within `individual_id` (`ind` FE) or `dive_id` (`dive` FE). `2,000`-draw individual-cluster bootstrap (NumPy `default_rng(20261227)`) + exact leave-one-individual-out (`LOIO`, `20` folds) min/max.

## 4. Frozen Verdict Rules

- **R1 (`log1p_term → log_next_search`):**
  - `TERM_SHORTENS_SEARCH_REPLICATED`: both `ind`-FE and `dive`-FE 95% CI upper `< 0` AND `dive`-FE `LOIO_max < 0`.
  - `TERM_SHORTENS_SEARCH_IND_ONLY`: `ind`-FE 95% CI upper `< 0` and `dive`-FE CI spans `0` (or `>= 0`).
  - `TERM_SEARCH_NULL_OR_REVERSED`: otherwise.
- **R2 (`log1p_ramp → log_pause`):**
  - `RAMP_EXTENDS_PAUSE_REPLICATED`: both `ind`-FE and `dive`-FE 95% CI lower `> 0` AND `dive`-FE `LOIO_min > 0`.
  - `RAMP_EXTENDS_PAUSE_IND_ONLY`: `ind`-FE 95% CI lower `> 0` and `dive`-FE CI spans `0` (or `<= 0`).
  - `RAMP_PAUSE_NULL_OR_REVERSED`: otherwise.
- **R3 (True `dive`-FE phase pattern on `log_next_search`):**
  - `PLAT_EXTENDS_TERM_SHORTENS`: `log1p_plat` 95% CI lower `> 0` AND `log1p_term` 95% CI upper `< 0`.
  - `TERM_ONLY_SHORTENS_SEARCH`: `log1p_term` 95% CI upper `< 0` AND `log1p_plat` CI spans `0`.
  - `SEARCH_PHASES_MIXED`: otherwise.
- **R4 (`z_log_dur_k → z_log_dur_{k+1}`, `ind` FE vs true `dive` FE):**
  - `TRUE_DIVE_FE_REVERSAL`: `ind`-FE point estimate `> 0` AND `dive`-FE 95% CI upper `< 0`.
  - `TRUE_DIVE_FE_VANISHES`: `ind`-FE 95% CI lower `> 0` AND `dive`-FE CI spans `0`.
  - `TRUE_DIVE_FE_SURVIVES`: `dive`-FE 95% CI lower `> 0` AND `dive`-FE `LOIO_min > 0`.
  - `TRUE_DIVE_FE_NULL`: otherwise.

## 5. Pre-registered Sensitivities

- `S_NO_COMB`: exclude `comeback_buzz == True`.
- `S_CAP_600`: restrict to `ttnb <= 600.0 s` (matching Norway `S101B` horizon).
- `S_KIN_FULL`: add `avg_speed_3d_m_s`, `log1p(avg_roll_speed_deg_s)`, `|pre_buzz_vertical_velocity_m_s|` (complete cases).
- `S_NO_RATES`: drop `log_mrate` and `log_xrate`.
- `S_UNWEIGHTED`: unweighted OLS within `ind` / `dive` FE.
- `S_DIVE_EQ`: equal weight per `dive_id`.

## 6. Independent Verification

- `test_score.py`: 4 synthetic unit tests (exact `next_search_s` accounting; `R1` negative `term → search` recovery; `R2` positive `ramp → pause` recovery; `R4` true-dive FE reversal detection).
- `check.py`: zero-import verifier reading `buzz_events.csv` directly and checking `10` headline quantities via `numpy.linalg.lstsq` to `MAX ABS DIFF < 1e-12`.
