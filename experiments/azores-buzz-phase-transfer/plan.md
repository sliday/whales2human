# Frozen Plan · Independent Ocean-Basin Transfer: Do Azores Buzz Phases (`ramp_up` vs `plateau` vs `terminal`) Match Dominica `S590Z`?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/azores-buzz-phase-transfer`
**Stage:** Stage 3 (independent ocean-basin within-whale transfer; zero listener claim; `N = 1` male)
**Status:** Frozen before any kinematic or pause outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:** Our sibling branch [`research/s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics) (`bd5f728003`, `RAMP_UP_APPROACH_TRANSFERRED`) showed in Dominica **`S590Z`** (`DSWP 2014–2018` `3,452`b / `20` ind + `CETI 2024` `226`b / `9` units, females/social units) that:
  1. **`vertical_speed`:** `ramp_up > 0` (`+0.137 / +0.221 m/s`), `post_ramp < 0` (`−0.035 / −0.129 m/s`), **`diff (post − ramp) = −0.172 / −0.350 m/s`** (`p < 0.001` both).
  2. **`roll_speed`:** reverses to `post_ramp` (`+3.793°/s` vs `+0.674°/s`, `diff = +3.120°/s`, `p < 0.001` in DSWP; `+0.476°/s` in CETI).
  3. **Downstream `log1p(post_buzz_pause_s)` (DSWP 3-phase):** **`plateau` lengthens pause (`+0.0646`, `p < 0.001`)** while **`terminal` sharply shortens it (`−0.1421`, `p < 0.001`)**.
- **Independent target population:** **[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)** (`sw17_196a`, Tønnesen, Oliveira, Johnson & Madsen 2020, Dryad v1 CC0 1.0) — a **mature male in the Azores (North Atlantic)**, completely independent ocean basin and sex from Dominica `S590Z`! Zero listener claim.
- **Distinguishing predictions (zero tuning from Iteration 44):**
  - **Test 1 (primary verdict, `vertical_speed`):** `diff = β(z_log_post_ramp) − β(z_log_ramp) < 0`.
  - **Test 2 (secondary maneuvering proxy, `abs_dpitch_deg_s`):** `diff = β(z_log_post_ramp) − β(z_log_ramp) > 0`.
  - **Test 3 (secondary 3-phase pause split, `log1p(post_buzz_pause_s)`):** `β(z_log_plat) > 0`, `β(z_log_term) < 0`, `diff_term_minus_plat < 0`.

## Blinded inventory and SHA-256 checksums (zero kinematic/pause outcomes seen)

- `sw17_196a_buzz.mat`: SHA-256 `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2`.
- `sw17_196a_dive.mat`: SHA-256 `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`.
- `sw17_196a_data.mat`: SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`.
- `108` foraging buzzes (`108/108` strictly inside `diving[dive_no-1]`, `107/108` followed by `CLreg`, `fs = 25 Hz`, `pitch_data` in **degrees**).
- Blinded click-rate segmentation (`5-ICI` centered median, `75%` of `p90` click rate): `108/108` segmented cleanly (`duration` med `9.19 s`, `ramp_up` med `1.93 s`, `plateau` med `3.57 s`, `terminal` med `0.94 s`; near-zero `<= 0.05 s`: `ramp=0`, `plat=0`, `term=2`; **`corr(ramp, post_ramp) = −0.036`**, **`corr(plat, term) = 0.688`**).

## Whole method (fixed before scoring)

### 1. Click-rate 3-phase segmentation (zero kinematic input)

For each buzz `b` with sorted `CLbz` click times:
1. Keep strictly increasing click times (`ici = diff(cl) > 0`). Require `len(ici) >= 5`.
2. Centered 5-ICI median rate: `rate[i] = 1.0 / median(ici[max(0, i-2) : min(len(ici), i+3)])` at `t_mid[i] = 0.5 * (cl[i] + cl[i+1])`.
3. `thr = 0.75 * percentile(rate, 90)`. `hi = flatnonzero(rate >= thr)`.
4. `ramp_up = t_mid[hi[0]] - cl[0]`, `plateau = t_mid[hi[-1]] - t_mid[hi[0]]`, `terminal = cl[-1] - t_mid[hi[-1]]`, `post_ramp = cl[-1] - t_mid[hi[0]]`.
5. Keep `ramp_up > 0`, `post_ramp > 0`, finite `post_buzz_pause_s >= 0` for 2-phase models; additionally require `plateau > 0` and `terminal > 0` for 3-phase models (report exact exclusions).

### 2. Kinematics & post-buzz pause (`sw17_196a_dive.mat` + `sw17_196a_data.mat`)

Let `d = diving[dive_no - 1]`, `fs = d["depth_fs"]` (`25 Hz`), `bs = b["start"]`, `be = b["end"]`, `i0 = max(0, round((bs - dive_start) * fs))`, `i1 = min(len(depth), round((be - dive_start) * fs))`:
- `vertical_speed = mean(|diff(depth[i0:i1])| * fs)` (m/s).
- `abs_dpitch_deg_s = mean(|diff(pitch_deg[i0:i1])| * fs)` (°/s; note `pitch_data` is already in degrees).
- `speed_proxy = mean(|diff(depth[i0:i1])| * fs / max(|sin(deg2rad(pitch_mid))|, 0.25))` (m/s, `G2` guard).
- `pre_v = mean(|diff(depth[p0:p1])| * fs)` on `[bs - 10, bs - 2] s` (causal baseline check).
- `post_buzz_pause_s = min(CLreg[CLreg > be]) - be` (s).

### 3. Models & inference (seed `20261226`, `2,000` `dive_no`-cluster bootstraps)

Standardize `log_ramp`, `log_post_ramp`, `log_plat`, `log_term`, `depth`, and `log1p(post_buzz_pause_s)` (`ddof = 0`).
- **Primary (`dive_no` FE OLS via Frisch-Waugh-Lovell, clustered bootstrap by `dive_no`):**
  - Test 1: `vertical_speed ~ α_d + z_log_ramp + z_log_post_ramp + z_depth + z_log_pause` (`diff = post − ramp`).
  - Test 2: `abs_dpitch_deg_s ~ α_d + z_log_ramp + z_log_post_ramp + z_depth + z_log_pause` (`diff = post − ramp`).
  - Test 3: `log_pause ~ α_d + z_log_ramp + z_log_plat + z_log_term + z_depth` (`diff_term_minus_plat = term − plat`).
  - Also report `pre_v` causal check on `(z_log_ramp, z_log_post_ramp, z_depth, z_log_pause)`.

### 4. Guards (no primary vote)

- **`G1` (pooled OLS, no `dive_no` FE):** includes single-buzz dives dropped by demeaning; `dive_no`-clustered bootstrap.
- **`G2` (`speed_proxy`):** pitch-adjusted vertical speed (`|sin(pitch)|` floored at `0.25`).
- **`G3` (threshold sensitivity):** rerun Tests 1–3 with `0.65` and `0.85` of `p90` click rate.
- **`G4` (leave-one-dive-out):** min/max range of Test 1 `diff`, Test 2 `diff`, and Test 3 `diff_term_minus_plat`.

## Frozen verdict rules (Test 1 `vertical_speed`, `dive_no` FE)

- **`TRANSFERRED_TO_AZORES`:** `diff < 0` AND 95% dive-cluster CI `< 0` (`boot_p < 0.05`).
- **`SAME_SIGN_UNDERPOWERED`:** `diff < 0` AND 95% dive-cluster CI includes `0`.
- **`NOT_TRANSFERRED`:** `diff >= 0`.

## Verification and limits

- `test_score.py`: unit tests verifying (1) synthetic click-rate 3-phase segmentation, (2) exact `post_ramp == plateau + terminal`, (3) `dive_no` FE cluster bootstrap exact recovery, and (4) `verdict` logic.
- `check.py` (zero imports from `score.py`): independent recomputation of Test 1 `diff`, Test 2 `diff`, and Test 3 `diff_term_minus_plat` to `< 1e-9`.
- **Single-animal limit:** `N = 1` mature male (`sw17_196a`); establishes cross-basin consistency/divergence only, not population-level transfer.
- **No discovery or progress-bar change** (Stage 3 within-whale structure; zero listener claim).
