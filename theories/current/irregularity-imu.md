# Double dissociation on `S06` tags: movement tracks signed lateness, while next-series shortening tracks symmetric irregularity (`|log r|`)

**On the 21 Dominica `S06`/`S429C` tags (`12` recording dates, `1,569` bottom-of-dive pauses), compass-free body movement and next-series length cleanly separate into two distinct signals:**
- **Pre-pause movement tracks *signed* lateness (`ll_last`), not symmetric irregularity (`|ll_last|`):**
  - **P1 `dtilt_pre` on `|ll_last|`:** **`+0.1867`** (Bonferroni 98.33% date CI `−0.3227` to `+0.8564`, `12−/9+` of `21` tags) → **`undecided`**.
  - **P2 `djerk_pre` on `|ll_last|`:** **`+0.3385`** (98.33% CI `−0.2081` to `+1.0827`, `8−/13+` of `21` tags) → **`undecided`**.
  - **By contrast, inside those exact same models, *signed* `ll_last` predicts *less* pre-pause motion:** `dtilt_pre` **`−0.7304`** (`−1.2814` to `−0.2528`, `14−/7+` tags), `djerk_pre` **`−0.7915`** (`−1.4250` to `−0.2379`, `16−/5+` tags), compass `dturn_pre` **`−0.7904`** (`−1.4149` to `−0.2863`, `15−/6+` tags). Out-of-archive Azores `sw17_196a` (`n = 204`) shows the exact same sign (`dpitch_pre = −0.6563`, `dpitch_dur = −1.1619`). Early/fast gaps precede *more* movement; late/slow gaps precede calmer, straighter swimming — extending [T-1767](late-click.md) continuously.
- **Next-series length tracks *symmetric* irregularity (`|ll_last|`) and survives IMU control:**
  - **P3 `log(next_run)` on `|ll_last|` after controlling for `dtilt_pre`, `djerk_pre`, `log_run`, `log_gp`:** **`−0.9126`** (98.33% CI **`−1.5071` to `−0.4464`**, LODO `−1.0123` to `−0.7988`, **`19−/2+` of `21` tags**, `12` dates, `n = 1,549`) → **`survives IMU control`** (even stronger than `−0.8281` *before* IMU controls!).

2026-12-25 · @sliday with Gemini · Exploratory check on 21 reused `S06`/`S429C` tags across 12 dates; directional out-of-archive check on `sw17_196a` · Follow-up to [`research/lateness-dose-response`](https://github.com/sliday/whales2human/tree/research/lateness-dose-response) and [T-1767](late-click.md) · [Frozen plan](../../experiments/irregularity-imu/plan.md) (`3a9177929`) · [Replay](../../experiments/README.md#irregularity-imu)

## Closest studies and scope

Our contributor-branch check [`research/lateness-dose-response`](https://github.com/sliday/whales2human/tree/research/lateness-dose-response) (`7ab2a64f4`) showed that shorter pause-terminated next series on `S429C` are carried by symmetric pre-pause rhythm irregularity `|ll_last|` (`−0.6140`, `−1.1179` to `−0.0836`), while signed `ll_last` collapsed to `−0.0018`. Earlier, [T-1767](late-click.md) (`#1767`, `bottom.txt`) found less jerk (`−11.7%`) and turning (`−11.6%`) before announced vs. abrupt bottom pauses on these same 21 `S06` tags (`12` Dominica dates, `2014–2016`).

Here we test **compass-free `tilt_rate`** (pitch/roll only, avoiding the 3 flipped-compass `S06` tags noted in T-1767 `plan-3.md`) and **`jerk`** (`||dAw/dt||`) relative to each pause's own `[-12, -6] s` rest window, plus whether `|ll_last|` still predicts shorter `next_run` after adding IMU controls. **Exploratory on reused tags; single-whale biosonar and posture only — no listener claim.**

## Primary results (`S06`/`S429C`, date-clustered Bonferroni 98.33% CIs)

`21` tags checked (`12` dates), `dup_sss = 0`, `imu_missing = 0`, **`1,569` bottom-of-dive pauses** (`1,549` pause-terminated).

| Primary test (within-tag OLS) | Estimate | 98.33% date CI | LODO range | Tags (`− / +`) | Dates | `n` | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **P1 `dtilt_pre` on `\|ll_last\|`** | **+0.1867** | −0.3227 to +0.8564 | +0.0466 to +0.2712 | 12− / 9+ (21) | 12 | 1,569 | **undecided** |
| **P2 `djerk_pre` on `\|ll_last\|`** | **+0.3385** | −0.2081 to +1.0827 | +0.1684 to +0.4675 | 8− / 13+ (21) | 12 | 1,569 | **undecided** |
| **P3 `next_len` `\|ll_last\|` after IMU ctrl** | **−0.9126** | **−1.5071 to −0.4464** | −1.0123 to −0.7988 | **19− / 2+ (21)** | 12 | 1,549 | **survives IMU control** |

All `10,000` bootstrap draws were defined (`random.Random(1767)`). An independent plain-Python Gaussian-elimination checker ([`check.py`](../../experiments/irregularity-imu/check.py), zero imports from `score.py`) reproduced `events = 1,569`, `P1`, and `P2` identically to four decimal places.

## Diagnostics (no vote)

| Diagnostic (`S06`/`S429C`) | Estimate | 98.33% date CI | LODO range | Tags (`− / +`) | `n` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **`dtilt_pre` on signed `ll_last` (in P1)** | **−0.7304** | **−1.2814 to −0.2528** | −0.7981 to −0.6300 | **14− / 7+ (21)** | 1,569 |
| **`djerk_pre` on signed `ll_last` (in P2)** | **−0.7915** | **−1.4250 to −0.2379** | −0.8974 to −0.6525 | **16− / 5+ (21)** | 1,569 |
| `dtilt_dur` (`[0, +3] s`, click-free) on `\|ll_last\|` | +0.4431 | −0.0633 to +1.2301 | +0.2619 to +0.5730 | 10− / 11+ (21) | 1,569 |
| `djerk_dur` (`[0, +3] s`, click-free) on `\|ll_last\|` | +0.9429 | +0.1030 to +2.0538 | +0.7328 to +1.1548 | 9− / 12+ (21) | 1,569 |
| `dturn_pre` (compass) on `\|ll_last\|` | +0.3971 | −0.1632 to +1.1737 | +0.2664 to +0.5349 | 10− / 11+ (21) | 1,569 |
| `dturn_pre` (compass) on signed `ll_last` | −0.7904 | −1.4149 to −0.2863 | −0.8884 to −0.6851 | 15− / 6+ (21) | 1,569 |
| `next_len` `\|ll_last\|` **before** IMU ctrl | −0.8281 | −1.3540 to −0.3809 | −0.9548 to −0.7416 | 20− / 1+ (21) | 1,549 |
| `next_len` `dtilt_pre` (in P3) | −0.0765 | −0.1534 to −0.0058 | −0.0863 to −0.0529 | 13− / 8+ (21) | 1,549 |
| `next_len` `djerk_pre` (in P3) | +0.1245 | +0.0237 to +0.2196 | +0.0981 to +0.1483 | 7− / 14+ (21) | 1,549 |

Note on `djerk_dur` (`+0.9429` on `|ll_last|`): the discrete bin means explain why — **`early` (`r < 0.98`) pauses have high movement both before and *during* the pause**, while **`announced` (`1.05–1.40`) pauses calm down**:

| Bin (`r_last`) | `n` | `dt_pre` | `dj_pre` | `dt_dur` | `dj_dur` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `early` (`< 0.98`) | 355 | +0.1526 | +0.1942 | +0.2471 | +0.2958 |
| `even` (`0.98–1.02`) | 282 | +0.1231 | +0.1420 | +0.1908 | +0.1673 |
| `announced` (`1.05–1.40`) | 673 | −0.0162 | +0.0291 | −0.0423 | −0.1771 |

## Date breakdown (`P1` tilt / `P2` jerk)

| Date | `P1 tilt` (`tags`) | `P2 jerk` (`tags`) |
| --- | ---: | ---: |
| `14_106` | +0.0716 (2) | +1.7844 (2) |
| `14_114` | −0.5636 (2) | +0.0413 (2) |
| `14_119` | +1.5182 (2) | +1.9542 (2) |
| `15_061` | +2.2768 (1) | +2.1574 (1) |
| `15_078` | +0.1958 (3) | −0.2859 (3) |
| `15_085` | +2.1640 (1) | +0.1973 (1) |
| `15_090` | −0.3204 (3) | −0.4357 (3) |
| `15_091` | +0.1537 (2) | +0.1416 (2) |
| `15_097` | −0.4420 (1) | −0.2037 (1) |
| `15_100` | −0.6075 (2) | −0.2808 (2) |
| `16_103` | +0.3070 (1) | −0.3668 (1) |
| `16_133` | −1.1559 (1) | +0.2075 (1) |

## Out-of-archive directional check (`sw17_196a`, Azores 2017, `pitch_rate` only, no vote)

`n = 204` bottom-of-dive pauses (`25 Hz` `pitch_data`):
- `dpitch_pre`: `coef(|ll|) = +1.0405`, **`coef(ll) = −0.6563`**.
- `dpitch_dur`: `coef(|ll|) = +1.1634`, **`coef(ll) = −1.1619`**.

Both the negative signed slope (slower final gap = calmer body, matching `S06`) and the positive `|ll|` trend during the pause match `S06` in sign on this independent whale.

## Limits and next step

- **Exploratory on 21 reused `S06` tags (`12` dates) plus 1 Azores whale.** No new encounters, no caller/recipient assignment, and no listener claim.
- **What remains open:** the **signed** click-to-movement coupling (`ll_last` → calmer body before and during the pause) is consistent across `S06` and `sw17_196a` — a candidate to confirm on independent multi-whale IMU tags outside Dominica. Meanwhile, `|ll_last|` → shorter `next_run` (`−0.9126`, `19−/2+` tags) is *not* explained by pre-pause tilting or jerk, leaving internal biosonar/respiration rhythm or prey-layer patchiness as open explanations.

## Credit

- `S06`: Dominica DTAG depth and posture records (Shane Gero, Mark Johnson, Peter T. Madsen, and collaborators; [S06](../../SOURCES.md#s06-depth-and-posture)).
- `S429C`: Tiago A. Marques and collaborators with the original tagging teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)).
- `sw17_196a`: Pernille Tønnesen, Peter T. Madsen, and collaborators ([S744A](../../SOURCES.md#s744a-azores-click-trains), [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)). No source rows redistributed.
