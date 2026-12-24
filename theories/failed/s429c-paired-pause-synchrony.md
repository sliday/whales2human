# T-2679 · Does a Companion's 30 s Foraging Pause Forecast a Paired Sperm Whale's Next Pause? (`S429C`)

- **Verdict:** **`NOT_SUPPORTED`** (frozen decision rule: across `8,235` aligned 30 s bins on all `8` verified `S429C` paired-tag dates, no causal lag-1 effect was detected: `pause_A(k)` gives `+0.309%` equal-date LODO MSE gain, 95% CI `[−0.304%, +0.971%]`, `p_date = 0.2578`, `p_shift = 0.1756`; excluding the sonar-exposed pair `sw19_241a/b` (`2,373` bins) gives `−0.019%`, `p_date = 0.9375`)
- **Stage & Reuse:** Stage 4 **exploratory reuse** of the same `8` paired `S429C` dates and clocks already tested in [T-429 next-click](next-click.md), which tested whether a partner's pause predicts the listener's pause within 15 s and failed. This analysis adds a continuous 30 s pause-fraction ridge forecast controlling for listener B's own prior pause fraction, median click pace, depth, and vertical velocity, plus concurrent (`k+1`) and strictly-future (`k+2`) placebos.
- **Frozen plan:** [experiments/s429c-paired-pause-synchrony/plan.md](../../experiments/s429c-paired-pause-synchrony/plan.md) (committed at `3b2d5db91` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s429c-paired-pause-synchrony/score.py) (`--self-test` PASS: AR(1) null `−0.045%`, planted lag-1 `+21.466%` vs `k+2` `+1.309%`, `p_shift = 0.0099`) · [check.py](../../experiments/s429c-paired-pause-synchrony/check.py) (pure-Python stdlib Gaussian elimination, 7/7 LODO evaluations verified, max abs diff `2.154e-14 < 1e-9`)

## 1. Motivation & Method

Using `S429C` `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`) and the canonical 8-date paired-tag clocks from `experiments/next_click.py::EXACT` + `known()` (splitting `sw15_078c` at `SKIP = 16346.25 s`), we applied `usual()` uniformly to every tag (so 2018–2021 buzz clicks are treated as pauses on the same footing as 2014–2015 tags) and removed exact-run shared clicks via `shared(run=4, tol=0.002, near=2.5)`. On aligned non-overlapping 30 s bins during simultaneous underwater foraging (`depth >= 100 m`, both whales active within `±60 s` of bin `k+1`), we tested whether companion A's foraging-pause fraction `pause_A(k)` (fraction of bin `k` occupied by gaps `> 2.5 s`) forecasts listener B's next pause fraction `pause_B(k+1)` beyond B's own prior state `M0 = [pause_B(k), pace_B(k), depth_B(k), vz_B(k)]` via Leave-One-Date-Out (LODO) ridge regression (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring `ddof = 1`).

**Sonar-exposure disclosure:** As noted in [T-429 next-click](next-click.md), pair `sw19_241a/b` comes from a sonar exposure experiment and supplies `2,373` of the `8,235` bins (`28.8%`). We report a post hoc 7-date rerun excluding `sw19_241` below.

## 2. Results (LODO Ridge `lambda = 1.0`)

| Cue / Analysis | Bins | Dates | `M0` MSE | `M1` MSE | Equal-Date `rel_gain` | Pooled `rel_gain` | Positive Dates | Mean `beta_A` | Exact `p_date` | Circular `p_shift` | 95% Date CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary: causal `pause_A(k)`** | 8,235 | 8 | 0.043808 | 0.043626 | **+0.309%** | +0.616% | 6/8 | +0.0788 | 0.2578 | 0.1756 | `[−0.304%, +0.971%]` |
| Placebo: concurrent `pause_A(k+1)` | 8,235 | 8 | 0.043808 | 0.043209 | +1.000% | +1.772% | 4/8 | +0.1169 | 0.1875 | 0.0020 | `[−0.435%, +2.382%]` |
| Placebo: strictly-future `pause_A(k+2)` | 8,235 | 8 | 0.043808 | 0.043276 | +0.954% | +1.574% | 5/8 | +0.0967 | 0.0703 | 0.0020 | `[+0.140%, +1.804%]` |
| Guard `G1`: `A >= 3` reg. clicks in `k` | 7,844 | 8 | 0.042714 | 0.042445 | +0.550% | +0.792% | 7/8 | +0.1078 | 0.0703 | 0.1717 | `[−0.031%, +0.990%]` |
| *Post hoc excl. sonar `sw19_241`: `A(k)`* | *5,862* | *7* | *0.034776* | *0.034774* | *−0.019%* | *+0.014%* | *5/7* | *+0.0152* | *0.9375* | *0.4132* | *`[−0.191%, +0.093%]`* |
| *Post hoc excl. sonar `sw19_241`: `A(k+1)`* | *5,862* | *7* | *0.034776* | *0.034703* | *+0.127%* | *+0.134%* | *3/7* | *+0.0402* | *0.4531* | *0.0020* | *`[−0.337%, +0.603%]`* |
| *Post hoc excl. sonar `sw19_241`: `A(k+2)`* | *5,862* | *7* | *0.034776* | *0.034703* | *+0.126%* | *+0.168%* | *4/7* | *+0.0377* | *0.4062* | *0.0060* | *`[−0.296%, +0.508%]`* |

## 3. Interpretation & Caveats

No lag-1 forecasting effect of companion A's prior 30 s foraging pause on listener B's next 30 s pause was detected (`+0.309%`, 95% CI `[−0.304%, +0.971%]`, `p_date = 0.2578`, `p_shift = 0.1756`). Although the 8-date concurrent (`+1.000%`, `p_shift = 0.0020`) and strictly-future (`+0.954%`, `p_shift = 0.0020`) placebos exceed the causal lag-1 estimate, neither passes the date sign-flip test (`p_date = 0.1875` and `0.0703`), and **most of the apparent synchrony disappears when the sonar-exposed pair `sw19_241a/b` (`2,373` bins) is removed** (`k`: `−0.019%`, `k+1`: `+0.127%`, `k+2`: `+0.126%`, all `p_date >= 0.40`).
