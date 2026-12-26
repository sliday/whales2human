# Frozen Plan · Do Transit Click Pauses Coincide with Passive Buoyancy-Driven Gliding (`S06` + `sw17_196a`)?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/transit-silent-glides-imu`
**Stage:** Stage 3 (within-whale biomechanics / transit acoustic-motor coupling; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** [T-2960](../../theories/current/s429c-ascent-descent-pause-asymmetry.md) (`#2960`) found higher click-pause fraction (`> 2.50 s`) on ascent than descent across 6 of 7 regions (Dominica flat at `−0.0034`, Azores `+0.0984`, Norway `+0.1131`). Our sibling branch [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) (`d0ea43e86`) showed **`98.9%`** of the Norwegian ascent pause excess (`+17.93` of `+18.12 pp`, `38` tags, `286` dives) and **`96.8%`** of Azores `sw17_196a` (`+32.14` of `+33.18 pp`, `20` dives) is pure acoustic silence rather than buzzes, slow clicks/codas, or detector omissions — and asked whether those silent intervals coincide with **passive buoyancy-driven gliding**. Related background: [T-1793](../../theories/current/click-stroke.md) (`click-stroke.md`).
- **Shared encounters:** Reuses unexposed Dominica `S06` v2 (`prh*.mat`, CC BY 4.0, 10 Hz IMU) paired with `S429C` `clall.txt`, plus out-of-archive Azores `sw17_196a` (`S744A` `sw17_196a_data.mat` + `S-AZORES-ECHO` `sw17_196a_dive.mat`, CC0 1.0, 25 Hz pitch/depth). Zero listener claim.
- **Distinguishing predictions:**
  - **`PASSIVE_SILENT_GLIDES`:** during `> 2.50 s` transit click pauses, compass-free stroking energy (`ODBA` and fluke-stroke pitch oscillation `dpitch_rms`) drops clearly below active clicking (`<= 2.50 s`) on the **same transit leg** (negative `delta_odba` and negative `delta_dpitch`).
  - **`ACTIVE_SWIM_SILENCING`:** stroking energy stays unchanged or higher during pauses (`delta_odba >= 0` or `delta_dpitch >= 0` / null), ruling out passive gliding as the main correlate of transit silence.

## Blinded inventory and exclusions (inspected before freezing; zero IMU outcomes seen)

- `S429C` `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- `S06` v2 (`27` `prh*.mat` files, CC BY 4.0): `25 / 27` overlap `S429C` `clall.txt`.
  - Excluded **`sw16_134a`**: misaligned (`fs = 12 Hz`, `corr = 0.1251`, `median |z - p| = 308.83 m`).
  - Excluded **`sw15_078b`**: `0` qualifying dives.
  - **Primary cohort: `23` aligned Dominica tags** (`fs = 10 Hz`, `corr = 0.9999–1.0000`, `median |z - p| = 0.05–8.31 m`, `100.0%` finite `Aw`/`pitch`/`p`), `88` qualifying dives (`85` descent legs, `78` ascent legs with `>= 5.0 s` pause and `>= 20.0 s` active samples).
  - Note: per `SOURCES.md`, `S06` compass (`head`, `Mw`) has known polarity errors on `106b/114b/119b`, so **this test is strictly compass-free** (`Aw`, `pitch`, and `p` only).
- `sw17_196a` (`S744A` `sw17_196a_data.mat` SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`; `S-AZORES-ECHO` `sw17_196a_dive.mat` SHA-256 `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`): `CLreg` is in **absolute tag seconds** (`(t - dive_start) * fs`, `fs = 25 Hz`, depth alignment `min = 0.935 m`, `max = 3.056 m`; relative `t * fs` gave `486 m` error). `20 / 27` qualifying dives (`20` desc, `20` asc non-buzz legs).

## Whole method (fixed before scoring)

### 1. Dive segmentation and transit intervals (exact corrected `T-2960` rule)

1. For each tag in `clall.txt`, sort finite `(sss, z)` by ascending `sss` (`mergesort`), split at raw-click gaps `> 600.0 s`, retain `max_dive_z >= 200.0 m`.
2. Let `i_max = argmax(z)` (first max). Descent `0..i_max`, ascent `i_max..n-1`. `hi_z = 0.75 * max_dive_z`.
3. Transit masks: `md = (z_d <= hi_z)`, `ma = (z_a <= hi_z)`. Valid consecutive intervals: `vd = md[:-1] & md[1:]`, `va = ma[:-1] & ma[1:]`.
4. Require `>= 20` transit clicks and valid interval span `>= 60.0 s` per leg.
5. Partition valid consecutive intervals into **pause** (`dt > 2.50 s`, `> 5.00 s` in `G2`) and **active** (`dt <= 2.50 s`).

### 2. Compass-free IMU / stroking signals (`S06` at `10 Hz`, `sw17_196a` at `25 Hz`)

Compute centered odd-length boxcar moving average `ma5(x)` with window **`W = 51`** at `10 Hz` (`5.1 s`) and **`W = 125`** at `25 Hz` (`5.0 s`), using edge-clamped padding (`np.pad(x, (half, half), mode="edge")`, exact `cumsum` window average of width `W` on every sample):

- **`odba` (`S06` only):** `sum(|Aw - ma5(Aw)|, axis=1)`.
- **`dpitch` (`S06` and `sw17_196a`):** `pitch - ma5(pitch)`. Window RMS: `sqrt(mean(dpitch^2))`.
- **`v_abs` (`S06` and `sw17_196a`):** `|p(i + k1) - p(i - k1)| / (2.0 * k1 / fs)` where `k1 = int(round(fs))` (`1.0 s` half-step, edge-clamped).

### 3. Within-leg contrasts (equal-tag mean over qualifying legs)

Map each valid interval `[t_k, t_{k+1}]` to sample indices `[ceil(t_k * fs), floor(t_{k+1} * fs)]` clipped to `[0, N - 1]` (subtracting `dive_start` for `sw17_196a`). Require at least **`5.0 s`** (`50` samples at `10 Hz`, `125` at `25 Hz`) of pause samples AND **`20.0 s`** (`200` at `10 Hz`, `500` at `25 Hz`) of active samples inside the leg:

- **`delta_odba = ln(mean(odba_pause) / mean(odba_active))`** (primary 1, `S06` pooled `asc + desc`)
- **`delta_dpitch = ln(rms(dpitch_pause) / rms(dpitch_active))`** (primary 2, `S06` pooled `asc + desc`)
- **`delta_v = mean(v_abs_pause) - mean(v_abs_active)`** (diagnostic, m/s)

Also report **ascent-only** and **descent-only** separately.

### 4. Guards (no primary vote)

- **`G1` (depth-matched within-leg `50 m` strata):** bin samples by `floor(p / 50.0)`. Keep strata holding `>= 2.0 s` of both pause and active samples. Compute stratum-level `ln(mean_p / mean_a)` (`odba`), `ln(rms_p / rms_a)` (`dpitch`), and `mean_p - mean_a` (`v_abs`), then take the pause-count-weighted average across qualifying strata within each leg.
- **`G2` (longer pauses `> 5.00 s` with `1.0 s` interior edge trim):** pause samples restricted to `[t_k + 1.0, t_{k+1} - 1.0]` for gaps `> 5.00 s` (vs active `<= 2.50 s`), excluding click-edge transients.
- **`G3` (mid-water `200 <= z <= 0.75 * max_dive_z`, `max_dive_z >= 350 m`):** removes shallow buoyancy-reversal zone.
- **`G4` (cross-dive correlation):** across tags with `>= 4` qualifying dives having both legs, Pearson `r` between `d_pause = pf_asc - pf_desc` and `d_odba_leg = ln(mean(odba_asc) / mean(odba_desc))`.
- **`G5` (out-of-archive Azores `sw17_196a`, `S744A` + `S-AZORES-ECHO`, no primary vote):** exact same within-leg `delta_dpitch` and `delta_v` (plus `G1` 50 m depth-matched) comparing **non-buzz** `> 2.50 s` pauses (excluding `buzz_start..buzz_end ± 1.0 s`) vs active clicking on pooled, ascent, and descent legs.

### 5. Inference (seed `20261226`)

- Equal-tag mean across qualifying legs; two-sided sign-flip `p_tag` (`10,000` MC flips, or exact `2^N` if `N <= 16`), 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
- Date-clustered sensitivity (`swYY_DDD` prefix average across tags sharing a date).

## Frozen decision rules (primary: `S06` pooled `asc + desc`, `23` aligned tags)

- **`PASSIVE_SILENT_GLIDES`:** `delta_odba <= -0.15` (`p_tag <= 0.01`), `delta_dpitch <= -0.15` (`p_tag <= 0.01`), AND both remain negative with `p_tag <= 0.05` in `G1` (50 m depth-matched), `G2` (`> 5.0 s`, trimmed), and `G3` (mid-water).
- **`ACTIVE_SWIM_SILENCING`:** BOTH `delta_odba > -0.05` (or `p > 0.05`) AND `delta_dpitch > -0.05` (or `p > 0.05`), with 95% CI upper/lower bounds ruling out large drops (`CI_lo > -0.15`).
- **`MIXED_OR_PARTIAL`:** at least one of `delta_odba`, `delta_dpitch` is clearly negative (`<= -0.05`, `p <= 0.01`), without meeting every `PASSIVE_SILENT_GLIDES` criterion (e.g., driven only by ascent or shallow depth).
- **`INCONCLUSIVE`:** otherwise.

## Verification and limits

- Unit tests (`test_score.py`): edge-clamped boxcar moving average vs naive loop, planted passive-glide pause (`0.2×` stroking → `ln(0.2) ≈ -1.609`), constant-stroking active pause (`≈ 0.0`), depth-matched `G1` removing a pure depth-gradient confound, double boundary-crossing zero false pauses.
- Independent checker (`check.py`, zero imports from `score.py`): recomputes `S06` primary (`pooled`, `asc`, `desc`), `G1` depth-matched `delta_odba`/`delta_dpitch`, and `G5` `sw17_196a` `delta_dpitch` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 biomechanics only, zero listener claim).
