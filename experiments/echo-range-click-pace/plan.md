# Frozen Plan · Echo Range, Click Pace, and Pitch Mediation (`S744A`)

- **Branch:** `research/echo-range-click-pace`
- **Stage:** Stage 3 (single-whale acoustic-kinematic mechanism; `N = 1` Azores sperm whale `sw17_196a`, `27` dives, `24` with seafloor echo range)
- **Source:** [S744A](../../SOURCES.md#s744a-azores-click-trains) (`sw17_196a_data.mat`, Tønnesen et al. 2020, *Biology Letters*, CC0, pinned SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`). No raw data committed to Git.
- **Motivation:** Open tracks [T-1793](../../theories/current/click-stroke.md) (*"The Azores whale waits longer with its nose up... A whale with floor echoes in the sound: does the gap follow the echo within a stroke, and does the tie vanish in midwater?"*) and [T-1894](../../theories/current/scan-step.md) (*"Distance from echoes on tags with sound: a scan or a gaze?"*) identify direct echo range as a key untested mechanism behind click-pace variation and the pitch-to-ICI link.

## 1. Click Selection and Feature Definitions (Frozen)

For each dive `d` in `whale` (`dive_no = 1..27`):
1. Extract `CLclean` (click times in seconds), `bottom_dist` (seafloor echo two-way travel time in seconds), `echo_per_click` (count of detected prey echoes), `echo_max_dist` (max prey echo two-way travel time in seconds), `pitch_per_click` (body pitch in degrees), and `buzz_start`/`buzz_end` (buzz intervals in seconds).
2. Mark any click `i` whose time `t[i]` falls inside `[buzz_start[b] - 0.5, buzz_end[b] + 0.5]` for any buzz `b` in that dive as a buzz-adjacent click and **exclude** it (so we score regular foraging search clicks only).
3. Compute inter-click intervals `ICI[i] = t[i+1] - t[i]`.
4. A click `i` (`i >= 2`, `i <= N - 2`) is **eligible for P1a (seafloor echo forecast)** if:
   - Clicks `i-2, i-1, i, i+1` are all non-buzz-adjacent;
   - `ICI[i]`, `ICI[i-1]`, and `ICI[i-2]` are all finite and in `[0.25, 2.50] s` (regular search-click range);
   - `bottom_dist[i-1]` and `bottom_dist[i-2]` are finite and `> 0`;
   - `pitch_per_click[i]`, `pitch_per_click[i-1]`, and `pitch_per_click[i-2]` are finite.
5. Target variable: `y[i] = ln(ICI[i])` (the gap *after* click `i`).
6. **Baseline features `X0` (5 features, strictly causal at click `i`):**
   - `ln_ici_prev = ln(ICI[i-1])`
   - `d_ln_ici_prev = ln(ICI[i-1]) - ln(ICI[i-2])`
   - `pitch_curr = pitch_per_click[i]`
   - `pitch_prev = pitch_per_click[i-1]`
   - `d_pitch = pitch_per_click[i] - pitch_per_click[i-1]`
7. **P1a added features (strictly pre-click `i` seafloor echo range, 2 features):**
   - `bot_prev = bottom_dist[i-1]`
   - `d_bot_prev = bottom_dist[i-1] - bottom_dist[i-2]`
8. **P1b subset (prey-echo tracking):** Among P1a-eligible clicks where `echo_per_click[i-1] > 0` and `echo_max_dist[i-1]` is finite and `> 0`, test adding `echo_max_dist[i-1]` and `echo_per_click[i-1]` on top of `X0 + [bot_prev, d_bot_prev]`.

## 2. Models and Statistical Tests (Frozen)

- **Cross-validation:** Leave-one-dive-out (LODO) ridge regression (`alpha = 10.0`, features z-scored strictly on training dives, intercept unpenalized). Only dives with `>= 50` eligible clicks are scored.
- **Equal-dive weighting:** Primary summary metric is the mean across scored dives of per-dive `dMSE_d = MSE0_d - MSE1_d`, plus relative gain `rel_gain = mean(dMSE_d) / mean(MSE0_d)`, 95% dive-bootstrap CI (`2,000` resamples, seed `20260401`), and one-sided exact/Monte Carlo dive sign-flip `p`-value (`10,000` sign flips for `D > 16`, exact if `D <= 16`).
- **P2 (Pitch-to-ICI mediation by seafloor echo range):**
  - Within each eligible dive `d`, compute the OLS slope of `ln(ICI[i])` on `pitch_per_click[i]` (per `10 deg`):
    - Uncontrolled: `beta_pitch_raw(d)`
    - Controlling for `bottom_dist[i]`: `beta_pitch_ctrl(d)` (from `ln(ICI[i]) ~ 1 + pitch[i] + bottom_dist[i]`)
  - Compare `mean(beta_pitch_raw)` vs `mean(beta_pitch_ctrl)` across dives, and report the within-dive attenuation fraction `1 - mean(beta_pitch_ctrl) / mean(beta_pitch_raw)` and sign-flip `p`-value on the difference `beta_pitch_raw(d) - beta_pitch_ctrl(d)`.
  - Also split each dive at its median `bottom_dist` into **near-bottom** (`bottom_dist <= median`) and **midwater** (`bottom_dist > median`) and compare `beta_pitch_raw` and `dMSE` between the two regimes.

## 3. Falsification, Placebos, and Guards (Frozen)

1. **Within-dive circular-shift null (`500` shifts, seed `20260402`):** Shift `bottom_dist` (and `d_bot_prev`) circularly within each dive by a random offset in `[200, n_d - 200]` and re-run full LODO ridge. Compute `p_shift = (1 + count(null_dmse >= obs_dmse)) / 501`.
2. **Strictly-future `+50`-click placebo (matched subset):** On clicks where `i + 50` is also in the same dive with finite `bottom_dist[i+50]` and `bottom_dist[i+49]`, compare LODO `dMSE` of past `[bot_prev, d_bot_prev]` against future `[bottom_dist[i+50], bottom_dist[i+50] - bottom_dist[i+49]]`. If slow dive-phase autocorrelation drives the forecast, future `+50` will match or beat past `i-1`.
3. **Bottom-phase-only guard:** Restrict to clicks where `bottom_dist[i-1] <= 0.30 s` (within `~225 m` of the seafloor, removing gross descent/ascent depth trends) and re-run P1a LODO ridge.
4. **Self-test (`--self-test`):** Synthetic 24-dive dataset with planted echo-to-ICI coupling; verify positive LODO `dMSE`, `p < 0.01`, and `24/24` improved dives.
5. **Independent verification (`check.py`):** Zero-shared-code pure-Python stdlib implementation (using `scipy.io.loadmat` strictly to read the `.mat` container) reproducing eligible click counts, `MSE0`, `MSE1`, `dMSE`, and P2 mediation slopes to `< 1e-9`.

## 4. Decision Rules (Frozen)

Because `S744A` is a **single whale (`N = 1`, 24–27 dives)**, any positive result is strictly **single-whale exploratory** (cannot establish cross-whale generalization without multi-whale echo-range tags):
- **`SUPPORTED_SINGLE_WHALE_EXPLORATORY`:** P1a achieves `rel_gain >= +0.5%`, dive sign-flip `p < 0.01`, circular-shift `p_shift < 0.01`, beats the strictly-future `+50`-click placebo (`past_dmse > future50_dmse`), and remains positive (`dMSE > 0`, `p < 0.05`) in the near-bottom guard (`bottom_dist <= 0.30 s`).
- **`CONFOUNDED_DIVE_PHASE`:** P1a has `dMSE > 0` and `p < 0.01`, but fails the strictly-future `+50`-click placebo (`future50_dmse >= past_dmse`) or collapses in the near-bottom guard.
- **`NOT_SUPPORTED`:** Otherwise (including `rel_gain < +0.5%`, `p >= 0.01`, or `p_shift >= 0.01`).
