# Plan: Does a hunting sperm whale swim straighter when another whale clicks beside it?

**Status:** Frozen before inspecting any consecutive speed-change or reversal values in the ADEON window tables.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/adeon-company-straightness`

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-1254](../../discoveries/shared-course.md) / [T-1522](../../discoveries/group-keeps-course.md) (shared course across ADEON seasons), [T-2229](https://github.com/DenisSergeevitch/whales2human/pull/2229) (no sign that one whale turns when its neighbour turns), and [T-2443](https://github.com/DenisSergeevitch/whales2human/pull/2443) (no detectable change in average sideways swimming speed alone vs. in company). All 31 qualifying station-days in `experiments/adeon/season-windows.csv` (2017–2018) and `experiments/adeon/heading-windows.csv` (2019–2020) are reused from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), so this test is **exploratory**. The distinguishing observation is a **within-track** comparison of the *same* hunting whale's consecutive 30-second course stability — noise-debiased sideways speed-change variance and well-resolved direction-reversal rate — during pairs of consecutive company windows (`n_active >= 2` in both `w - 1` and `w`) versus pairs of consecutive solo windows (`n_active == 1` in both `w - 1` and `w`) inside the exact same recording.

## Competing explanations

1. **Group-cohesion / straight-rank hypothesis:** Hunting sperm whales in side-by-side ranks maintain a steadier trajectory when companions are clicking nearby, producing smaller 30-second sideways speed changes (`Δdv_sq < 0`) and fewer well-resolved sideways direction reversals (`Δrev < 0`) in company than when hunting alone in the same recording, consistently across both 2017–2018 and 2019–2020.
2. **Independent-foraging rival (strongest competing explanation):** Short-term meandering and course reversals are driven by local prey encounters and individual foraging behavior, unaffected by whether another whale is clicking beside the focal animal (`Δdv_sq ≈ 0`, `Δrev ≈ 0`).

## Pinned inputs and versions

Committed derived ADEON tables (LF-normalized SHA-256 verified at runtime):
- `experiments/adeon/season-windows.csv` (2017–2018, LF SHA-256 `824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8`).
- `experiments/adeon/heading-windows.csv` (2019–2020, LF SHA-256 `e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f`).

Exclude `chb*` station-days a priori (unreliable vertical calibration documented in [shared-course.md](../../discoveries/shared-course.md)).

## Eligibility and endpoints

Within each recording, define `n_active` as the number of distinct `whale` IDs in `(recording, window)`. Consider every consecutive window pair `(w - 1, w)` of the same `(station_day, recording, whale)` track:
- A pair is **solo-solo** if `n_active == 1` in both `w - 1` and `w`.
- A pair is **company-company** if `n_active >= 2` in both `w - 1` and `w`.

Blinded pre-scoring counts yield **27 tracks across 12 station-days** in 2017–2018 (`62` solo-solo, `91` company-company pairs) and **71 tracks across 19 station-days** in 2019–2020 (`194` solo-solo, `274` company-company pairs) — **98 tracks across 31 station-days** total.

For each eligible track (having `>= 1` solo-solo pair and `>= 1` company-company pair):
1. **P1 · Noise-debiased 30-second sideways speed-change variance (`Δdv_sq`, m²/s²):** For each consecutive pair, `dv_sq = (speed(w) - speed(w - 1))^2 - (error(w)^2 + error(w - 1)^2)`. Track contrast is `mean_comp(dv_sq) - mean_solo(dv_sq)` (negative = straighter / less meandering in company).
2. **P2 · Well-resolved direction-reversal rate (`Δrev`):** Restrict to pairs where both windows are well-resolved (`|speed(w - 1)| > 2 * error(w - 1)` and `|speed(w)| > 2 * error(w)`). Define `rev = 1` if `speed(w) * speed(w - 1) < 0`, else `0`. Among tracks retaining `>= 1` solo-solo and `>= 1` company-company well-resolved pair, track contrast is `mean_comp(rev) - mean_solo(rev)` (negative = fewer reversals in company).

## Aggregation, uncertainty, and guards

- **Primary unit:** station-day (equal weight per station-day; track contrasts averaged within each station-day). Report 2017–2018, 2019–2020, and pooled across all 31 station-days.
- **Significance & uncertainty:** Two-sided station-day sign-flip permutation test (10,000 flips, seed `20261224`, Bonferroni `α = 0.025` for P1 and P2) and 10,000-resample station-day bootstrap 95% CI (seed `20261224`).
- **Pre-specified guards:**
  1. Low-error sensitivity (`error <= 0.15` m/s on both windows of the pair).
  2. Bearing separation `>= 15°` from all other active whales on both windows of company-company pairs.
  3. Dominant station-day deletion (dropping the station-day with the most tracks in each season).

## Frozen verdict criteria

- **Supported (exploratory):** Either P1 or P2 has pooled two-sided `p <= 0.025`, shows the **same sign** in both 2017–2018 and 2019–2020, survives `error <= 0.15` m/s and `>= 15°` bearing separation, and survives dropping the dominant station-day.
- **Not supported (bounded null):** Neither P1 nor P2 passes, AND the pooled 95% CI on P2 (`Δrev`) lies within `[-0.15, +0.15]` (ruling out a `>= 15` percentage-point reversal shift in company).
- **Inconclusive:** Neither supported nor bounded within `±15` percentage points.

## Verification

Write a primary scorer (`experiments/adeon-company-straightness/score.py`, NumPy/pandas) with `--self-test` and a completely independent pure-Python stdlib checker (`experiments/adeon-company-straightness/check.py`, zero shared code, no NumPy/pandas) verifying LF-SHA-256 digests, track counts, station-day counts, and P1/P2 means to `< 1e-9`.

## Dated post-review note (2026-12-24)

- **Window length deviation:** `experiments/adeon/season-windows.csv` (`2017–2018`) uses **60 s** windows (`experiments/adeon/season.py` lines 6 and 14), whereas only `experiments/adeon/heading-windows.csv` (`2019–2020`) uses **30 s** windows. Pooled P1 and P2 therefore mix two time scales (60 s and 30 s), deviating from the plan's description of "30-second" pairs across both seasons.
- **Post hoc error checks:** Added within-track high-error share and high-error-only `dv_sq` checks to `score.py` after review.
