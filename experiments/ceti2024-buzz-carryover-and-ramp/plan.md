# Pre-registered Plan — Project CETI 2024 Out-of-Decade Carryover Collapse, Ramp Compartment & 3-D Path Decomposition (`S590Z`)

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/ceti2024-buzz-carryover-and-ramp` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct out-of-decade test of our three-ocean buzz-timing laws using the **independent 2024 Project CETI Dominica cohort** (`ceti2024_buzz_features.csv`, **`0/336`** overlap with 2014–2018 DSWP `buzz_events.csv`). Extends:
  - [`research/norway-s243c-click-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s243c-click-subphases) (Norway: `log1p_ramp → log_pause = +0.1192`; `depth_m → log_next_ibi = -0.000691`; carryover `+0.1908 → -0.1432` under pseudo-dive FE).
  - [`research/s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (Dominica 2014–18: `log1p_ramp → log_next_search = -0.1335 [-0.2401, -0.0495]`, `log_pause = +0.0365`; `depth_m → log_next_search = -0.001162`; carryover `+0.0325 → -0.0449` under true `dive` FE).
  - [`research/azores-sw17-196a-click-subphases`](https://github.com/sliday/whales2human/tree/research/azores-sw17-196a-click-subphases) (Azores `sw17_196a`, `N = 1`: `depth_m → log_next_search = -0.000813`; carryover `+0.2388 → -0.1676` under `dive` FE).
  - Differs from [`T-1939`](../../theories/current/next-buzz.md) (`@aklto`, `median_click_rate_hz → total wait`), [`T-600` follow-up](../../theories/failed/ramp-direction.md) (`@SeiOkami`, `ramp → vertical direction flip`), and [`T-1176`](../../theories/failed/last-buzz.md) (`@aklto`, last buzz of dive) by testing (1) **within-dive FE duration-carryover collapse**, (2) **`ramp` split between `log_pause` vs `log_next_search`**, (3) **`depth_mean_m → log_next_search`**, and (4) **3-D `path_to_next_buzz_m` vs implied swim-speed decomposition**.

## 1. Discriminating Hypotheses

| Test | Prediction | Rival / Failure |
| --- | --- | --- |
| **C1 (`CARRYOVER_COLLAPSE`, `ok_all` `n = 312`, `12` units, `23` dives):** Compare `z_log_dur_k → z_log_dur_{k+1}` under `pooled` OLS vs `unit` FE vs **within-`dive_id` FE** (controls `[log_mrate, log_xrate]`; sensitivity `+ depth_mean_m` on `ok_kin`). | Within-dive FE shifts carryover strictly below `pooled` (`Δ < 0`) and `β_dive_fe < 0` (`CARRYOVER_COLLAPSES_4FOR4` if 95% unit CI upper `< 0`; `CARRYOVER_SHIFTS_NEG_CI_SPANS0` if `< 0` with CI spanning `0`). | `β_dive_fe >= 0` or `>= β_pooled` (`CARRYOVER_PERSISTS_OR_MIXED`). |
| **C2 (`RAMP_COMPARTMENT`, `ok_kin` `n = 212`, `9` units, `18` dives):** Fit `X_KIN = [log1p_ramp, log1p_post_ramp, depth_mean_m, log_mrate, log_xrate]` on `log_next_search` and `log_pause` (**`dive` FE primary**; `unit` FE sensitivity). | Dominica 2014–18 match: `log1p_ramp → log_next_search` CI upper `< 0` (`RAMP_DOMINICA_REPLICATED`). | Norway-like `ramp→pause` CI lower `> 0` (`RAMP_NORWAY_LIKE`); both non-zero opposite (`RAMP_BOTH_MIXED`); else `RAMP_NULL`. |
| **C3 (`DEPTH_GRADIENT`, `ok_kin` `n = 212`, `9` units, `18` dives):** `depth_mean_m → log_next_search` (**`dive` FE primary**). | CI upper `< 0` (`DEPTH_SHORTENS_4FOR4`, matching Dominica 2014–18, Norway, and Azores). | CI lower `> 0` (`DEPTH_LENGTHENS`); else `DEPTH_NULL`. |
| **C4 (`PATH_VS_SPEED`, descriptive, `ok_path` `n = 137`, `5` units, `12` dives):** Compare `log_path`, `log_next_search`, and `log_implied_speed = log_path - log_next_search` on `X_KIN` (`unit` FE & `dive` FE). | Distinguishes whether depth/ramp compress wait via shorter 3-D travel distance vs faster travel speed. | Descriptive only (underpowered at `5` units). |

**Hard boundaries:** Never load `.RData` or run external scripts. Never deanonymize deployment/unit IDs. Note **`ceti2024_buzz_features.csv` does NOT release separate `terminal_duration_s`**, so `post_ramp_s = buzz_duration_s - ramp_up_duration_s` pools plateau + terminal (`post_ramp_s >= 0` verified on `312/312` rows). Single-whale foraging kinematics only; zero listener/communication claim; no discovery-table or progress-bar edit.

## 2. Pinned Data Source (Zero Outcomes Examined)

- [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina et al. (2026), v1.0.0 (`8ae26d8`), CC BY 4.0, Dominica Sperm Whale Project & Project CETI:
  - `ceti2024_buzz_features.csv` — SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27` (`336` rows, `13` units, `24` dives, `0/336` exact `(n_clicks, round4 buzz_duration_s)` overlap with `dswp/buzz_events.csv`).
- Non-outcome structural counts verified before freezing:
  - **`ok_all`:** **`312` consecutive `order+1` pairs** (`12` units, `23` dives; all `23` dives have `>= 2` pairs; `24` last-in-dive rows excluded; `0` rows have `ttnb > 600 s`; `0` rows have `post_ramp_s < 0`).
  - **`ok_kin`:** **`212` pairs** (`9` units: `U001, U004, U005, U008, U009, U010, U011, U012, U013`; `18` dives; every unit/dive `>= 2` pairs; `depth_mean_m` `414.7–949.9 m`; note `U010` `50` + `U011` `62` = `52.8%` of rows -> equal weight per `unit_id` essential).
  - **`ok_path`:** **`137` pairs** (`5` units: `U009–U013`; `12` dives).

## 3. Exact Definitions, Weighting & Inference

- `next_search_s = time_to_next_buzz_s - post_buzz_pause_s` (strictly `> 0` on all `312/312` pairs; note per [`T-1939`](../../theories/current/next-buzz.md) we read `time_to_next_buzz_s` as end-to-start so `ttnb = pause + next_search`; we include a `S_START_TO_START` sensitivity subtracting `buzz_duration_s` and requiring `> 0`!).
- `post_ramp_s = buzz_duration_s - ramp_up_duration_s`.
- Predictors: `log1p_ramp = log1p(ramp_up_duration_s)`, `log1p_post_ramp = log1p(post_ramp_s)`, `depth_mean_m`, `log_mrate = log(median_click_rate_hz)`, `log_xrate = log(max_click_rate_hz)`.
- Carryover: `z_log_dur_k` and `z_log_dur_next` standardized across the `312` `ok_all` consecutive `order+1` pairs.
- **Weighting:** Equal weight per **`unit_id`** (`w = 1 / n_pairs_in_unit`, matching `S590Z` `ind_eq`!).
- **Uncertainty:** `2,000`-draw **`unit_id`-cluster bootstrap** (seed `20261227`; keeping duplicate drawn units as distinct synthetic FE groups when `use_fe=True` — for `dive` FE we keep each drawn `(draw_idx, dive_id)` as a distinct FE group!) plus leave-one-unit-out (`LOUO`).

## 4. Sensitivities

- `CARRYOVER_BIV`: `z_log_dur_k → z_log_dur_{k+1}` with zero controls (`pooled`, `unit` FE, `dive` FE on `ok_all` `n = 312`).
- `CARRYOVER_KIN_DEPTH`: add `depth_mean_m` on `ok_kin` (`n = 212`).
- `C2/C3` `unit` FE (`UNIT_FE`), `S_UNWEIGHTED`, `S_DIVE_EQ`, `S_MOVE_CTRL` (`+ speed_3d_mps, vertical_speed_mps, roll_speed_radps`), `S_ALL_NO_DEPTH` (`[log1p_ramp, log1p_post_ramp, log_mrate, log_xrate]` on all `312` pairs, `12` units, `23` dives!), and `S_START_TO_START` (`next_search_s = time_to_next_buzz_s - buzz_duration_s - post_buzz_pause_s > 0`, addressing `T-1939`'s definition note!).

## 5. Verification

- `test_score.py`: 4 synthetic unit tests (exact `next_search_s` & `post_ramp_s` identity; `C1` `CARRYOVER_COLLAPSES_4FOR4` verdict; `C2` `RAMP_DOMINICA_REPLICATED` & `C3` `DEPTH_SHORTENS_4FOR4` verdicts; `S_START_TO_START` exclusion of negative search intervals).
- `check.py`: zero-import verifier reading `ceti2024_buzz_features.csv` directly (SHA-256 verified) and checking `10` headline quantities to `MAX ABS DIFF < 1e-12`.
