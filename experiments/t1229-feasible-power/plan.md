# False-alarm calibration and required new paired-tag dates for T-1229's same-minute own-dive test under feasible 480 s-gap schedules

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/t1229-feasible-power`
**Status:** Frozen before running any calibration or power scores (simulation and study-design calibration only — **no real-date rescoring**).

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** [T-1229](../../theories/current/companion-stop.md) (`@gulldan`, `#1229`, corrected in `#2896`, [`experiments/companion-stop/review.md`](../companion-stop/review.md)), [T-2703](../../theories/current/listener-summary.md#what-would-settle-it), and [T-2805](../../theories/current/chance-summary.md). All three explicitly ask to **measure the false-alarm rate of the same-minute own-dive comparison** and **recalculate the number of new paired-tag dates needed for feasible schedules** (at least 480 s between runs after shuffling) before collecting a new sample.
- **Shared encounters / no real rescoring:** Uses the seven `MEASURED` paired-tag date templates from `S429C` (`sw02_254`, `sw14_119`, `sw15_061`, `sw15_078`, `sw15_090`, `sw15_091`, `sw18_140`, `sw21_215` — wait: note `companion_stop.MEASURED` is those **8**? Let's verify in code — **NO**, check exact `MEASURED` count in `companion_stop.py`! `DEPTH` has `sw02_254`, `SHARED_CLICKS` has `sw14_119`, `sw15_061`, `sw15_078`, `sw15_090`, `sw15_091`, `sw18_140`, `sw21_215`, and `checks.py` excludes `sw15_090`, leaving **7** dates: `sw02_254`, `sw14_119`, `sw15_061`, `sw15_078`, `sw15_091`, `sw18_140`, `sw21_215`!) solely as empirical dive-schedule templates to generate **synthetic null and planted worlds**. **Zero real-date effect scores or p-values are computed or printed.**
- **Distinguishing question:** When schedules obey the 480 s rest feasibility constraint, (1) does the same-minute own-dive test keep its nominal 5% false-alarm rate (or is it inflated/conservative due to multiple stops per dive, forecast refitting, or date clustering), and (2) how many new paired-tag dates `N_dates` are actually required for 80% power in the **all-stops** band versus the **pre-named 3 to 15 min** band (and outside-band control)?

## Whole method (fixed before running)

### 1. Input and feasible schedule generator

- Input: `S429C` `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- Reuse `companion_stop.reference(clicks)` (pool mean and forecast bias by age `300..3600 s`, kept fixed across all worlds) and `Group` metadata (`DEPTH` and `SHARED_CLICKS` excluding `sw15_090`, i.e., the 7 `MEASURED` dates: `sw02_254`, `sw14_119`, `sw15_061`, `sw15_078`, `sw15_091`, `sw18_140`, `sw21_215`, with `SPAN`, `QUIET`, and `SILENCE = 480 s`).
- **Feasible shuffle (`fitted()` from `experiments/companion-stop/checks.py`):** keep all dive starts fixed (including non-hunting and incomplete runs); shuffle only complete hunting dives ending at or after `QUIET` per tag, placing dives in descending duration order (ties in original order) uniformly among vacant eligible starts with `next_start - start - duration >= 480.0 - 1e-6` s. Share one order across the two clock-break groups of `sw15_078c`. Every generated world asserts zero schedule violations (`end <= next_start - 480.0 + 1e-6`).
- Inside each synthetic world, `length`, `last_depth`, `deep`, `seen_start`, `stops`, `whole`, `at_depth`, and `sure` travel with each reassigned dive, while `blocked` (doubtful-click and quiet-hours windows) stays anchored at the original clock times; `forecast_mean` is rebuilt from earlier assigned dives in that world using fixed `pool` and `bias`.

### 2. Same-minute own-dive test statistic (exact `same_minute()` algebra)

- Evaluated on **two metrics**:
  1. **Primary (`forecast_adj`):** `(length - forecast_mean - bias) / 60` (minutes relative to forecast).
  2. **Secondary (`raw_len`):** `length / 60` (raw hunting-dive length in minutes, no forecast model).
- Evaluated on **three stop bands** (absolute difference between aligned dive start times):
  1. **All qualifying stops** (`near = 0`, `far = inf`).
  2. **Pre-named 3 to 15 min band** (`near = 180 s`, `far = 900 s`).
  3. **Outside-band control** (`< 180 s` or `>= 900 s`, no-vote diagnostic).
- Per date and world: group qualifying stops by `(group_idx, listener_idx, dive_idx)`. Using the joined tables across `sw15_078c`'s clock-break groups, retain stop ages `a` where `alive_count(a) > 1` (at least one other eligible dive of the same listener alive at age `a`). Let `values[d] = sum(own[d, c])` across the retained stops `c` of dive `d`; `alive = count(finite(values))`; if `c` is non-empty and `alive > 1`, `gap = (alive * values - sum_finite(values)) / (alive - 1)`. Draw `R_inner = 499` uniform random dives per qualifying listener dive `(group_idx, listener_idx, dive_idx)` to form the date's null distribution `drawn`, accumulating `real / cases` and `drawn / cases`.
- Multi-date trial statistic across `N_dates`: unweighted mean over dates with `>= 1` qualifying case (`s`, `s0`), one-sided lower-tail `p = (1 + count(s0 <= s)) / (1 + R_inner)`.

### 3. Question 1 — Null false-alarm calibration (zero planted response)

- Generate `W_null = 2,000` independent feasible shuffled worlds per date (`np.random.default_rng(1229)`).
- For the **exact matched-7 design** (`1` independent world from each of the 7 `MEASURED` templates), run `T_trials = 2,000` trials and report `P(p <= 0.05)` with 95% Wilson CI, mean null effect (min), and empirical 5th-percentile p-value `p_05`.
- Also report `N_dates in {7, 10, 15, 20, 30, 40}` sampled with replacement from the 7 templates (`T_trials = 2,000`).
- **Calibration verdict** (for matched-7 primary `forecast_adj`, each band): **well-calibrated** if 95% Wilson CI lies within `[0.03, 0.07]`; **anti-conservative (inflated)** if lower bound `> 0.07`; **conservative** if upper bound `< 0.03`; otherwise **borderline**.

### 4. Question 2 — Required new paired-tag dates for 80% power

- Generate `W_plant = 1,000` independent feasible worlds per date per scenario (`seed = 12290 + scenario_idx`):
  - **Model A (T-1229 prompt-stop):** each qualifying stop in the target band independently triggers with probability `share in {0.10, 0.20, 0.30}` and cuts that listener dive's end to `min(end, stop_time + Uniform(15, 120) s)` (never lengthening, strictly preserving 480 s feasibility; if multiple stops trigger on one dive, take the earliest cut). Rebuild `length`, `alive`, and forecast tables after applying cuts.
  - **Model B (moderate early-ascent shift):** trigger probability `1.0` (and `0.50` sensitivity) shortens the listener dive by `delta in {1.5 min, 3.0 min}`, clipped to `max(stop_time + 15.0, end - delta * 60.0)` and `<= end` (strictly preserving 480 s feasibility).
- For `N_dates in {7, 10, 14, 20, 25, 30, 35, 45, 60, 80, 100}`, run `T_trials = 2,000` multi-date trials (sampling `N_dates` templates with replacement, each slot drawing an independent planted world).
- Report power at nominal `p <= 0.05` AND at the empirical calibrated cutoff `p <= p_05` (from `N_dates` null trials), plus the smallest `N_dates` achieving `>= 80%` power (with 95% Wilson CI).
- Report date-level yield: mean qualifying cases per date, `P(cases >= 1)` per date, and fraction of dates with `>= 1` case in `all`, `3–15 min`, and `outside`.

## Verification, safety, and limits

- **Zero real-date rescoring:** `score.py` never evaluates or prints the real observed `T-1229` score on the 10 dates.
- **Independent verification:** `check.py` (zero imports from `score.py`) independently verifies 480 s feasibility on every shuffled world, implements `same_minute()` from scratch on a fresh seed of `500` feasible worlds per date for matched-7 null + Model A `20%` + `N = 20`, and checks agreement within Monte Carlo standard error (`<= 3 SE`).
- **Unit tests (`test_score.py`):** verify `fitted()` 480 s feasibility assertion, planting bounds (`stop_time + 15 <= new_end <= old_end`), exact `same_minute()` algebra, and synthetic null vs. planted separation.
- **Limits:** Synthetic worlds inherit the dive-rate, group-size, and clock-coverage mix of the 7 `S429C` `MEASURED` templates (mostly Dominica + one Gulf + one Azores pair); new deployments with fewer overlapping dives or higher coverage loss will need proportionally more dates.
- **No discovery or progress-bar change:** simulation/power study only; no empirical whale claim, no listener stage passed.
