# Pre-registered Plan — Norway `S243C` Acoustic-Energy & Foraging-Mode Mechanism of `terminal → next_ibi`

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/norway-s243c-terminal-mechanism` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct mechanism follow-up to [`research/norway-s243c-click-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s243c-click-subphases) (`log1p_term → log_next_ibi = -0.7063`, `dive -0.4571`; `log1p_ramp → log_pause_pos = +0.1192`), reusing the exact same `28` Norway deployments (`S101B` + `S243C`, zero shared encounters with Dominica `S590Z`). Adds `S243C`'s `2,064,818` click-level `ppeak` and `sel90` values (`100%` finite) and `S101B` `buzztype` strata.

## 1. Hypotheses & Rivals

| Test | Hypothesis | Strongest Rival / Failure Condition |
| --- | --- | --- |
| **M1 (`H_ENERGY` vs `H_TIMING`):** Does adding click-level `plat_pp`, `last5_dpp` (or `plat_s90`, `last5_ds90`, or `dpp_term`) absorb `log1p_term → log_next_ibi (-0.7063)`? | `H_ENERGY`: louder/quieter ending clicks mediate the tail effect (`>= 25%` attenuation or CI spans `0`). | `H_TIMING`: `log1p_term` retains `< 0`, `LOIO_max < 0`, and `< 25%` attenuation after energy controls. |
| **M2 (Acoustic signature of a long tail):** Do longer `term_s` tails **power UP** (`dpp_term > 0`, re-aiming / regaining search gain) or **fade DOWN** (`dpp_term < 0`, trailing off)? | Clear sign of `log1p_term → dpp_term` under `ind` FE & `dive` FE. | `TAIL_LEVEL_NEUTRAL` (95% dep CI spans `0`). |
| **M3 (`buzztype` strata):** Is `log1p_term → log_next_ibi` uniform across foraging modes (`shallow-sparse`, `mid-active`, `deep`, `deep-descent`) or restricted to `deep` dives? | `UNIFORM_ACROSS_MODES` (`4/4 < 0`, `>= 3/4` CI upper `< 0`). | `MODE_SPECIFIC_DEEP` (only `deep` / `deep-descent` CI upper `< 0`). |
| **M4 (Direct ending-level effect):** Does `last5_dpp` predict `log_next_ibi` or `log_pause_pos` in both `ind` FE and `dive` FE? | `ENDING_LEVEL_PREDICTS_SEARCH` or `ENDING_LEVEL_PREDICTS_PAUSE`. | `ENDING_LEVEL_NULL`. |

**Scope & listener caveat:** Single tagged male sperm whales (`S101B`/`S243C`); zero recipient or acoustic-exchange claim; no discovery-table or progress-bar edit.

## 2. Pinned Data Sources & Verified Coverage (Zero Outcomes Examined)

- [`S101B`](../../SOURCES.md#s101b-buzz-tables) — `Data_Sheet_1.ZIP`, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` (`IsojunnoMiller_2018_btab.csv` ONLY; `.Rd` never loaded).
- [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) — `data_sheet_2.zip` (`8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476`, `12` MAT, `759,694` clicks, `100%` finite `ppeak`/`sel90`, `167` clipped) and `data_sheet_3.zip` (`dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`, `16` MAT, `1,305,124` clicks, `100%` finite `ppeak`/`sel90`, `33` clipped).
- Credit Isojunno & Miller (2018), Mark Johnson, Peter Madsen, and the 3S crews/teams.

## 3. Exact Click-Level Amplitude Definitions (Frozen)

Use the exact click-ICI segmentation from `norway-s243c-click-subphases` (`dt > 1e-6`, `>= 10` intervals, 5-interval rolling median, `theta = 0.70 * p90`, keeping `(t, ppeak, sel90, clipped)` aligned via `argsort(t, kind="mergesort")`).
- Map valid interval indices back to original buzz-click indices (`left_click_idx = valid_idx`, `right_click_idx = valid_idx + 1`).
- Plateau click slice: `[p_start : p_end + 1]` where `p_start = left_click_idx[i_start]`, `p_end = right_click_idx[i_end]`.
- `plat_pp = median(ppeak[p_start : p_end + 1])`, `plat_s90 = median(sel90[p_start : p_end + 1])`.
- **Ending shift (100% defined for all eligible buzzes since `>= 11` clicks):**
  - `last5_dpp = median(ppeak[-5:]) - plat_pp`
  - `last5_ds90 = median(sel90[-5:]) - plat_s90`
- **Terminal-tail shift (defined when `n_term_clicks = len(ppeak) - (p_end + 1) >= 2`):**
  - `dpp_term = median(ppeak[p_end + 1 :]) - plat_pp`
  - `ds90_term = median(sel90[p_end + 1 :]) - plat_s90`
- Keep `ppeak` (`M1_PP`) and `sel90` (`M1_S90`) in separate regressions (never collinear together).

## 4. Models, Weighting & Frozen Verdict Rules

- **Primary `MAIN` pairs:** identical eligibility to `norway-s243c-click-subphases` (`0 < ttnb <= 600 s`, `IBI[k+1] > 0`, `>= 10` valid click intervals, finite `btab` movement covariates).
- **`BASE_COLS`:** `[log1p_ramp, log1p_plat, log1p_term, depth_m, log_mrate, log_xrate, log_odba, abs_vs, log_pv, log_hv]`.
- **`M1_PP_COLS`:** `BASE_COLS + [plat_pp, last5_dpp]`.
- **`M1_S90_COLS`:** `BASE_COLS + [plat_s90, last5_ds90]`.
- **`M1_TERM_PP_COLS`:** `BASE_COLS + [plat_pp, dpp_term]` (on `n_term_clicks >= 2`).
- **Weighting & uncertainty:** equal deployment weight (`ind` FE and `gap > 600 s` pseudo-dive `dive_id` FE), `2,000`-draw dep-cluster (seed `20261227`) and day-cluster (seed `20261228`) bootstraps, exact `LOIO` (`28` folds).
- **Verdicts:**
  - **M1:** let `att = |β_base - β_pp| / |β_base|` on `log1p_term → log_next_ibi` (`ind` FE). `TIMING_INDEPENDENT_OF_ENERGY` if `M1_PP` 95% dep CI upper `< 0`, `LOIO_max < 0`, AND `att < 0.25`; `ENERGY_MEDIATES_TERM` if (`att >= 0.25` OR `log1p_term` CI spans `0`) AND (`plat_pp` or `last5_dpp` CI excludes `0`); else `MECHANISM_MIXED`.
  - **M2:** on `log1p_term → dpp_term` (`ind` FE, `n_term_clicks >= 2`): `TAIL_POWERS_UP` if CI lower `> 0` and `LOIO_min > 0`; `TAIL_FADES_DOWN` if CI upper `< 0` and `LOIO_max < 0`; else `TAIL_LEVEL_NEUTRAL`.
  - **M3:** `M1_PP` on `log_next_ibi` across `shallow-sparse`, `mid-active`, `deep`, `deep-descent`: `UNIFORM_ACROSS_MODES` if `4/4` point estimates `< 0` and `>= 3/4` CI upper `< 0`; `MODE_SPECIFIC_DEEP` if only `deep` and/or `deep-descent` CI upper `< 0` while `shallow-sparse` and `mid-active` span `0`; else `STRATA_MIXED`.
  - **M4:** `ENDING_LEVEL_PREDICTS_SEARCH` if `last5_dpp → log_next_ibi` excludes `0` in BOTH `ind` FE and `dive` FE with matching sign; `ENDING_LEVEL_PREDICTS_PAUSE` if `last5_dpp → log_pause_pos` excludes `0` in BOTH `ind` FE and `dive` FE with matching sign; else `ENDING_LEVEL_NULL`.

## 5. Pre-registered Sensitivities

- `S_NO_CLIP` (`clipped_frac == 0`), `S_FILT_TRUE` (`filtBool1 == TRUE`), `S_DAY_EQ`, `S_UNWEIGHTED`, `T60` (`0.60 * p90`), `T80` (`0.80 * p90`).

## 6. Verification

- `test_score.py`: 4 synthetic unit tests (exact `plat_pp`/`last5_dpp`/`dpp_term` indexing; `M1` energy mediation vs timing independence; `M2` `TAIL_POWERS_UP` recovery; `M4` `last5_dpp → log_next_ibi` recovery).
- `check.py`: zero-import verifier independently reading all 3 ZIPs and verifying `10` headline quantities to `MAX ABS DIFF < 1e-12`.
