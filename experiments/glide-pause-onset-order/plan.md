# Frozen Plan · Does Fluke-Stroke Slowing Lead or Follow Transit Click Pauses (`S06` + `sw17_196a`)?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/glide-pause-onset-order`
**Stage:** Stage 3 (within-whale acoustic-motor timing; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** [T-2960](../../theories/current/s429c-ascent-descent-pause-asymmetry.md) (`#2960`) documented higher click-pause fraction (`> 2.50 s`) on ascent than descent across 6 of 7 regions. Sibling branch [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) (`d0ea43e86`) showed **`98.9%`** of the Norwegian ascent pause excess (`38` tags, `286` dives) and **`96.8%`** of Azores `sw17_196a` (`20` dives) is pure silence, and sibling branch [`research/transit-silent-glides-imu`](https://github.com/sliday/whales2human/tree/research/transit-silent-glides-imu) (`46855c287`) showed those transit pauses coincide with lower compass-free stroking (`delta_odba = −0.2339`, `delta_dpitch = −0.3066`, `23` Dominica `S06` tags; Azores `sw17_196a` `dpitch = −0.4573`). Neither tested **temporal order** around pause onset and click resumption. Related background: [T-170](../../theories/current/stroke-restart.md) examines paired Norwegian whales' 1-minute buzzes → stroke restart (different event, archive, and question).
- **Shared encounters:** Reuses Dominica `S06` v2 (`prh*.mat`, CC BY 4.0, `10 Hz` IMU) paired with `S429C` `clall.txt` (plus `S19A` coda timestamps solely for a blinded coda-exclusion guard), and out-of-archive Azores `sw17_196a` (`S744A` + `S-AZORES-ECHO`, CC0 1.0, `25 Hz` pitch/depth). Zero listener claim.
- **Why we pivoted off a coda-vs-non-coda split on `S06`:** Before freezing, a blinded overlap check (`±1.0 s`) matched `20 / 23` `S06` tags against `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`, parsing `Date` as `DD-MM-YYYY` to form `swYY_DDDx`). Only **`6 / 962` (`0.6%`)** transit pauses (`> 2.50 s`) overlapped any `S19A` coda — too sparse for a powered coda-vs-non-coda IMU contrast, while confirming `S06` transit pauses are `99.4%` coda-free.
- **Distinguishing predictions (strictly zero-filter-leakage windows across `t = 0`):**
  - **`STROKE_LEADS_PAUSE`:** fluking (`odba` and `dpitch_rms`) drops substantially *before* the last click `t_k` (`pre_drop <= −0.10`, `>= 50%` of the early-pause drop), and recovers *before* click resumption `t_{k+1}` — consistent with an anticipatory shift into passive gliding or a shared slow biomechanical state that shuts off clicking as stroking fades.
  - **`PAUSE_LEADS_STROKE`:** fluking remains near active baseline right up to the last click (`|pre_drop| < 0.05` or null) and drops sharply *after* clicking stops (`onset_step <= −0.10`) — consistent with clicking ceasing first and gliding following inside the pause.

## Blinded inventory and checksums (zero IMU outcomes seen)

- `S429C` `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- `S19A` `dswp-2014-2016-retagged-maor-2025.csv`: SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (`20` tags matched to `S06`; `6 / 962` pauses overlap a coda `±1.0 s`).
- `S06` v2 (`27` `prh*.mat` files, CC BY 4.0): excluded **`sw16_134a`** (misaligned, `fs = 12 Hz`, `308.83 m` error per `46855c287`) and **`sw15_078b`** (`0` qualifying dives). Primary cohort: **`23` aligned Dominica tags**, **`13` dates** (`swYY_DDD`). Strictly compass-free (`Aw`, `pitch`, `p` only).
  - Clean transit pauses `> 5.00 s` with `15.0 s` contiguous active clicking (`dt <= 2.50 s`, same transit leg): **`745` onset events** (`272` asc / `473` desc, `23` tags, `13` dates; `5` overlap `S19A` coda); **`731` resume events** (`282` asc / `449` desc, `23` tags, `13` dates; `4` overlap `S19A` coda).
  - Long-pause subset (`> 8.00 s`): **`375` onset events** (`135` asc / `240` desc, `23` tags, `13` dates), **`364` resume events** (`140` asc / `224` desc, `23` tags, `13` dates).
- Out-of-archive Azores `sw17_196a`: `sw17_196a_data.mat` (`S744A`, SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`), `sw17_196a_dive.mat` (`S-AZORES-ECHO`, SHA-256 `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`), `CLreg` in absolute tag seconds (`(t - dive_start) * fs`, `fs = 25 Hz`). Non-buzz pauses `> 5.00 s` (`buzz_start..buzz_end ± 1.0 s` excluded): **`105` onset events** (`39` asc / `66` desc, `24` dives), **`99` resume events** (`35` asc / `64` desc, `23` dives) before finite-sample filtering.

## Whole method (fixed before scoring)

### 1. Dive segmentation and event selection

1. Exact `T-2960` / `46855c287` dive segmentation: sort finite `(sss, z)` by ascending `sss` (`mergesort`), split at raw-click gaps `> 600.0 s`, retain `max_dive_z >= 200.0 m`, `i_max = argmax(z)`, `hi_z = 0.75 * max_dive_z`, valid consecutive intervals `vd = md[:-1] & md[1:]` (`va = ma[:-1] & ma[1:]`), require `>= 20` transit clicks and valid interval span `>= 60.0 s` per leg.
2. A **pause event** is a valid transit interval `[t_k, t_{k+1}]` with `dt = t_{k+1} - t_k > 5.00 s` (`> 8.00 s` in `G3`).
3. **Onset eligibility (`t = t_k`):** `t_k - 15.0 >= tl[0]` AND every interval overlapping `[t_k - 15.0, t_k]` (indices `j` from `searchsorted(tl, t_k - 15.0, 'right') - 1` to `k - 1`) has `dt[j] <= 2.50 s` and both endpoints in the transit mask (`m[j] & m[j+1]`).
4. **Resume eligibility (`t = t_{k+1}`):** `t_{k+1} + 15.0 <= tl[-1]` AND every interval overlapping `[t_{k+1}, t_{k+1} + 15.0]` (indices `j` from `k + 1` to `searchsorted(tl, t_{k+1} + 15.0, 'left') - 1`) has `dt[j] <= 2.50 s` and both endpoints in the transit mask (`m[j] & m[j+1]`).
5. For `sw17_196a`, also exclude any pause overlapping any buzz interval `[buzz_start - 1.0, buzz_end + 1.0]`, and require window bounds inside `[dive_start, dive_end]` and all pitch samples finite.

### 2. Short zero-leakage compass-free stroking signals

Compute centered odd-length boxcar moving average `ma2(x)` with **strictly `1.0 s` half-width**: **`W = 21`** (`half_W = 10` = `1.0 s`) at `10 Hz` (`S06`) and **`W = 51`** (`half_W = 25` = `1.0 s`) at `25 Hz` (`sw17_196a`), edge-clamped (`np.pad(x, (half, half), mode="edge")`).

- **`odba` (`S06` only):** `sum(|Aw - ma2(Aw)|, axis=1)`.
- **`dpitch` (`S06` and `sw17_196a`):** `pitch - ma2(pitch)`. Window RMS: `sqrt(mean(dpitch^2))`.
- **`dpitch_raw` (`G4`, literally zero smoothing/filter leakage):** `|pitch[i] - pitch[i-1]| * fs` (`rad/s`, first-difference angular speed; for window `S`, `mean(dpitch_raw[S])`).

### 3. Strictly non-leaking event windows (`1.2 s > 1.0 s = half_W`)

Map window `[a, b]` to sample indices `[ceil((a - offset) * fs), floor((b - offset) * fs)]` clipped to `[0, N - 1]` (`offset = 0.0` for `S06`, `dive_start` for `sw17_196a`). Because `half_W = 1.0 s` and the gap from `t = 0` is `1.2 s`, **zero samples in any pre-event window depend on any IMU sample at or after `t = 0`, and zero samples in any post-event window depend on any IMU sample at or before `t = 0`.**

- **Onset (`t = t_k`):**
  - Baseline `B = [t_k - 15.0, t_k - 6.0]` (`9.0 s`)
  - Pre-onset `P = [t_k - 5.0, t_k - 1.2]` (`3.8 s`, strictly before last click)
  - Early-pause `I = [t_k + 1.2, t_k + 5.0]` (`3.8 s`, strictly inside pause)
  - Per-event log ratios (skip event if any required mean/RMS `<= 0` or non-finite or window empty):
    - `pre_drop = ln(S_P / S_B)`
    - `in_drop = ln(S_I / S_B)`
    - `onset_step = ln(S_I / S_P) = in_drop - pre_drop`
- **Resume (`t = t_{k+1}`):**
  - Pre-resume `PR = [t_{k+1} - 5.0, t_{k+1} - 1.2]` (`3.8 s`, strictly inside pause)
  - Post-resume `PO = [t_{k+1} + 1.2, t_{k+1} + 5.0]` (`3.8 s`, strictly after first resumed click)
  - Post-baseline `RB = [t_{k+1} + 6.0, t_{k+1} + 15.0]` (`9.0 s`)
  - Per-event log ratios:
    - `pre_resume = ln(S_PR / S_RB)`
    - `post_resume = ln(S_PO / S_RB)`
    - `resume_step = ln(S_PO / S_PR) = post_resume - pre_resume`
- **Descriptive `1 s` bin profile (no primary vote):** equal-tag mean `ln(S_bin / S_B)` for `20` bins `[-15..+5]` around onset (and `ln(S_bin / S_RB)` for `[-5..+15]` around resume), reported in `results.json` and the summary table.

### 4. Guards (no primary vote except where required by decision rules)

- **`G1` (leg split):** `S06` ascent-only and descent-only separately.
- **`G2` (`S19A` coda-free only):** exclude any event whose pause `[t_k, t_{k+1}]` overlaps any `S19A` coda `[TsTo - 1.0, TsTo + Duration + 1.0]` (`Date` parsed as `DD-MM-YYYY` → `swYY_DDDx`).
- **`G3` (long pauses `> 8.00 s`):** exact same windows on `dt > 8.00 s` pauses (`375` onset / `364` resume).
- **`G4` (raw unsmoothed `dpitch_raw = |diff(pitch)| * fs`):** literally zero moving-average filter leakage, checking both `onset` and `resume` on `S06`.
- **`G5` (out-of-archive Azores `sw17_196a`, no primary vote):** exact same zero-leakage windows on non-buzz pauses `> 5.00 s` (`dpitch` and `dpitch_raw`), pooled, ascent, and descent; event-level and dive-clustered means.

### 5. Inference (seed `20261226`)

- Event values averaged within each tag, then equal-tag mean across qualifying tags.
- Two-sided sign-flip `p_tag` (`10,000` MC flips, or exact `2^N` if `N <= 16`), 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
- Date-clustered sensitivity (`swYY_DDD` average across tags sharing a date).
- For `pre_frac = mean_tag(pre_drop) / mean_tag(in_drop)` (computed on equal-tag means, avoiding noisy per-event ratios).

## Frozen decision rules (primary: `S06` pooled `asc + desc`, onset `> 5.00 s`)

- **`STROKE_LEADS_PAUSE`:** ALL of:
  1. `pre_drop_odba <= -0.10` (`p_tag <= 0.01`) AND `pre_drop_dpitch <= -0.10` (`p_tag <= 0.01`);
  2. `pre_frac_odba >= 0.50` AND `pre_frac_dpitch >= 0.50` (with `in_drop_odba <= -0.15` and `in_drop_dpitch <= -0.15`);
  3. `G2` (coda-free), `G3` (`> 8.00 s`), and `G4` (raw `dpitch_raw`) all remain negative (`pre_drop < 0`, `p_tag <= 0.05`).
- **`PAUSE_LEADS_STROKE`:** ALL of:
  1. `in_drop_odba <= -0.15` (`p_tag <= 0.01`) AND `in_drop_dpitch <= -0.15` (`p_tag <= 0.01`);
  2. BOTH `|pre_drop_odba| < 0.05` (or `p_tag > 0.05`) AND `|pre_drop_dpitch| < 0.05` (or `p_tag > 0.05`);
  3. `onset_step_odba <= -0.10` (`p_tag <= 0.01`) AND `onset_step_dpitch <= -0.10` (`p_tag <= 0.01`).
- **`GRADUAL_OR_MIXED`:** `in_drop_odba <= -0.15` (`p_tag <= 0.01`) AND `in_drop_dpitch <= -0.15` (`p_tag <= 0.01`), without meeting either pure criterion (e.g., partial pre-onset slowing `< 50%` alongside a sharp step at `t = 0`, divergence between `odba` and `dpitch`, or a guard failing).
- **`INCONCLUSIVE`:** otherwise.

## Verification and limits

- `test_score.py`: verifies (1) **zero filter leakage** (`ma2` + window index bounds strictly disjoint across `t = 0` by perturbing all samples `>= t_k` by `+1e6` and proving `P` is bit-identical!), (2) planted `STROKE_LEADS_PAUSE` synthetic event (`pre_frac == 1.0`), (3) planted `PAUSE_LEADS_STROKE` synthetic event (`pre_drop == 0.0`, `onset_step < 0`), (4) exact `G4` `dpitch_raw` and `S19A` coda-overlap exclusion, and (5) exact `resume` mirror.
- `check.py` (zero imports from `score.py`): pure-numpy/stdlib independent recomputation of `S06` primary onset/resume (`odba`, `dpitch`), `G4` (`dpitch_raw`), and `G5` (`sw17_196a`), verifying `max abs diff < 1e-9`.
- **No discovery or progress-bar change** (Stage 3 within-whale timing; zero listener claim).
