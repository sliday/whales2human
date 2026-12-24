# Plan: Does a hunting sperm whale change its swimming speed when another whale clicks beside it?

**Status:** Frozen before inspecting any `speed`, `error`, or `depth` values in the ADEON window tables.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/adeon-company-speed`

## Closest result, shared encounters, and distinguishing observation

Closest results are [PR #2389](https://github.com/DenisSergeevitch/whales2human/pull/2389) (a hunting whale's click interval and received level do not change in company vs. alone beyond 8% or 2 dB), [T-1254](../../discoveries/shared-course.md) / [T-1522](../../discoveries/group-keeps-course.md) (shared horizontal course across three ADEON seasons), and [T-1954](https://github.com/DenisSergeevitch/whales2human/pull/1954) / [T-1999](https://github.com/DenisSergeevitch/whales2human/pull/1999) (no steering away from close neighbours in a rank). All 52 station-days in `experiments/adeon/season-windows.csv` (2017–2018) and `experiments/adeon/heading-windows.csv` (2019–2020) are reused from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), so this test is **exploratory** (retrospective reuse, not independent biological replication). The distinguishing observation is a **within-track** comparison of the *same* hunting whale inside the *same* recording during 30-second windows when another whale is simultaneously clicking (`n_active >= 2`, company) versus windows when it clicks alone (`n_active == 1`, solo), using noise-debiased squared sideways speed (`speed^2 - error^2`) and high-precision (`error <= 0.15` m/s) windows so bearing-interference noise cannot mimic a speed change.

## Competing explanations

1. **Social foraging speed adjustment (listener / cohesion hypothesis):** When a companion is actively clicking nearby (or begins clicking mid-recording), a hunting sperm whale adjusts its horizontal swimming speed (slowing down to coordinate/listen or speeding up to keep pace) relative to when it hunts alone in the same recording, consistently across both 2017–2018 and 2019–2020 and even when all active neighbours are `>= 15°` away in bearing.
2. **Independent foraging + bearing-noise artifact (strongest rival):** Hunting whales swim at the same speed whether or not another whale clicks beside them. Any naive rise in raw `|speed|` during company could arise purely from slightly higher bearing-estimation error (`error`) when two whales click simultaneously, which vanishes once `error^2` is subtracted or windows are restricted to `error <= 0.15` m/s and `>= 15°` bearing separation.

## Pinned inputs and versions

Committed derived ADEON tables in this repository (originally from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)):
- `experiments/adeon/season-windows.csv` (2017–2018 season; 2,969 rows excluding `chb*`).
- `experiments/adeon/heading-windows.csv` (2019–2020 season; 4,827 rows excluding `chb*`).

Both files are SHA-256 verified at runtime. Exclude all `chb*` station-days a priori (known unreliable vertical calibration documented in [shared-course.md](../../discoveries/shared-course.md)).

## Eligibility and within-track endpoints

Within each season file, for every `(recording, window)`, define `n_active` as the number of distinct `whale` IDs present in that `(recording, window)`. A window is **solo** if `n_active == 1` and **company** if `n_active >= 2`.

Blinded pre-scoring counts (inspecting only `station_day`, `recording`, `whale`, and `window`) yield **115 tracks across 24 station-days** in 2017–2018 and **208 tracks across 28 station-days** in 2019–2020 (**323 tracks across 52 station-days** total) that contain at least one solo window and at least one company window within the same recording.

For each eligible track `(station_day, recording, whale)`:
1. **P1 · Noise-debiased squared sideways speed (`Δv_sq`, m²/s²):** Let `v_sq = speed^2 - error^2`. Track contrast is `mean_company(v_sq) - mean_solo(v_sq)`.
2. **P2 · High-precision absolute sideways speed (`Δ|v|`, m/s):** Restrict to windows with `error <= 0.15` m/s. Among tracks retaining `>= 1` solo and `>= 1` company window, track contrast is `mean_company(|speed|) - mean_solo(|speed|)`.
3. **Diagnostic D1 · Measurement error shift (`Δerr`, m/s):** `mean_company(error) - mean_solo(error)` (directly tests whether company inflates bearing error).
4. **Secondary P3 · Depth shift (`Δdepth`, m):** Among windows with finite `depth`, `mean_company(depth) - mean_solo(depth)`.
5. **Secondary P4 · Transition step (`solo -> company` vs `company -> solo`):** For consecutive windows `(w - 1, w)` of the same track, compare `v_sq(w) - v_sq(w - 1)` at `solo -> company` onsets against `company -> solo` offsets and `solo -> solo` control steps.

## Aggregation, uncertainty, and guards

- **Primary unit:** station-day (equal weight per station-day; track contrasts averaged within each station-day). Report 2017–2018, 2019–2020, and pooled across all 52 station-days.
- **Significance & uncertainty:** Two-sided station-day sign-flip permutation test (10,000 flips, seed `20261224`, Bonferroni `α = 0.025` for P1 and P2) and 10,000-resample station-day bootstrap 95% CI (seed `20261224`).
- **Pre-specified guards:**
  1. **Bearing separation `>= 15°` (`>= 0.261799` rad):** Retain only company windows where the minimum circular angular distance `|wrap(bearing - bearing_other)|` to every other active whale in that `(recording, window)` is `>= 15°` (rules out acoustic overlap / tracking confusion between close bearings).
  2. **Dominant-day deletion:** Drop the station-day with the most tracks in each season (and report leave-one-station-day-out range).
  3. **Raw `|speed|` vs. noise-debiased `v_sq`:** Report raw `|speed|` alongside `v_sq` and `Δerr` to expose any noise-inflation bias.

## Frozen verdict criteria

- **Supported (exploratory):** Either P1 or P2 has pooled two-sided `p <= 0.025`, shows the **same sign** in both 2017–2018 and 2019–2020, survives the `>= 15°` bearing-separation guard, and survives dropping the largest station-day.
- **Not supported (bounded null):** Neither P1 nor P2 passes, AND the pooled 95% station-day bootstrap CI for P2 (`Δ|v|` on `error <= 0.15` m/s) lies strictly within `[-0.10, +0.10]` m/s (ruling out a `>= 0.10` m/s average speed change in company).
- **Inconclusive:** Neither supported nor bounded within `±0.10` m/s.

## Verification

Write a primary scorer (`experiments/adeon-company-speed/score.py`, NumPy/pandas) with `--self-test` and a completely independent pure-Python stdlib checker (`experiments/adeon-company-speed/check.py`, zero shared code, no NumPy/pandas) verifying file SHA-256 digests, track counts, station-day counts, and P1/P2/D1 station-day means to `< 1e-9`.

## Dated post-review note (2026-12-24)

- **Window length correction:** `experiments/adeon/season-windows.csv` (`2017–2018`) uses **60 s** windows (`experiments/adeon/season.py` line 14), whereas only `experiments/adeon/heading-windows.csv` (`2019–2020`) uses **30 s** windows. Pooled P1/P2/P4 therefore combine two window resolutions (60 s and 30 s).
- **Resampling order and guard implementation:** Seeded permutation and bootstrap calls draw station-days in sorted `(season, station_day)` order (`groupby(["season", "station_day"])`). The `>= 15°` guard is coded as same sign plus two-sided `p <= .05`, and dominant days are dropped together (one per season).
- **Post hoc addition:** Added a post hoc true-absence solo sensitivity check to `score.py` excluding solo windows that fall strictly inside a gap of another whale's track span in the same recording.
