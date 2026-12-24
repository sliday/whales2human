# T-2630 · Global intra-train search acceleration and ensuing pause duration (`S429C`)

**Verdict: `NOT_SUPPORTED`** · Stage 3 (caller-side foraging-train acoustics across 7 global regions, `118` listed tags in `S429C`, zero listener claim) · [Frozen plan](../../experiments/global-train-acceleration-pause/plan.md) (`dc50cedc8`, committed and pushed before scoring) · [PR #2630](https://github.com/DenisSergeevitch/whales2human/pull/2630)

## Question

Following [T-2472](../current/s299r-search-to-buzz.md) (where intra-train search-click acceleration `ln(ICI_first) - ln(ICI_med)` was the strongest acoustic lead forecasting imminent feeding buzzes on Norway `S299R` pre-exposure baseline), does interior search-click acceleration (`ln_accel_interior = mean(ln g[0:3]) - mean(ln g[-4:-1])` and `ln_accel_2472 = ln(g[0]) - median(ln g[:-1])`, strictly excluding the final gap `g[-1]`) forecast:
1. **P1 (Primary):** Ensuing pause duration `ln(gap_after)` (`5.0 <= gap_after <= 600.0 s`) beyond train duration, click count, median interior log-ICI, end depth, vertical velocity, **and** [T-1767](../current/late-click.md)'s late-final-click ratio `ln(g[-1]) - med_ln_ici` across `7` global regions (`118` listed tags in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), after applying `experiments/next_click.py::usual()` uniformly so 2018–2021 buzz-listed tags match pre-2018 tags)?
2. **P2 (Secondary):** Short foraging pauses (`5.0–30.0 s`) vs long silences (`> 60.0 s`)?

## Result

**No (`NOT_SUPPORTED`).** Across `23,326` eligible regular search-click trains from `118` listed tags across `7` global regions, adding interior train acceleration **worsened** Leave-One-Region-Out (LORO) ridge forecasts of `ln(gap_after)` by **`−0.30%`** (`MSE0 = 0.404913 -> MSE1 = 0.406140`, `dMSE = −0.001228`, exact sign-flip `p = 0.9453`, improved on `1/7` regions — `Norway` alone at `+0.08%`, and `0/6` non-Norway regions). Leave-One-Tag-Out (LOTO, `117` tags with `>= 10` trains) gave **`−0.02%`** (95% tag-bootstrap CI `[−0.08%, +0.04%]`, `p = 0.7502`, `56/117` tags improved).

| Test | Trains (groups) | Baseline | Plus `X_add` | Gain (`base - full`) | Rel. / CI | Sign-flip `p` | Improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **P1 LORO** (7 regions, `5–600 s`) | `23,326` (`7`) | `0.404913` | `0.406140` | `−0.001228` | `−0.30%` | `0.9453` | `1 / 7` |
| **P1 LOTO** (`>= 10` trains/tag) | `23,325` (`117`) | — | — | `−0.000068` | `−0.02%` (`[−0.08%, +0.04%]`) | `0.7502` | `56 / 117` |
| **P2 LORO** (`<= 30 s` vs `> 60 s`, nats) | `22,820` (`7`) | `0.125731` | `0.126140` | `−0.000409` | — (`22,415` short) | `0.7266` | `2 / 7` |
| Circular-shift null (`500` shifts, P1) | `23,326` (`7`) | — | — | med `−0.000524` | `p95 = +0.000077` | `p_shift = 0.9820` | — |
| Within-train shuffled-interior placebo | `23,326` (`7`) | — | — | `+0.000031` | `+0.01%` | `0.1484` | — |
| **Non-Norway guard** (6 regions) | `20,518` (`6`) | — | — | `−0.001250` | `−0.33%` | `1.0000` | `0 / 6` |
| **Extended ceiling guard** (`<= 3600 s`) | `23,949` (`7`) | — | — | `−0.004708` | `−0.57%` | `1.0000` | `0 / 7` |

### Per-region LORO breakdown (P1)

| Region | Trains | `MSE0` | `MSE1` | `dMSE` | Rel. gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Azores` | 7,692 | `0.295487` | `0.296979` | `−0.001492` | `−0.50%` |
| `Delaware` | 554 | `0.471096` | `0.471291` | `−0.000195` | `−0.04%` |
| `Dominica` | 6,112 | `0.148131` | `0.148546` | `−0.000414` | `−0.28%` |
| `GoM` | 4,068 | `0.186951` | `0.186996` | `−0.000045` | `−0.02%` |
| `Kaikoura` | 706 | `0.804756` | `0.811306` | `−0.006551` | `−0.81%` |
| `Mediterranean` | 1,386 | `0.322102` | `0.322457` | `−0.000355` | `−0.11%` |
| `Norway` | 2,808 | `0.605865` | `0.605406` | `+0.000458` | `+0.08%` |

## Scope, limits, and next evidence

- This retires interior search-click acceleration (`ln_accel_interior`, `ln_accel_2472`, excluding `g[-1]`) as a global predictor of ensuing pause duration (`ln(gap_after)`) or `<= 30 s` vs `> 60 s` silences in `S429C` click lists beyond train kinematics and `T-1767`'s late-final-click ratio (with LOTO 95% CI `[−0.08%, +0.04%]`).
- In `S429C` after `usual()`, `>= 5.0 s` pauses pool feeding buzzes with non-buzz silences (and `98.2%` of `<= 30 s` vs `> 60 s` trains fall in the short class), so this does **not** directly refute `T-2472`'s Norway `S299R` `BUZZ` vs `RC` lead. Testing `T-2472` outside Norway requires multi-whale deployments with explicit `BUZZ` vs non-buzz pause annotations (e.g., audited DTAG audio outside Norway).

## Verification

- `experiments/global-train-acceleration-pause/score.py --self-test`: passed (`dMSE = +0.07833`, `+57.7%`, `p = 0.00781`, `7/7` regions on planted acceleration).
- `experiments/global-train-acceleration-pause/check.py` (independent pure-Python stdlib implementation, zero NumPy/SciPy/pandas, zero shared code): `INDEPENDENT_CHECK PASS (n=23326, regions=7, max_abs_diff=3.775e-15 < 1e-9)`.
- **RNG seeds:** `score.py` uses deterministic NumPy `default_rng` seeds `20261224` (LOTO sign-flip `p`, bootstrap 95% CI, and 500-shift circular-shift null) and `20261225` (shuffled-interior placebo).
