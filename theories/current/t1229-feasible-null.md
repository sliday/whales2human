# Schedule-calibrated feasible-null replacement for T-1229's `same_minute()` test

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/t1229-feasible-null`
**Parent:** [T-1229 · Gaps in a companion's clicks](companion-stop.md) (`#1229`, `#2896`, [`experiments/companion-stop/review.md`](../../experiments/companion-stop/review.md)) · **Prior calibration:** [`research/t1229-feasible-power`](https://github.com/sliday/whales2human/tree/research/t1229-feasible-power) (`a6a7b78cf`)
**Status:** Complete simulation and methodology verification — **zero real-date rescoring**, no discovery or progress-bar change.

## Plain-language summary

In [T-1229](companion-stop.md), the proposed replacement score compares a listener's dive length against the listener's own other dives alive at the same minute (`same_minute()`). Our prior calibration ([`research/t1229-feasible-power`](https://github.com/sliday/whales2human/tree/research/t1229-feasible-power)) found that even in made-up worlds where no whale can respond, `same_minute()` is biased negative under realistic 480 s-gap dive schedules (`−0.41 min` across all stops, `−0.83 min` in the 3–15 min band), inflating false alarms at nominal `p ≤ 0.05` from `5%` up to `9.4–20.5%` as more dates are pooled.

Here we **fix the test** without changing the `same_minute()` statistic: instead of comparing against a random-alive-dive null, we center and score `same_minute()` directly against `R_null = 499` feasible 480 s-gap schedule draws on the same date templates, using leave-one-out disjoint pools during calibration so every observed world stays outside its own reference distribution.

**Bottom line:**
1. **Calibration is restored everywhere:** nominal `p_feas ≤ 0.05` yields `4.3–5.9%` false alarms across `matched-7`, `N = 7, 15, 20, 40`, all three bands (`all`, `3_15m`, `outside`), and both `forecast_adj` and `raw_len`. Every cell's 95% Wilson CI sits inside `[2.5%, 7.5%]`.
2. **Mechanism:** Most of the bias (`−0.780` feasible vs `−0.166` unconstrained in `3_15m`; `−0.407` vs `−0.121` in `all`) comes from the **480 s schedule-feasibility constraint**, heavily concentrated in one tight-slot template date (**`sw02_254`**: `3_15m` `forecast_adj = −4.757 min`, `raw_len = −4.492 min`, `capped_room = −3.300 min`). Uncapped `slot_room_gap` is swamped by `sw14_119`'s `+113.609 min` inter-bout gap; capping room at each tag's longest free dive flips `3_15m` from `+5.639 min` to `−0.392 min`. A small baseline offset (`−0.12` to `−0.17 min` in `forecast_adj`, `−0.07` to `−0.09 min` in `raw_len`) persists even in unconstrained shuffles.
3. **`raw_len` matches or beats `forecast_adj` on calibrated power:** removing the bias drops required sample sizes below the ad-hoc `p_05` calibration (`A_20% all`: **`10` dates** vs `14`; `A_10% all`: **`25` dates** vs `35`; `A_20% 3_15m`: **`45` dates** with `raw_len` / `60` with `forecast_adj`).

> **Scope:** Zero real-date scores or p-values were computed or printed. The seven `S429C` `MEASURED` paired-tag dates (`sw02_254`, `sw14_119`, `sw15_061`, `sw15_078`, `sw15_091`, `sw18_140`, `sw21_215`, excluding `sw15_090`) were used strictly as schedule templates.

## 1. Mechanism diagnosis (`W_pool = 2,000`/date; unconstrained `W_uncon = 500`/date)

Across the 16 tag schedules in the 7 templates, `corr(slot_room, dive_length)` has mean `+0.147`, median `+0.004` (`8/16` positive).

| Band | Feasible `forecast_adj` | Feasible `raw_len` | Uncapped `slot_room_gap` | `capped_room_gap` | Unconstrained `forecast_adj` | Unconstrained `raw_len` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `all` | `−0.407 min` | `−0.360 min` | `−5.023 min` | `−0.191 min` | `−0.121 min` | `−0.089 min` |
| `3_15m` | `−0.780 min` | `−0.633 min` | `+5.639 min` | `−0.392 min` | `−0.166 min` | `−0.091 min` |
| `outside` | `−0.215 min` | `−0.192 min` | `−6.489 min` | `+0.009 min` | `−0.120 min` | `−0.069 min` |

### Per-date feasible null means (`W_pool = 2,000`/date)

| Date | `all` (`n`) | `all` `forecast_adj` | `all` `raw_len` | `all` `capped_room` | `3_15m` (`n`) | `3_15m` `forecast_adj` | `3_15m` `raw_len` | `3_15m` `slot_room` | `3_15m` `capped_room` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sw02_254` | `2000` | **`−2.168`** | **`−2.215`** | **`−1.152`** | `1885` | **`−4.757`** | **`−4.492`** | `−44.022` | **`−3.300`** |
| `sw14_119` | `2000` | `−0.321` | `−0.174` | `+0.000` | `1943` | `+0.088` | `+0.078` | **`+113.609`** | `+0.000` |
| `sw15_061` | `1962` | `−0.204` | `+0.012` | `−0.000` | `1705` | `+0.284` | `+0.120` | `+12.225` | `−0.000` |
| `sw15_078` | `2000` | `−0.451` | `+0.027` | `+0.232` | `1977` | `−1.309` | `+0.048` | `−5.105` | `+0.346` |
| `sw15_091` | `2000` | `+0.583` | `+0.028` | `+0.000` | `1905` | `+0.265` | `+0.048` | `−1.068` | `+0.000` |
| `sw18_140` | `1997` | `+0.089` | `−0.223` | `−0.421` | `1373` | `+0.619` | `+0.227` | `−16.155` | `+0.460` |
| `sw21_215` | `1994` | `−0.374` | `+0.032` | `+0.011` | `1869` | `−0.177` | `−0.215` | `−28.312` | `−0.029` |

`sw02_254` drives most of the crowding bias in both `all` and `3_15m`. `sw15_078` adds a forecast-adjustment offset in `3_15m` (`forecast_adj = −1.309 min` vs `raw_len = +0.048 min`, `capped_room = +0.346 min`), so tight-slot crowding alone does not explain every date's null shift.

## 2. Calibration of feasible-null `same_minute()` (`alpha = 0.05`, LOO `W_pool = 2,000`, `R_null = 499`, `T = 2,000`)

| Design | Band | Metric | `P(p_feas ≤ 0.05)` | 95% Wilson CI | `eff_feas` (min) | Raw `s_obs` (min) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `matched-7` | `all` | `forecast_adj` | `0.054` | `0.045–0.065` | `−0.026` | `−0.435` | well-calibrated |
| `N = 7` | `all` | `forecast_adj` | `0.043` | `0.035–0.053` | `+0.008` | `−0.409` | well-calibrated |
| `N = 15` | `all` | `forecast_adj` | `0.049` | `0.040–0.059` | `−0.010` | `−0.414` | well-calibrated |
| `N = 20` | `all` | `forecast_adj` | `0.044` | `0.036–0.054` | `+0.001` | `−0.411` | well-calibrated |
| `N = 40` | `all` | `forecast_adj` | `0.053` | `0.044–0.064` | `+0.013` | `−0.399` | well-calibrated |
| `matched-7` | `all` | `raw_len` | `0.056` | `0.047–0.067` | `−0.004` | `−0.364` | well-calibrated |
| `matched-7` | `3_15m` | `forecast_adj` | `0.049` | `0.040–0.059` | `+0.020` | `−0.767` | well-calibrated |
| `N = 7` | `3_15m` | `forecast_adj` | `0.054` | `0.045–0.065` | `−0.056` | `−0.839` | well-calibrated |
| `N = 15` | `3_15m` | `forecast_adj` | `0.044` | `0.036–0.054` | `+0.008` | `−0.778` | well-calibrated |
| `N = 20` | `3_15m` | `forecast_adj` | `0.045` | `0.037–0.055` | `+0.013` | `−0.762` | well-calibrated |
| `N = 40` | `3_15m` | `forecast_adj` | `0.054` | `0.045–0.065` | `−0.024` | `−0.795` | well-calibrated |
| `matched-7` | `3_15m` | `raw_len` | `0.059` | `0.050–0.071` | `−0.027` | `−0.664` | well-calibrated |
| `matched-7` | `outside` | `forecast_adj` | `0.057` | `0.048–0.068` | `−0.068` | `−0.283` | well-calibrated |

## 3. Exact calibrated power at nominal `p_feas ≤ 0.05` (`W_plant = 1,000`, `W_pool = 2,000`, `R_null = 499`, `T = 2,000`)

| Scenario | Band | Metric | First `N` ≥ 80% | Power (95% CI) | `eff_feas` | Power curve (`N7 / N14 / N20 / N30 / N45 / N60 / N100`) |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `A_10%` (15–120 s) | `all` | `forecast_adj` | `25` | `80.2% (78.4–81.9%)` | `−1.30 m` | `44% / 59% / 73% / 85% / 93% / 97% / 100%` |
| `A_10%` (15–120 s) | `all` | `raw_len` | `25` | `82.3% (80.6–84.0%)` | `−1.20 m` | `49% / 65% / 74% / 87% / 94% / 98% / 100%` |
| `A_20%` (15–120 s) | `all` | `forecast_adj` | `10` | `85.3% (83.7–86.8%)` | `−2.64 m` | `76% / 94% / 98% / 100% / 100% / 100% / 100%` |
| `A_20%` (15–120 s) | `all` | `raw_len` | `10` | `88.3% (86.9–89.7%)` | `−2.39 m` | `79% / 95% / 98% / 100% / 100% / 100% / 100%` |
| `A_30%` (15–120 s) | `all` | `forecast_adj` | `7` | `91.5% (90.1–92.6%)` | `−3.71 m` | `91% / 99% / 100% / 100% / 100% / 100% / 100%` |
| `A_30%` (15–120 s) | `all` | `raw_len` | `7` | `92.3% (91.1–93.4%)` | `−3.26 m` | `92% / 99% / 100% / 100% / 100% / 100% / 100%` |
| `A_20%` (15–120 s) | `3_15m` | `forecast_adj` | `60` | `85.4% (83.7–86.8%)` | `−2.39 m` | `33% / 42% / 52% / 64% / 76% / 85% / 96%` |
| `A_20%` (15–120 s) | `3_15m` | `raw_len` | **`45`** | `81.3% (79.6–83.0%)` | `−2.17 m` | `34% / 45% / 53% / 65% / 81% / 88% / 98%` |
| `A_30%` (15–120 s) | `3_15m` | `forecast_adj` | `25` | `80.5% (78.7–82.2%)` | `−3.49 m` | `46% / 63% / 73% / 86% / 94% / 98% / 100%` |
| `A_30%` (15–120 s) | `3_15m` | `raw_len` | `25` | `82.2% (80.5–83.8%)` | `−3.05 m` | `50% / 68% / 76% / 88% / 96% / 99% / 100%` |
| `B_1.5m` (100%) | `all` | `forecast_adj` | `35` | `83.3% (81.6–84.9%)` | `−1.00 m` | `33% / 50% / 63% / 79% / 90% / 95% / 100%` |
| `B_1.5m` (100%) | `all` | `raw_len` | `35` | `84.3% (82.6–85.8%)` | `−0.86 m` | `34% / 52% / 63% / 79% / 91% / 96% / 100%` |
| `B_3.0m` (100%) | `all` | `forecast_adj` | `10` | `86.2% (84.7–87.7%)` | `−1.99 m` | `72% / 92% / 98% / 100% / 100% / 100% / 100%` |
| `B_3.0m` (100%) | `all` | `raw_len` | `10` | `85.9% (84.3–87.4%)` | `−1.71 m` | `76% / 93% / 98% / 100% / 100% / 100% / 100%` |
| `B_1.5m` (100%) | `3_15m` | `forecast_adj` | `>100` | `79%` at `N = 100` | — | `20% / 27% / 29% / 38% / 50% / 57% / 79%` |
| `B_1.5m` (100%) | `3_15m` | `raw_len` | `100` | `80.8% (79.0–82.5%)` | `−1.34 m` | `21% / 27% / 32% / 41% / 53% / 62% / 81%` |
| `B_3.0m` (100%) | `3_15m` | `forecast_adj` | `35` | `84.8% (83.2–86.3%)` | `−2.78 m` | `41% / 51% / 65% / 79% / 91% / 96% / 100%` |
| `B_3.0m` (100%) | `3_15m` | `raw_len` | **`30`** | `82.2% (80.5–83.9%)` | `−2.46 m` | `41% / 57% / 68% / 82% / 94% / 98% / 100%` |

## 4. Issues caught before final scoring and verification

Two bugs/artifacts were caught on an initial pre-check run and fixed in the dated coding note (`0c728d51b` in [`plan.md`](../../experiments/t1229-feasible-null/plan.md)) before producing the tables above:

1. **Inverted `outside` filter in `score.py`:** the initial ternary predicate skipped `gap < near or gap >= far` when `invert = True`, making `outside` duplicate `3_15m` (`−0.826 min`). Fixed via `gap_in_band()` and locked with unit tests.
2. **Static two-pool finite-sample offset:** reusing a single fixed `(W_obs, W_ref)` pool pair across `T` trials at `N = 40` amplified random between-pool mean differences into false-alarm drift in opposite directions (`score.py` `W_obs = W_ref = 1,000`: `N = 40 3_15m FA = 0.035`, `eff_feas = +0.184 min`; `check.py` `W = 400`: `FA = 0.074`). Replacing this with per-trial leave-one-out disjoint draws from a single `W_pool = 2,000` (`800` in `check.py`) null pool eliminated the offset while keeping every observed world strictly outside its reference distribution.

**Verification:**
- Unit tests ([`test_score.py`](../../experiments/t1229-feasible-null/test_score.py)): `4/4 OK` (detects planted shift, LOO uniformity at `N = 40`, 480 s gap invariant, `gap_in_band` `3_15m` vs `outside`).
- Independent fresh-seed checker ([`check.py`](../../experiments/t1229-feasible-null/check.py), zero imports from `score.py`, `W_pool = 800`, `W_plant = 400`, `R_null = 499`, `T = 1,000`):
  - `mean 3_15m = −0.855 min` vs `mean outside = −0.230 min` (cf. `score.py`: `−0.780` vs `−0.215 min`).
  - `N = 20 3_15m FA = 0.050` (`eff_feas = −0.000 min`; cf. `score.py`: `0.045`, `+0.013 min`).
  - `N = 40 3_15m FA = 0.052` (`eff_feas = +0.001 min`; cf. `score.py`: `0.054`, `−0.024 min`).
  - `N = 20 A_20% all power = 0.982` (`eff_feas = −2.665 min`; cf. `score.py`: `98%`).

## Limits and next decisive test

- **Limits:** Simulation only — no empirical claim about sperm whale behavior. Templates inherit the dive density, group sizes, and tight-slot skew (`sw02_254`) of the seven `S429C` `MEASURED` dates; real future paired-tag dates could be less or more constrained. The `S429C` forecast pool is held fixed inside the planted worlds.
- **Next decisive test:** Apply this exact leave-one-out / feasible-null `same_minute()` procedure (preferring `raw_len` alongside `forecast_adj`, without rescoring the 10 spent dates) to **new independent paired-tag dates on measured clocks** — at least `10` dates for a `20%` prompt-stop test across all stops, or **`45` (`raw_len`) to `60` (`forecast_adj`) dates** for a confirmatory test of the exploratory `3–15 min` lead band.

## Sources and replay

- Reuses [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`) strictly as synthetic dive-schedule templates (via `experiments/companion-stop/companion_stop.py`).
- Exact commands:
  - `python3 -IB experiments/t1229-feasible-null/test_score.py -v`
  - `python3 -IB experiments/t1229-feasible-null/score.py /path/to/clall.txt`
  - `python3 -IB experiments/t1229-feasible-null/check.py /path/to/clall.txt`
- Plan & coding note: [`experiments/t1229-feasible-null/plan.md`](../../experiments/t1229-feasible-null/plan.md) (`352cd62c2`, `0c728d51b`).
