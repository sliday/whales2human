# What Drives the Azores (`sw17_196a`) Nyquist (`f = 0.5`) Buzz Spike and Slow `S_2` Wave?

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/azores-nyquist-mechanism`
**Stage:** Stage 3 (within-whale biosonar / rapid-click timing mechanism test; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Parent work:**
- [`research/norway-azores-t2513-nyquist-spectrum`](https://github.com/sliday/whales2human/tree/research/norway-azores-t2513-nyquist-spectrum) (`93265044bb`): Azores `sw17_196a` (`N = 1`, `26` dives) showed a strong quadratic-detrended Nyquist (`f = 0.5`) spike above the `G4` jitter null (`+0.13327`) in **`CLbz` (`1,608`w: `ex = +0.31786, p = 0.005, S_8 = 1.43, S_2 = 1.72`)** and **`CLbz60` (`2,658`w: `ex = +0.40879, p = 0.001, S_8 = 1.54, S_2 = 1.68`)**, with `near_bottom` (`ex = +0.82118`, `298`w) roughly `4.7×` `off_bottom` (`ex = +0.17538`, `298`w).
- [`T-2513`](../../theories/current/buzz-phase-continuity.md) (`S243C`, `28` tags, `23` days): reused for the cross-ocean `med_ICI` and within-buzz phase `u` comparison (`OTHER_24` = `45,621`w / `19`d).

## Question & Four Competing Explanations

What covaries with `sw17_196a`'s quadratic-detrended **`nyquist_spike = S_8 - S_7`** (and **`S_2`**, the `f = 0.125` slow wave)?

1. **H1 — Detector extra-click / clutter additions (`CLbz60` vs `CLbz`):** Widening detections to `CLbz60` raised `excess` from `+0.318` to `+0.409`. If extra detections added in `CLbz60` drive the spike, `CLbz60` windows containing `>= 1` non-`CLbz` mark (`clbz60_has_extra`) will exceed `in_clbz_both` windows (all `34` marks within `2 ms` of a `CLbz` mark).
2. **H2 — Seabed-echo clutter (`bottom_dist`):** If near-bottom echoes drive the spike, `nyquist_spike` will correlate **negatively** with `log(bottom_dist)` across the `22` finite-`bottom_dist` dives in both `CLbz` and `CLbz60`.
3. **H3 — Echo-overlap / `ICI` scaling (`log(med_ICI)`):** Tests whether `nyquist_spike` concentrates at **short `ICI`** (echo overlap / refractory limit) or **long `ICI`**, compared directly against `S243C OTHER_24` (same `[12, 100] ms` domain).
4. **H4 — Body-motion / beam-scanning kinematics (`|d(pitch)/dt|`, `|vspeed|`) & within-buzz phase (`u`):** Using `sw17_196a_dive.mat` (`25 Hz`, `108/108` buzzes aligned inside `[dive_start, dive_end]`, `pitch_data` in degrees, `depth_data` in meters), tests whether `nyquist_spike` or `S_2` tracks head/body pitch rate, vertical speed, or terminal prey-capture phase (`u > 0.67` vs `u < 0.33`).

## Prior Inspection Disclosure

Reused exploratory deployments (`N = 1` Azores whale, `26` dives; `S243C OTHER_24`, `24` tags, `19` days). Overall `CLbz`/`CLbz60` Nyquist spikes and the `CLbz` `bottom_dist` median split (`+0.821` vs `+0.175`) were already seen in Iteration 56. Blinded alignment check only confirmed `108/108` buzzes lie inside `[dive_start, dive_end]`, `depth_fs = 25 Hz`, `pitch_data` in degrees (`-87.7..+87.5°`), `depth_data` in meters, and `77/108` buzzes (`22` dives) have finite `bottom_dist`. **Unseen before freezing this plan:** `CLbz60` `in_clbz_both` vs `clbz60_has_extra` split; continuous `log(bottom_dist)` dive-clustered slopes & `CLbz60` bottom split; `log(med_ICI)` slopes in both oceans; `|d(pitch)/dt|` and `|vspeed|` couplings to `nyquist_spike` and `S_2`; and within-buzz phase `u` tertiles in both oceans.

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [S744A](../../SOURCES.md#s744a-azores-click-trains) | `sw17_196a_buzz.mat` | `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2` | `CLbz`, `CLbz60`, `dive_no`, `start`, `end`, `duration`, `bottom_dist` |
| [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) | `sw17_196a_dive.mat` | `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` | `25 Hz` `depth_data` (m), `pitch_data` (deg), `dive_start`, `dive_end`, `depth_fs` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | Cross-ocean `med_ICI` & `u` comparison (`OTHER_24`) |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | Cross-ocean `med_ICI` & `u` comparison (`OTHER_24`) |

Credits: Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.* / Dryad v1 CC0 1.0 (`S-AZORES-ECHO` / `S744A`); Isojunno & Miller (2018), *Front. Ecol. Evol.* (`S243C`). Derived summaries only; zero raw rows redistributed. `SEED = 20261224`.

## Method (frozen before scoring)

1. **Exact `T-2513` windowing & Iteration 56 quadratic-detrended metrics:**
   - Identical rules (`gaps in (0, 0.200] s`, `>= 73` marks, `>= 3.0 s`, `0.500 s` edge trim, non-overlapping `34`-mark / `33`-gap tiles, all gaps in `[0.012, 0.100] s`, disjoint halves `0..15` and `17..32`, quadratic detrend `[1, x, x^2]`, df-normalized DFT `S_1..S_8`).
   - Primary outcomes: **`nyquist_spike = S_8 - S_7`** (reference jitter null `+0.13327` from Iteration 56), **`s2 = S_2`**, and **`quad_lag_contrast`**.
2. **Covariates per window:**
   - `clbz60_has_extra` (`CLbz60` only): `1` if `>= 1` of the window's `34` click timestamps has `min_j |t - CLbz_j| > 0.002 s` within the same buzz; else `0` (`in_clbz_both`).
   - `log_bdist`: `log(bottom_dist)` for windows from the `77` buzzes with finite positive `bottom_dist`.
   - `log_ici`: `log(median(gaps))` (seconds).
   - `log_pitch_rate`: `log(mean(|diff(pitch_win)|) * depth_fs + 1e-4)` over `25 Hz` samples in `[t_w0, t_w1]` (use closest index bounds `[floor, ceil]`, clipped to dive length; require `>= 3` finite samples).
   - `abs_vspeed`: `mean(|diff(depth_win)|) * depth_fs` (m/s) over the same samples.
   - `u_phase`: `(0.5 * (t_w0 + t_w1) - run_start_time) / (run_end_time - run_start_time)` in `[0, 1]` (tertiles: `early < 1/3`, `mid [1/3, 2/3)`, `late >= 2/3`). Note: using run span `[times[start], times[stop-1]]` keeps `Azores` and `S243C` definitions 100% identical!
3. **Statistical estimation & uncertainty:**
   - **Stratum means (`in_clbz_both` vs `clbz60_has_extra`, `u` tertiles, `ICI` tertiles, `bottom_dist` median split):** equal windows → runs → dives (`Azores`) or equal windows → runs → tags → days (`S243C OTHER_24`). Dive bootstrap (`2,000` draws, `95%` CI) for differences `Δ = group_A - group_B` and `LODO` range.
   - **Within-dive centered slopes (`Azores`) / within-tag centered slopes (`S243C OTHER_24`):** regress outcome on **dive-mean-centered** predictor (`x_c = x - mean_dive(x)`, `y_c = y - mean_dive(y)`, plus **between-dive/pooled** OLS for `bottom_dist`, which is constant per buzz), compute equal-weighted cluster-level `beta` and `2,000` dive-bootstrap `95%` CI + `p_2s` (two-sided sign-flip / bootstrap proportion around `0`).
   - Also report **exact `CLbz60` overall `nyquist_spike`** to confirm Iteration 56 parity (`+0.54206`).

## Frozen Verdicts (primary on `CLbz60` `nyquist_spike`, `2,658`w / `26`d; corroborated on `CLbz`)

Each mechanism is scored independently as `SUPPORTED`, `OPPOSED`, or `NULL_OR_UNCLEAR`:
- **Detector-extra (`clbz60_has_extra - in_clbz_both`):** `SUPPORTED` if `Δ >= +0.20` AND `ci95_lo > 0`; `OPPOSED` if `Δ <= -0.20` AND `ci95_hi < 0`; else `NULL_OR_UNCLEAR`.
- **Seabed-echo (`log(bottom_dist)` pooled-run/dive-weighted slope):** `SUPPORTED` if `beta <= -0.20` AND `ci95_hi < 0`; `OPPOSED` if `beta >= +0.20` AND `ci95_lo > 0`; else `NULL_OR_UNCLEAR`.
- **Short-ICI (`log(med_ICI)` within-dive slope):** `SUPPORTED_SHORT_ICI` if `beta <= -0.30` AND `ci95_hi < 0`; `SUPPORTED_LONG_ICI` if `beta >= +0.30` AND `ci95_lo > 0`; else `NULL_OR_UNCLEAR`.
- **Pitch-rate / motion (`log_pitch_rate` within-dive slope):** `SUPPORTED` if `ci95_lo > 0` (positive) or `ci95_hi < 0` (negative) and `|beta| >= 0.15`; else `NULL_OR_UNCLEAR`.
- **Within-buzz phase (`late - early` `u` tertiles):** `SUPPORTED_LATE` if `Δ >= +0.20` AND `ci95_lo > 0`; `SUPPORTED_EARLY` if `Δ <= -0.20` AND `ci95_hi < 0`; else `NULL_OR_UNCLEAR`.

## Verification

1. `test_score.py`: 4 synthetic unit tests (detector-extra flag exact `2 ms` boundary, `pitch_rate` / `vspeed` extraction accuracy, `nyquist_spike` recovery, and dive-centered OLS slope recovery).
2. `check.py`: independent verifier (zero imports from `score.py`, `np.linalg.lstsq`, explicit cosine/sine DFT sums, scalar loops) matching `clbz_nwin`, `clbz60_nwin`, `clbz60_extra_frac`, `clbz60_extra_diff_nyq`, `clbz60_bdist_beta`, `clbz60_ici_beta`, `clbz60_pitch_beta`, `clbz60_u_diff_nyq`, and `s243c_other_ici_beta` to `< 1e-9`.
