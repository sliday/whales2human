# Scale-Matched Pitch Test (Azores) and Joint Depth × ICI Decomposition (Norway) of the Nyquist (`f = 0.5`) Buzz Spike

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/nyquist-scale-and-depth-ici`
**Stage:** Stage 3 (within-whale biosonar / rapid-click kinematics & depth–ICI test; zero listener claim; derived summaries only; CSV + MAT clicks only, zero R objects; no discovery or progress-bar change)
**Parent work:**
- [`research/azores-nyquist-mechanism`](https://github.com/sliday/whales2human/tree/research/azores-nyquist-mechanism) (`8900c88f48`): on Azores `sw17_196a` (`CLbz60`, `2,656`w / `26`dv), **window-level `25 Hz`** `log(|d(pitch)/dt| + 1e-4)` gave `beta = -0.3096 [-0.6760, -0.0865]` (`p = 0.001`). On `S243C OTHER_24`, within-day `log_ici` gave `+0.2550 [+0.0934, +0.4588]` (`p < 0.001`).
- [`research/norway-nyquist-kinematics-amp-control`](https://github.com/sliday/whales2human/tree/research/norway-nyquist-kinematics-amp-control) (`2f9890cb11`): on `S101B × S243C` (`51,449`w / `28`t / `23`d), **buzz-level** `log_pitch_var` reversed slightly positive (`+0.0361 [+0.0016, +0.0691]`), while **`depth_km`** emerged as the dominant predictor (`ALL_28` raw `-0.2801 [-0.4431, -0.1443]`, `cv6x6 -0.1527`, `FLAT_015 -0.0887`; `OTHER_24` `deep` `+0.1240` vs `mid-active` `+0.4344`).

## Two Crisp Questions Left Open by Iterations 57 & 58

1. **Part 1 — Scale-mismatch test on Azores `sw17_196a` (`CLbz60` & `CLbz`):** Does Azores' negative calm-gliding coupling occur at the **buzz level** (`buzz_log_pitch_var = log(var(pitch_rad over [start, end]) + 1e-4)`, matching `S101B`), OR strictly **within-buzz** (`win_log_pitch_rate_rel = log_pitch_rate - buzz_mean(log_pitch_rate)`)? Also test Azores `depth_km` (`depth / 1000.0`) side-by-side.
   - `SCALE_MISMATCH_CONFIRMED`: `win_log_pitch_rate_rel` has `beta < 0` with `ci95_hi < 0` AND `buzz_log_pitch_var` is `>= -0.05` or `ci95` spans `0`.
   - `POPULATION_DIFF_AT_BUZZ_LEVEL`: `buzz_log_pitch_var` has `beta <= -0.15` with `ci95_hi < 0`.
   - `MIXED_OR_BOTH_SCALES`: otherwise.
2. **Part 2 — Joint `depth_km × log_ici × m_amp` decomposition on Norway `S101B × S243C` (`ALL_28` & `OTHER_24`):** When fitting **joint within-day OLS** of `nyquist_spike` (`raw`, `cv6x6`, `flat015`), `m_amp`, and `s2_raw` on **`[depth_km, log_ici, log_pitch_var, log_odba]`** simultaneously, does shallow depth (`depth_km < 0`) **survive adjusting for `log_ici`, `log_pitch_var`, and `log_odba`** — and does `log_ici` survive adjusting for `depth_km`? Also report fixed `depth_km` bins (`< 0.25`, `0.25–0.50`, `0.50–0.80`, `>= 0.80 km`).
   - `DEPTH_SURVIVES_JOINT_AND_CV`: in `ALL_28`, joint `depth_km` slope on `nyquist_spike_raw` has `ci95_hi < 0` AND `beta <= -0.10` AND joint `depth_km` on `nyquist_spike_cv6x6` has `ci95_hi < 0`.
   - `DEPTH_ABSORBED_BY_ICI_OR_AMP`: joint `depth_km` on `nyquist_spike_raw` OR `cv6x6` spans `0`.
   - `DEPTH_MIXED`: otherwise.

## Prior Inspection Disclosure

All four input files are reused (exploratory follow-up; zero new encounters). Overall `S243C` and `sw17_196a` Nyquist spikes, bivariate `S243C depth_km` (`-0.2801`), bivariate `S243C OTHER_24 log_ici` (`+0.2550`), and bivariate Azores `log_pitch_rate` (`-0.3096`) were already seen in Iterations 56–58. **Unseen before freezing this plan:** Azores `buzz_log_pitch_var`, Azores strictly within-buzz `win_log_pitch_rate_rel`, Azores `depth_km`, all joint `4`-predictor within-day OLS fits on `S101B × S243C`, and the `4` fixed `depth_km` bin profiles.

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [S744A](../../SOURCES.md#s744a-azores-click-trains) | `sw17_196a_buzz.mat` | `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2` | Azores `CLbz`, `CLbz60`, `dive_no`, `start`, `end`, `depth` |
| [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) | `sw17_196a_dive.mat` | `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` | Azores `25 Hz` `pitch_data` (deg), `depth_data` (m) |
| [S101B](../../SOURCES.md#s101b-buzz-tables) | `Data_Sheet_1.ZIP` (`IsojunnoMiller_2018_btab.csv` only; zero `.Rd`) | `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` | Norway `pitch_var`, `odba_rms`, `depth_mean`, `duration` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | Norway clicks & levels |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | Norway clicks & levels |

Credits: Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.*, Dryad v1 CC0 1.0 (`S-AZORES-ECHO`/`S744A`); Isojunno & Miller (2018), *Front. Ecol. Evol.* (`S101B`/`S243C`). Derived summaries only; zero raw rows redistributed. `SEED = 20261224`.

## Method (frozen before scoring)

1. **Exact `T-2513` windowing & Iteration 56 quadratic-detrended `nyquist_spike = S_8 - S_7` and `s2 = S_2`:** identical to Iterations 56–58.
2. **Part 1 (Azores `sw17_196a`, `CLbz60` primary, `CLbz` corroboration):**
   - `buzz_log_pitch_var`: for each buzz `[start, end]`, slice `25 Hz` `pitch_data`, convert degrees → radians (`* pi/180`), compute `log(var(pitch_rad, ddof=0) + 1e-4)`.
   - `win_log_pitch_rate_rel`: `log_pitch_rate - weighted_mean_buzz(log_pitch_rate)` (within-buzz centered using equal window weight inside each buzz; only buzzes with `>= 2` windows contribute nonzero variance).
   - `depth_km`: mean `depth_data / 1000.0` inside each window `[t_w0, t_w1]`.
   - Within-dive centered weighted OLS (equal runs within dive, equal dives) + `2,000` dive bootstraps (`95%` CI, `p_boot_2s`) and `LODO`.
3. **Part 2 (Norway `S101B × S243C`, `ALL_28` & `OTHER_24`, exact `51,449` matched windows):**
   - Joint within-day centered weighted OLS (`X = [depth_km, log_ici, log_pitch_var, log_odba]`, each centered within day by `T-2513` day/tag/run/window weights) solved via normal equations / `lstsq` for outcomes `nyquist_spike_raw`, `nyquist_spike_cv6x6` (5-fold run-grouped `6×6` lead+trail additive-ms CV, ridge `1e-6`), `nyquist_spike_flat015` (`m_amp <= 0.15 dB`), `m_amp`, and `s2_raw`.
   - `2,000` day-cluster bootstraps (`day_ci95`, `p_boot_2s`) summing each day's `4×4` `X_d' W_d X_d` and `4`-vector `X_d' W_d y_d`!
   - Also compute exact `LOYO` (6 field years) and `4` fixed `depth_km` bin summaries (`< 0.25`, `0.25–0.50`, `0.50–0.80`, `>= 0.80 km`) with `nyq_raw`, `nyq_cv6x6`, `m_amp`, `med_ici_ms`, and `s2_raw`.

## Verification

1. `test_score.py`: 4 synthetic unit tests (exact `buzz_log_pitch_var` rad conversion, within-buzz centering invariance, joint weighted OLS recovery under collinear confounders, and exact day-bin summary).
2. `check.py`: independent verifier (zero imports from `score.py`, `np.linalg.lstsq`, explicit cosine/sine DFT sums, dense `72`-col Gram CV, scalar loops) matching `az_clbz60_buzz_pvar_beta`, `az_clbz60_rel_prate_beta`, `az_clbz60_depth_beta`, `s243c_all_joint_depth_raw`, `s243c_all_joint_ici_raw`, `s243c_all_joint_depth_cv`, `s243c_all_joint_depth_mamp`, and `s243c_other_joint_depth_raw` to `< 1e-9`.
