# T-1229's same-minute own-dive test is anti-conservative under feasible 480 s schedules — 3–15 min band reaches 9.4%–20.5% false alarms

**Do not collect new paired-tag dates expecting nominal `p ≤ 0.05` on [T-1229](companion-stop.md)'s same-minute own-dive test (`same_minute()`).** Generating `2,000` feasible 480 s-gap synthetic schedules per date across the seven `S429C` `MEASURED` templates (**zero real dates rescored**) reveals a built-in negative bias even when **no whale responds**:
- **`all` stops:** constant null bias **`−0.41 min`**. False-alarm rate is `4.3%` at matched-7 (`0.035–0.053`, `well-calibrated` at small `N`), but climbs to **`9.6%` at `N = 20`** (`p_05 = 0.030`) and **`15.2%` at `N = 40`** (`p_05 = 0.016`)!
- **`3 to 15 min` band (T-1229's pre-named lead band):** constant null bias **`−0.83 min`**. False-alarm rate is already **`9.4%` at matched-7** (`0.082–0.108`, **`anti-conservative`**, `p_05 = 0.026`; independent `check.py`: **`10.2%`**), rising to **`15.5%` at `N = 20`** (`p_05 = 0.010`) and **`20.5%` at `N = 40`** (`p_05 = 0.006`)! The bias appears in **raw dive length** too (`−0.69 min`, `FA = 8.8%` at matched-7), so it comes from the **480 s schedule constraint itself**, not the forecast model.
- **Required new paired-tag dates for ≥80% power** (calibrated at `p ≤ p_05(N=20)`, a conservative lower bound on the true sample size needed when `N > 20`): for a `20%` prompt stop (`Model A`), **`14` dates** (`all`, `cal 0.030`) vs. **`60` dates** (`3–15 min`, `cal 0.010`, vs. `35` at inflated nominal `0.05`) — substantially higher than the earlier `10–35` date estimate.

2026-12-25 · @sliday with Gemini · Simulation & study-design calibration (**zero real-date rescoring**) · Directly answers open request in [T-1229](companion-stop.md#what-would-settle-it), [T-2703](listener-summary.md#what-would-settle-it), and [T-2805](chance-summary.md) · [Frozen plan](../../experiments/t1229-feasible-power/plan.md) (`02c26cf81`) · [Replay](../../experiments/README.md#t-1229-feasible-power)

## Scope and why this matters

Following `@gulldan`'s feasible-shuffle correction ([`#2896`](https://github.com/DenisSergeevitch/whales2human/pull/2896), [`experiments/companion-stop/review.md`](../../experiments/companion-stop/review.md)), three repository pages asked to (1) **calibrate the false-alarm rate of `same_minute()`** and (2) **recalculate required new paired-tag dates for schedules obeying the 480 s rest gap**.

This study uses the seven `S429C` `MEASURED` templates (`sw02_254`, `sw14_119`, `sw15_061`, `sw15_078`, `sw15_091`, `sw18_140`, `sw21_215`) strictly to build synthetic feasible null and planted worlds (`fitted()`, asserting zero 480 s overlaps on every world). **Zero observed scores or p-values on the 10 real dates are computed or printed.**

## Date-level yield in feasible null worlds (`forecast_adj`)

| Stop band | Mean cases / date | Median | `P(≥1 case)` | `P(≥3 cases)` |
| --- | ---: | ---: | ---: | ---: |
| `all` | 4.75 | 5.0 | 0.997 | 0.884 |
| `3–15 min` | 1.57 | 1.0 | 0.902 | 0.149 |
| `outside` (`<3` or `≥15 min`) | 3.19 | 3.0 | 0.969 | 0.628 |

## Question 1 — Null false-alarm calibration (nominal `α = 0.05`, `W_null = 2,000`/date, `T = 2,000` trials)

| Design | Band | Metric | `FA` (`p ≤ 0.05`) | 95% Wilson CI | Mean null effect | `p_05` | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| matched-7 | `all` | `forecast_adj` | 0.043 | 0.035–0.053 | −0.415 min | 0.058 | well-calibrated |
| `N = 7` | `all` | `forecast_adj` | 0.050 | 0.041–0.060 | −0.404 min | 0.052 | — |
| `N = 15` | `all` | `forecast_adj` | **0.080** | 0.068–0.092 | −0.408 min | 0.036 | inflated |
| `N = 20` | `all` | `forecast_adj` | **0.096** | 0.083–0.109 | −0.409 min | **0.030** | inflated |
| `N = 40` | `all` | `forecast_adj` | **0.152** | 0.137–0.169 | −0.407 min | 0.016 | inflated |
| matched-7 | `all` | `raw_len` | 0.042 | 0.034–0.051 | −0.346 min | 0.058 | well-calibrated |
| **matched-7** | **`3–15 min`** | **`forecast_adj`** | **0.094** | **0.082–0.108** | **−0.830 min** | **0.026** | **anti-conservative** |
| `N = 7` | `3–15 min` | `forecast_adj` | 0.111 | 0.098–0.126 | −0.860 min | 0.022 | inflated |
| `N = 15` | `3–15 min` | `forecast_adj` | **0.144** | 0.130–0.161 | −0.850 min | 0.012 | inflated |
| `N = 20` | `3–15 min` | `forecast_adj` | **0.155** | 0.140–0.172 | −0.822 min | **0.010** | inflated |
| `N = 40` | `3–15 min` | `forecast_adj` | **0.205** | 0.188–0.223 | −0.804 min | 0.006 | inflated |
| **matched-7** | **`3–15 min`** | **`raw_len`** | **0.088** | **0.077–0.102** | **−0.690 min** | 0.030 | **anti-conservative** |
| matched-7 | `outside` | `forecast_adj` | 0.035 | 0.027–0.043 | −0.190 min | 0.070 | borderline |
| matched-7 | `outside` | `raw_len` | 0.028 | 0.021–0.036 | −0.155 min | 0.080 | borderline |

**Independent verification ([`check.py`](../../experiments/t1229-feasible-power/check.py), fresh seed, `W = 500`/date, zero imports from `score.py`):**
- `matched-7 null all FA`: **`0.052`** (vs. `0.043`).
- `matched-7 null 3_15m FA`: **`0.102`** (vs. `0.094`).
- `N = 20 Model A 20% all power`: **`0.965`** (vs. `0.96`).

**Why the bias happens:** Under the 480 s rest feasibility constraint, a listener dive placed in a shorter start-to-start slot is **mechanically shorter** and still has a different chance of overlapping a companion stop in the `3–15 min` band than the listener's longer dives alive at that same minute. Pooling more dates averages down noise while keeping the **`−0.41 min` (`all`) / `−0.83 min` (`3–15 min`)** bias fixed — so nominal `p ≤ 0.05` rejects more often as `N` grows.

## Question 2 — Required new paired-tag dates for ≥80% power (`W_plant = 1,000`/date, `T = 2,000` trials)

> **Note:** The calibrated column applies `cal_cut = p_05(N = 20)` (`0.030` for `all`, `0.010` for `3–15 min`, `0.016` for `3–15 min raw_len`). For `N ≥ 40`, where `p_05` falls further (`0.016` for `all`, `0.006` for `3–15 min`), true calibrated date requirements are even higher than shown.

| Scenario | Band | Metric | ≥80% (nominal `0.05`) | ≥80% (`cal` cutoff) | Power curve (nominal `0.05`) |
| --- | --- | --- | ---: | ---: | --- |
| `A_10%` prompt stop | `all` | `forecast_adj` | 25 (`80.4%`, `−1.75 m`) | **35** (`84.2%`, `0.030`) | `N7:32% N14:56% N20:69% N30:86% N45:96% N60:99%` |
| `A_20%` prompt stop | `all` | `forecast_adj` | 14 (`88.2%`, `−3.02 m`) | **14** (`80.7%`, `0.030`) | `N7:62% N14:88% N20:96% N30:100%` |
| `A_20%` prompt stop | `all` | `raw_len` | 14 (`90.5%`, `−2.67 m`) | **14** (`85.5%`, `0.030`) | `N7:66% N14:91% N20:97% N30:100%` |
| `A_30%` prompt stop | `all` | `forecast_adj` | 7 (`81.9%`, `−4.24 m`) | **10** (`87.3%`, `0.030`) | `N7:82% N14:98% N20:100%` |
| **`A_20%` prompt stop** | **`3–15 min`** | `forecast_adj` | 35 (`85.5%`, `−3.24 m`) | **60** (`88.2%`, `0.010`) | `N7:39% N14:56% N20:65% N30:79% N45:91% N60:97%` |
| `A_20%` prompt stop | `3–15 min` | `raw_len` | 30 (`81.8%`, `−2.86 m`) | **45** (`84.4%`, `0.016`) | `N7:40% N14:56% N20:70% N30:82% N45:92% N60:97%` |
| `A_30%` prompt stop | `3–15 min` | `forecast_adj` | 20 (`81.2%`, `−4.19 m`) | **30** (`80.2%`, `0.010`) | `N7:50% N14:72% N20:81% N30:92% N45:98%` |
| `B_1.5m` shift (`100%`) | `all` | `forecast_adj` | 25 (`80.5%`, `−1.40 m`) | **35** (`84.5%`, `0.030`) | `N7:33% N14:57% N20:71% N30:85% N45:96% N60:99%` |
| `B_3.0m` shift (`100%`) | `all` | `forecast_adj` | 10 (`83.8%`, `−2.38 m`) | **14** (`86.5%`, `0.030`) | `N7:70% N14:92% N20:98% N30:100%` |
| `B_3.0m` shift (`100%`) | `all` | `raw_len` | 10 (`86.0%`, `−2.04 m`) | **14** (`90.0%`, `0.030`) | `N7:72% N14:93% N20:98% N30:100%` |
| `B_1.5m` shift (`50%`) | `all` | `forecast_adj` | 60 (`81.7%`, `−0.92 m`) | **80** (`85.7%`, `0.030`) | `N7:16% N14:28% N20:36% N30:53% N45:69% N60:82% N100:97%` |
| `B_1.5m` shift (`100%`) | `3–15 min` | `forecast_adj` | 45 (`82.0%`, `−2.52 m`) | **80** (`85.4%`, `0.010`) | `N7:32% N14:44% N20:54% N30:67% N45:82% N60:89%` |
| `B_3.0m` shift (`100%`) | `3–15 min` | `forecast_adj` | 20 (`81.5%`, `−3.59 m`) | **35** (`84.0%`, `0.010`) | `N7:51% N14:68% N20:81% N30:92% N45:99%` |
| `B_3.0m` shift (`100%`) | `3–15 min` | `raw_len` | 20 (`83.7%`, `−3.14 m`) | **30** (`84.9%`, `0.016`) | `N7:53% N14:71% N20:84% N30:94% N45:99%` |
| `B_3.0m` shift (`50%`) | `3–15 min` | `forecast_adj` | 60 (`89.4%`, `−2.41 m`) | **80** (`82.8%`, `0.010`) | `N7:31% N14:42% N20:52% N30:64% N45:79% N60:89%` |

## Practical recommendation before collecting new paired-tag dates

1. **Do not score new paired-tag dates with uncalibrated `same_minute()` at nominal `p ≤ 0.05`.** Always compare the observed `same_minute()` statistic against a **feasible 480 s-gap schedule null** (which centers out the `−0.41 min` / `−0.83 min` bias), rather than drawing uniformly over all alive dives without regard to schedule slots.
2. **Budget realistically:** for the pre-named `3–15 min` band, detecting a `20%` prompt stop at calibrated 80% power requires **`~60` new paired-tag dates** (not `10–35`), or **`~14–35` dates** if testing all qualifying stops together (`20%` vs `10%` prompt stop).
3. **Note on `raw_len`:** dropping the forecast model slightly *reduces* both bias (`−0.69` vs `−0.83 min`) and required dates (`45` vs `60` for `A_20%` `3–15 min`) — simpler and less noisy!

## Limits and credit

- Synthetic worlds inherit the dive density, group sizes, and clock-coverage structure of the 7 `S429C` `MEASURED` templates. New deployments with fewer overlapping dives or more gaps will need more dates.
- **No real-date rescoring, no discovery change, no progress-bar change.**
- Templates: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Tiago A. Marques and original tagging teams) via [T-1229](companion-stop.md) (`@gulldan`, `#1229`, `#2896`). No source rows redistributed.
