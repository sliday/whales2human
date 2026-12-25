# What is the whale doing during pre-pause rhythm irregularity (`|log r|`)? (`S06` IMU + `S429C` check)

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/irregularity-imu`
**Status:** Frozen before scoring (exploratory check on 21 reused `S06`/`S429C` Dominica tags across 12 dates; single-whale directional check on Azores `sw17_196a`).

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** Our contributor-branch check [`research/lateness-dose-response`](https://github.com/sliday/whales2human/tree/research/lateness-dose-response) (`7ab2a64f4`) showed that shorter pause-terminated next series on `S429C` are carried by **symmetric pre-pause rhythm irregularity `|ll_last| = |log(g[e-1]/med_pre)|`** (`−0.6140`, `−1.1179` to `−0.0836`, `60−/28+` of `88` tags), while signed lateness collapsed to `−0.0018`. Earlier, [T-1767 third/fourth plans](../late-click/plan-4.md) (`@boris-timofeenko`, `#1767`) found that *announced* (late) bottom pauses had **less** jerk (`−11.7%`) and turning (`−11.6%`) before the last click than abrupt pauses on these same 21 `S06` tags.
- **Shared encounters / prior viewing:** Reuses the 21 `S06` tags (`12` recording dates, `2014–2016` Dominica) aligned to `S429C` `clall.txt` (`26606776...`), as listed in [`experiments/late-click/move.py`](../late-click/move.py) — **exploratory, not independent confirmation**. Secondary directional check uses `sw17_196a` (Azores 2017, `S744A` / `S-AZORES-ECHO`, `pitch_data` at `25 Hz`, no vote).
- **Competing explanations & distinguishing observation:**
  1. **Active maneuvering / prey-search break:** irregular pre-pause click timing (`|ll_last|`) reflects rapid turning/tilting or acceleration right before the pause (`slope_tilt_pre > 0`, `slope_jerk_pre > 0`), and controlling for pre-pause IMU motion attenuates `|ll_last|`'s link to `next_len`.
  2. **Pre-pause calming / straight gliding:** higher `|ll_last|` accompanies *less* pre-pause body motion (`slope_tilt_pre < 0`, `slope_jerk_pre < 0`), extending T-1767's bottom-of-dive finding from signed lateness to symmetric irregularity.
  3. **Independent of body motion:** `slope_tilt_pre` and `slope_jerk_pre` sit near zero, and `|ll_last|` still predicts shorter `next_len` after controlling for `dtilt_pre` and `djerk_pre`.

## Whole method (fixed before scoring)

### 1. Tags, verification, and event definitions

- 21 `S06`/`S429C` paired tags (`12` recording dates `name[:6]`): `14_106a 14_106b 14_114a 14_114b 14_119a 14_119b 15_061b 15_078a 15_078b 15_078c 15_085a 15_090a 15_090b 15_090c 15_091a 15_091b 15_097a 15_100a 15_100b 16_103a 16_133a`.
- Verify `clall.txt` SHA-256 (`26606776...`) and every `.mat` file SHA-256 against [`experiments/inputs.sha256`](../inputs.sha256).
- Bottom-of-dive pause screen (identical to `lateness-dose-response`): drop non-finite `sss`, keep first of duplicate `sss`, `0.2 <= g <= 2.5 s` usual, `g[e] >= 3.0 s` pause, `e > 7`, `e + 1 < len(t)`, `runs[e-1] >= 21`, dive split `(g > 300.0) | (z[1:] < 50.0)`, `dmax >= 300.0 m`, `z[e]` and `z[e+1]` finite, `z[e] >= 0.8 * dmax`, `|vspeed| < 0.5 m/s` over `[t[e]-20, t[e]]`.
- Restrict to `nr >= 1` and `|ll_last| <= log(2.0)` where `ll_last = log(g[e-1] / median(g[e-6:e-1]))`. `end_kind` = `"record_end"` / `"buzz"` (`< 0.2 s`) / `"pause"` (`> 2.5 s`).

### 2. Compass-free IMU metrics (avoiding the 3 flipped-compass `S06` tags)

- **`tilt_rate` (deg/s, compass-free):** from unit body-tilt vector `u(t) = (sin(p), -sin(r)*cos(p), -cos(r)*cos(p))` (pitch `p`, roll `r` in radians), centered 1-second angular change (`k = round(fs)`): `arccos(clip(dot(u[k:], u[:-k]), -1, 1)) * 180 / pi`, padded at edges to length `N` (matching `move.py`).
- **`jerk` (g/s, compass-free):** `||Aw[n] - Aw[n-1]|| * fs` (zero-padded at index `0`).
- Windows around pause click `t[e]`: `before = [-2, 0] s`, `during = [0, +3] s`, `rest = [-12, -6] s`. Require all samples in `[t[e]-12, t[e]+3]` to be in bounds and finite (`pitch`, `roll`, `Aw`).
- Relative log changes (`eps = 1e-4`):
  - `dtilt_pre = log(mean(tilt_rate[before]) + 1e-4) - log(mean(tilt_rate[rest]) + 1e-4)`
  - `dtilt_dur = log(mean(tilt_rate[during]) + 1e-4) - log(mean(tilt_rate[rest]) + 1e-4)`
  - `djerk_pre = log(mean(jerk[before]) + 1e-4) - log(mean(jerk[rest]) + 1e-4)`
  - `djerk_dur = log(mean(jerk[during]) + 1e-4) - log(mean(jerk[rest]) + 1e-4)`
  (Sensitivity only: `dturn_pre` using full 3D rotation matrix with compass, matching `move.py`.)

### 3. Three primary tests (within-tag OLS, date-clustered Bonferroni 98.33% CIs)

- Cluster bootstrap over recording **date** (`name[:6]`, `12` dates, `10,000` draws, `random.Random(1767)`), two-sided Bonferroni quantiles `[0.025/3, 1 - 0.025/3]` (`[0.008333, 0.991667]`), leave-one-date-out (LODO) range, tag sign counts. Support floor: `>= 10` tags, `>= 6` dates, `>= 9,500` draws. Require `>= 15` qualifying pauses per tag.
  1. **Primary 1 (`slope_tilt_pre`):** all bottom pauses (`|ll_last| <= log 2`), `dtilt_pre ~ 1 + |ll_last| + ll_last`. Outcome = `coef(|ll_last|)`.
     - `more tilting` if CI lower `> 0` and est `>= +0.20`; `less tilting` if CI upper `< 0` and est `<= −0.20`; else `undecided`.
  2. **Primary 2 (`slope_jerk_pre`):** same events, `djerk_pre ~ 1 + |ll_last| + ll_last`. Outcome = `coef(|ll_last|)`.
     - `more jerk` if CI lower `> 0` and est `>= +0.20`; `less jerk` if CI upper `< 0` and est `<= −0.20`; else `undecided`.
  3. **Primary 3 (`next_len_abs_ll_after_imu`):** pause-terminated (`end_kind == "pause"`), `log(next_run) ~ 1 + |ll_last| + ll_last + log(run_pre) + log(g_pause) + dtilt_pre + djerk_pre`. Outcome = `coef(|ll_last|)`.
     - `survives IMU control` if CI upper `< 0` and est `<= −0.20`; `no -0.20 effect` if CI lower `> −0.20`; else `undecided`.

### 4. No-vote diagnostics

- `dtilt_dur` and `djerk_dur` slopes on `|ll_last|` and `ll_last` (movement *during* the click-free pause).
- Signed `ll_last` coefficients inside Primary 1 and Primary 2.
- `next_len` coefficient on `|ll_last|` **before** adding `dtilt_pre` and `djerk_pre` on the exact same `S06` subset, plus the `dtilt_pre` and `djerk_pre` slopes inside Primary 3.
- Discrete means by bin (`early < 0.98`, `even [0.98, 1.02]`, `announced (1.05, 1.40)`) for `dtilt_pre`, `djerk_pre`, `dtilt_dur`, `djerk_dur`.
- Compass-bearing `dturn_pre` slope on `|ll_last|` and `ll_last`.
- Out-of-archive `sw17_196a` (Azores 2017, `pitch_data` at `25 Hz`, `1` whale, no vote): `dpitch_pre ~ 1 + |ll_last| + ll_last` and `dpitch_dur`.

## Units, verification, and limits

- Single-whale biosonar timing and posture only; no caller/recipient assignment, no listener claim, no discovery/progress-bar change.
- Verify with unit tests (`test_score.py`) covering `tilt_rate` compass invariance, `jerk`, window slicing, and OLS recovery, plus an independent plain-Python checker (`check.py`, zero imports from `score.py`) reproducing Primary 1 and Primary 2 identically.
