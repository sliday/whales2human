# Frozen Plan · Stroke-Phase Gating and Short vs. Long Transit Pause Regimes (`S06` + `sw16_134ad` + `sw17_196a`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/pause-phase-and-duration`
**Stage:** Stage 3 (within-whale acoustic-motor timing; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing observations

- **Closest prior work:** Our sibling branch [`research/glide-pause-onset-order`](https://github.com/sliday/whales2human/tree/research/glide-pause-onset-order) (`9202aa1ee`) found **`PAUSE_LEADS_STROKE`** on `23` aligned Dominica `S06` tags (`745` onset / `731` resume pauses `> 5.00 s`, zero-filter-leakage windows): stroking stayed flat `1.2–5.0 s` before the last click (`odba +0.0206, p = 0.2138`; `dpitch −0.0038, p = 0.7709`; raw `|diff(pitch)| +0.0525, p = 0.0007`) and plunged `~40%` immediately after (`odba −0.5105`, `dpitch −0.5354`, `22/23` tags, `13/13` dates, `p = 0.0001`). Two sharp questions remained open:
  1. In unsmoothed `1 s` bins, raw pitch speed dipped inside **`[−1, 0) s`** right at the last click. Is pause onset **gated by a specific fluke-stroke phase** (echoing [T-1793](../../theories/current/click-stroke.md), where regular clicking stretches `1.3%` as the nose falls at `98°`), or does it start at **random stroke phase**?
  2. Long pauses (`> 8.0 s`, `G3` in `9202aa1ee`) showed a much smaller early-pause drop (`odba −0.2013` vs `−0.5105` across all `> 5.0 s`). Does **`(5.0, 8.0] s`** genuinely differ from **`> 8.0 s`** in stroking shutdown, baseline activity, depth, or body pitch?
- **Shared encounters:** Reuses Dominica `S06` v2 (`prh*.mat`, CC BY 4.0, compass-free `Aw`/`pitch`/`p` only) × `S429C` `clall.txt` (`23` aligned tags, `13` dates), adds previously excluded **`sw16_134ad`** (`sw16_134aprh13.mat`, per `T-1793` clock fix; unexposed in Iter 25 & 27) as an independent 24th-tag guard `G3`, and reuses out-of-archive Azores `sw17_196a` (`S744A` + `S-AZORES-ECHO`, CC0 1.0, `25 Hz` pitch) as `G4`. Zero listener claim.
- **Distinguishing predictions:**
  - **Phase gating:** `STROKE_PHASE_GATED` (strictly causal pre-onset stroke phase at `t_k` concentrates beyond active-click controls on the same legs, with leave-one-tag-out projected coherence `> 0.10`, `p_tag <= 0.01`) vs **`PHASE_INDEPENDENT_STOP`** (phase distribution matches active-click controls, ruling out strong stroke-cycle gating).
  - **Duration regime:** `LONG_LESS_GLIDE` (`in_drop_long - in_drop_short >= +0.15`, `p_tag <= 0.01` on both `odba` and `dpitch`) vs **`SAME_GLIDE_DEPTH`** (`|long - short| < 0.10` or `p_tag > 0.05` on both).

## Blinded inventory and checksums (zero IMU outcomes seen)

- `S429C` `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- `S06` v2 primary cohort (`23` tags, `13` dates; excl. `sw16_134a` misaligned and `sw15_078b` `0` dives):
  - **Short pauses `(5.0, 8.0] s`:** **`370` onset events** (`137` asc / `233` desc, `23` tags, `13` dates).
  - **Long pauses `> 8.0 s`:** **`375` onset events** (`135` asc / `240` desc, `23` tags, `13` dates).
- **24th-tag guard `sw16_134ad` (`G3`):** `16,025` clicks in `clall.txt` matched against `sw16_134aprh13.mat` (`fs = 12.5 Hz`, `corr = 0.99989`, `median |z - p| = 8.442 m`, consistent with the `8 m` pressure offset documented in `T-1793`).
- **Azores `sw17_196a` (`G4`):** `sw17_196a_data.mat` (`8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`), `sw17_196a_dive.mat` (`64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`), non-buzz onset events: **`50` short `(5.0, 8.0] s`** and **`49` long `> 8.0 s`**.

## Whole method (fixed before scoring)

### 1. Dive segmentation and event definitions

Identical to `9202aa1ee`: sort finite `(sss, z)` (`mergesort`), split at gaps `> 600.0 s`, retain `max_dive_z >= 200.0 m`, `i_max = argmax(z)`, `hi_z = 0.75 * max_dive_z`, transit mask `z <= hi_z`, require `>= 20` clicks and valid span `>= 60.0 s` per leg. An **onset event** is `[t_k, t_{k+1}]` with `dt > 5.00 s` and `15.0 s` contiguous active clicking (`dt <= 2.50 s`) immediately preceding `t_k` inside the same transit leg. Partition into **`short`: `5.00 < dt <= 8.00 s`** and **`long`: `dt > 8.00 s`**.

- **Matched active-click control events (for phase baseline):** On the exact same qualifying transit legs, every active click `t_j` with `dt[j] <= 2.50 s` and `15.0 s` contiguous active clicking immediately preceding `t_j` inside the leg (subsampled deterministically by index stride to at most `200` controls per tag? Even cleaner: take **all** eligible active clicks separated by `>= 2.0 s` within each leg — zero randomness, zero duplicate windows!).

### 2. Strictly causal stroke phase at `t_k` (zero post-`t_k` samples)

1. **Tag active stroke frequency `f_s` (Hz):** Once per tag, pool the longest contiguous active-clicking segments (`>= 30.0 s`, `dt <= 2.50 s`) in transit, detrend linearly, apply a Hann window, compute the FFT power spectrum over **`[0.08, 0.30] Hz`** (`T-1793` band), and pick the peak frequency `f_s` (`omega = 2 * pi * f_s`).
2. **Causal harmonic fit on `[t_k - 15.0, t_k]` (strictly `<= t_k`, ZERO future leakage):** Solve ordinary least squares for
   `pitch(tau) = c0 + c1 * tau + c_cos * cos(omega * tau) + c_sin * sin(omega * tau)` where `tau = t - t_k in [-15.0, 0.0]`.
   Let `amp = sqrt(c_cos^2 + c_sin^2)` and **`phi = atan2(-c_sin, c_cos)`** wrapped to `[0, 360°)` so that:
   - **`0°`:** nose-up peak (`pitch` maximum, `d(pitch)/dt = 0`)
   - **`90°`:** nose falling fastest (`d(pitch)/dt < 0`) — matches `T-1793`!
   - **`180°`:** nose-down trough
   - **`270°`:** nose rising fastest (`d(pitch)/dt > 0`).
   Skip event if `amp <= 0.005 rad` (`0.29°`) or segment non-finite.
3. **Phase-gating test statistics (equal-tag across `23` tags):**
   - For each tag `g`: complex mean of unit phasors `z_on[g] = mean(exp(i * phi_on))`, `z_ct[g] = mean(exp(i * phi_ctrl))`, and **control-adjusted excess vector `dz[g] = z_on[g] - z_ct[g]`**.
   - **Primary statistic `R_loto` (zero cherry-picking of preferred angle!):** Leave-one-tag-out projection of `dz[g]` onto the unit direction of `sum_{h != g} dz[h]`, averaged across tags! Positive `R_loto` means pause onsets cluster consistently at the **same** stroke phase across *different* whales/tags beyond active-click controls.
   - Also report raw `|mean_g(z_on[g])|`, `|mean_g(z_ct[g])|`, mean phase angle `arg(mean_g(dz[g]))` (deg), and per-tag Rayleigh `R_on[g] - R_ct[g]` (magnitude-only, detects phase clustering even if whales differed in preferred angle!).

### 3. Short `(5.0, 8.0] s` vs. long `> 8.0 s` onset kinematics (zero-filter-leakage)

Exact `9202aa1ee` zero-leakage `ma2` (`half_W = 1.0 s`, `W = 21` at `10 Hz`, `W = 25` at `12.5 Hz`, `W = 51` at `25 Hz`, `np.convolve`) with `B = [t_k - 15.0, t_k - 6.0]`, `P = [t_k - 5.0, t_k - 1.2]`, `I = [t_k + 1.2, t_k + 5.0]`:

- Primary paired tag contrast (**`long - short`**):
  - `d_in_odba = mean_tag(in_drop_odba_long) - mean_tag(in_drop_odba_short)`
  - `d_in_dpitch = mean_tag(in_drop_dpitch_long) - mean_tag(in_drop_dpitch_short)`
  - `d_in_raw = mean_tag(in_drop_raw_long) - mean_tag(in_drop_raw_short)`
- Mechanism diagnostics (**`long - short`** on baseline window `B = [t_k - 15.0, t_k - 6.0]`):
  - `d_base_odba = ln(mean_tag(odba_B_long) / mean_tag(odba_B_short))` (already calmer before long pause?)
  - `d_depth = mean_tag(p_B_long) - mean_tag(p_B_short)` (m)
  - `d_abs_pitch = mean_tag(|pitch_B_long|) - mean_tag(|pitch_B_short|)` (deg)
  - `d_v_abs = mean_tag(v_abs_B_long) - mean_tag(v_abs_B_short)` (m/s, `1.0 s` centered step)
  - `d_asc_frac = asc_frac_long - asc_frac_short`
- **Fine `0.2 s` unsmoothed timing profile (`[-2.0, +2.0] s` around `t_k`, zero smoothing!):** `20 × 0.2 s` bins of raw `dpitch_raw = |diff(pitch)| * fs` and `jerk = |diff(Aw, axis=0)|_L1 * fs`, relative to `B = [−15, −6] s`, reported separately for `short`, `long`, and `pooled` to locate the exact sub-second shutdown time.

### 4. Guards (no primary vote)

- **`G1`:** Ascent vs descent separately for BOTH `R_loto` phase and `long - short` duration contrast.
- **`G2`:** Standard `T-1793` `0.08–0.30 Hz` zero-phase bandpass (`butter(3)` + `sosfiltfilt`) + Hilbert phase at `t_k` (explicitly marked non-causal sensitivity!).
- **`G3`:** Unexposed 24th Dominica tag **`sw16_134ad`** (`fs = 12.5 Hz`, `W = 25`, `corr = 0.99989`, `8.442 m` offset).
- **`G4`:** Out-of-archive Azores **`sw17_196a`** (`50` short / `49` long non-buzz onset events, `25 Hz` pitch, `W = 51`).

### 5. Inference (seed `20261226`)

Equal-tag means across qualifying tags, two-sided sign-flip `p_tag` (`10,000` MC flips, or exact `2^N` if `N <= 16`), 95% tag-bootstrap CI (`2,000` resamples), plus date-clustered (`swYY_DDD`) sensitivity.

## Frozen decision rules (primary: `S06`, `23` tags)

### Phase verdict (`STROKE_PHASE_GATED` vs `PHASE_INDEPENDENT_STOP`)
- **`STROKE_PHASE_GATED`:** `R_loto >= 0.10` AND `p_tag <= 0.01` (two-sided sign-flip on `R_loto`), AND `mean_g(R_on[g] - R_ct[g]) > 0` with `p_tag <= 0.05`.
- **`PHASE_INDEPENDENT_STOP`:** `|R_loto| < 0.08` AND `p_tag > 0.05` (with `CI_hi < 0.15`), ruling out strong cross-whale stroke-phase gating.
- **`INCONCLUSIVE`:** otherwise.

### Duration-regime verdict (`LONG_LESS_GLIDE` vs `SAME_GLIDE_DEPTH`)
- **`LONG_LESS_GLIDE`:** `d_in_odba >= +0.15` (`p_tag <= 0.01`) AND `d_in_dpitch >= +0.15` (`p_tag <= 0.01`).
- **`SAME_GLIDE_DEPTH`:** `|d_in_odba| < 0.10` (or `p_tag > 0.05`) AND `|d_in_dpitch| < 0.10` (or `p_tag > 0.05`).
- **`INCONCLUSIVE`:** otherwise.

## Verification and limits

- `test_score.py`: verifies (1) **exact causal phase convention** (`0°` peak, `+90°` falling fastest, `180°` trough, `270°` rising fastest), (2) **zero future leakage** in causal harmonic phase (`pitch[t > t_k] += 1e6` leaves `phi` bit-identical!), (3) **planted phase-gated pause** yields `R_loto ≈ 1.0`, (4) **planted short-vs-long drop difference** recovers exact `long - short`, and (5) **zero smoothing leakage** in `0.2 s` `dpitch_raw` and `jerk` bins.
- `check.py` (zero imports from `score.py`): independent recomputation of `R_loto`, `mean_g(R_on - R_ct)`, `d_in_odba`, `d_in_dpitch`, `d_in_raw`, and `sw17_196a` `long - short` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 within-whale timing; zero listener claim).
