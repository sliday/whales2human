# Pre-registered plan: 3D spatial approach toward neighbor feeding buzzes on wide-baseline S09 arrays

- **Track:** `[NEW]` (will rename to `T-<PR#>` after draft PR is opened)
- **Parent:** Stage 4 Listener — [T01 · Dive intentions](../theories/current/dive-intention.md), [T02 · Shared rhythm](../theories/current/shared-rhythm.md), Whitehead et al. (2026, *Biol. Lett.* `doi:10.1098/rsbl.2026.0129`, credited in [S-PUB](../SOURCES.md#s-pub-published-findings))
- **Owner:** `@meowfield`
- **Source:** [S09 WhaleSonic](../SOURCES.md#s09-whalesonic) (Rychen et al., ETH Zurich 2026, CC BY 4.0, `doi:10.3929/ethz-b-000722140`)
- **Status:** Frozen BEFORE examining any audio, detections, tracks, buzzes, or outcomes from any of the 10 held-out recording dates.

## 1. Question and competing explanations

Whitehead et al. (2026) report that feeding success rises about fourfold from sperm whale groups of 10 to 50 and suggest acoustic local enhancement (hearing another whale feed), though the acoustic route was not measured. Prior S09 array work (`#29`, `#70`, `#87`, `#1030`, `#1064`) tested click-rhythm pace coupling rather than feeding buzzes or 3D movement, and prior buzz tests (`#95`, `#119`, `#148`, `#179`, `#228`, `#326`, `#375`, `#414`, `#508`, `#515`, `#1010`, `#1387`, `#1396`, `#1400`) used tag depth/IMU without horizontal 3D vectors toward the caller.

**Hypothesis (H1, acoustic local enhancement in 3D):** When a 4-buoy-localized foraging sperm whale (**A**) enters a rapid feeding buzz/creak (`ICI < 0.20 s`) on a wide-baseline S09 recording, a second independently 4-buoy-localized foraging sperm whale (**B**, separated by `100 m <= ||p_B - p_A|| <= 3000 m`) shifts its 3D trajectory toward A's buzz location over the causally reachable `20–60 s` window after sound arrival `t_arr_B`, beyond B's own prior 3D velocity vector (inertial persistence) and beyond matched non-buzz, pre-buzz, time-shifted, and swapped-date controls.

**Strongest competing explanations (H0):**
1. **Inertial persistence and shared drift:** B was already swimming toward A (or both drift with a common current / swim along the same fjord contour).
2. **Regression to the mean:** When B happens to be swimming away from A (`v_close_pre < 0`), random turns yield positive `Δv_close = v_close_post - v_close_pre` even with no cue. Controlled by LODO damped persistence `α * v_pre`, matched non-buzz moments on the same tracks, and shifted-time / swapped-date nulls.
3. **Shared prey patch / dive cycle:** Both whales independently respond to the same herring layer or depth zone. Controlled by requiring buzz-onset specificity (beating matched non-buzz regular-click moments on the same pair and date, and checking pre-buzz `[t_arr_B - 40, t_arr_B]` placebo).
4. **False tracks / echo / crowding artifacts:** Surface reflections, multipulse jitter, poorly conditioned endfire TDOA ridges, or crowded click bursts creating fake tracks or stolen buzzes. Controlled by leading-arrival doublet collapse, dual-solver `TRF` vs `L-BFGS-B` agreement, strict Jacobian GDOP gating, symmetric `>= 3/4` buoy buzz matching with 8-direction off-track crowd veto, and decoy-buoy (`Rec-D + 2.3 s`, `+7.1 s`) controls on every date.

## 2. Prediction time, units, and eligibility

- **Unit of independent inference:** Recording **date** (equal weight per qualifying date). Event, track-pair, and date counts are all reported separately.
- **Acoustic distinction:** Rapid feeding buzz / creak onset: `>= 5` consecutive ICIs `< 0.20 s` (pre-onset quietness: `< 5` ICIs `< 0.20 s` in `[t_buzz - 15 s, t_buzz - 1 s]`), anchored to a 4-buoy-localized regular-click track A (strict `4/4` clicks within `<= 20 s` of buzz onset).
- **Prediction time (strictly causal):** Sound emission time `t_emit_A` and arrival time at listener B: `t_arr_B = t_emit_A + ||p_B(t_arr_B) - p_A_buzz|| / c`. Pre-arrival trajectory `v_pre` uses **only** clicks in `[t_arr_B - 40 s, t_arr_B]`.
- **Outcome window:** `[t_arr_B + 20 s, t_arr_B + 60 s]` after sound arrival (causally reachable 20–60 s horizon). Evaluate B's Theil-Sen-smoothed 3D position `p_B_post` at the median click timestamp `t_mid_post` inside `[t_arr_B + 20, t_arr_B + 60]`, giving `Δt = t_mid_post - t_arr_B ∈ [20, 60] s` and effective velocity `v_post_eff = (p_B_post - p_B0) / Δt`.
- **Primary outcome (`Δv_close`, m/s):**
  `u_AB = (p_A_buzz - p_B0) / ||p_A_buzz - p_B0||`
  `Δv_close = (v_post_eff - v_pre) · u_AB` (positive = extra movement toward A's buzz location beyond B's prior 3D velocity vector).
- **Secondary outcomes (reported separately, never used to rescue primary):**
  - `Δv_close_xy`: 2D horizontal closing velocity shift (m/s).
  - `Δcos_θ`: horizontal heading alignment change toward A (`||v_pre_xy|| >= 0.2` and `||v_post_eff_xy|| >= 0.2 m/s`).
  - `Δz_err`: depth convergence relative to inertial projection (`|z_B_post - z_A_buzz| - |z_B_inert - z_A_buzz|`, negative = converged in depth).
  - LODO 3D position forecast RMSE change when adding `β_train * Δt * u_AB` (fit on other dates) to inertial persistence `p_B0 + v_pre * Δt` and damped persistence `p_B0 + α_train * v_pre * Δt`.
- **Strict sensitivity subsets (all pre-registered):**
  1. `4/4-only` buzzes (all 4 buoys detect `>= 5` consecutive ICIs `< 0.20 s`).
  2. `ICI < 0.15 s` rapid core buzzes (at least one ICI `< 0.15 s` and median buzz ICI `< 0.15 s`).
  3. High-precision 3D geometry (`sig_xy <= 25 m/ms` and `sig_z <= 30 m/ms`).
  4. Strict `min_pairwise_baseline >= 300 m` (excludes `2023-12-24`, whose shortest pair median is 294 m).

## 3. Detector, 3D solver, and tracker (fixed on dev `2024-01-01` only)

All parameters below were calibrated **solely** on `2024-01-01--17-01-42--00-25-39.hdf5` (metadata survey + click spectra + doublet spacing + TDOA drift residual + GDOP caustic check + decoy-buoy FPR). Zero behavioral approach outcomes were examined on any recording before freezing.

1. **Streaming & audio:** `Tetra-Top` at `100 kHz` on all 4 buoys (`Rec-A..D`) in `60 s` chunks (`±1 s` overlap padding) over a single persistent HTTP/1.1 keep-alive connection. Zero raw audio/HDF5/`.npy` retained after extraction; every decoded chunk SHA-256 is logged locally and archive SHA-256s are pinned in `experiments/s09-buzz-approach-archives.sha256`.
2. **Bandpass & peak picking:** Zero-phase 4th-order Butterworth `3–22 kHz` (`sosfiltfilt`), 15-sample (`0.15 ms`) RMS envelope, 1-s block median noise floor (floored at `0.5 ×` chunk median), `find_peaks(distance=800)` (`8 ms`), refined `kp = argmax(|y|)` within `±25` samples.
3. **Sperm-whale spectral filter (512-pt Hann FFT on raw `[kp-160 : kp+352]`):** `db(4-10 vs 10-20 kHz) > 2.0`, `db(max(4-10, 10-20) vs 20-40 kHz) > 10.0`, `db(1-4 vs 4-10 kHz) < 3.0` (consistent with `close-lead-plan.md`).
4. **Leading-arrival doublet collapse:**
   - Tracking clicks: `SNR >= 6.0`, keep first arrival with `min_gap = 25 ms`.
   - Extension/kinematics clicks: `SNR >= 4.0`, keep first arrival with `min_gap = 20 ms`.
   - Buzz clicks: `SNR >= 4.0`, keep first arrival with `min_gap = 15 ms`.
5. **4-buoy tracking & stitching:** `20 s` windows, `10 s` step; `20 ms` 3D TDOA bins (`|B|*|C|*|D| <= 2000` burst guard); `3×3×3` neighborhood; deterministic RANSAC (seed `0`, zero slope + 50 pairs spanning `>= 2 s`, max drift `4 ms/s`) + OLS linear refit; require `>= 6` unique-`t_A` clicks spanning `>= 4 s`, max residual `<= 3.0 ms`, RMS `<= 1.6 ms`, valid 3D midpoint solve (`resid <= 0.5 ms`, `agree <= 5.0 m`). Stitch across gaps `<= 90 s` when raw delay diff `<= 8 ms + 1.2 ms/s * dt` and extrapolated mismatch `< 30 ms`.
6. **Dual-solver 3D TDOA & stability gate:** Local Stereographic `(x, y)` centered at t=0 buoy centroid, `depth = -z` (positive down), buoy positions linearly interpolated at each buoy's arrival timestamp `t_i`, in-situ SVP median `c` (nearest-date cast if file has 0 casts).
   - **Solver 1 (TRF):** `scipy.optimize.least_squares(method='trf')`, 5 initializations, bounded `centroid ± 4000 m`, `depth ∈ [2, 500] m`.
   - **Solver 2 (L-BFGS-B):** `scipy.optimize.minimize(method='L-BFGS-B')`, 5 distinct initializations, same bounds.
   - **Required on every anchor (`p_A_buzz`, `p_B_pre0`, `p_B0`, `p_B_post`):**
     - `||p_TRF - p_LBFGSB|| <= 5.0 m`
     - `max_i |residual_i| <= 0.5 ms`
     - `10.0 m <= depth <= 450.0 m` (not boundary-clamped)
     - Jacobian 1-sigma sensitivity per 1 ms TDOA error: `sig_xy <= 50.0 m/ms` AND `sig_z <= 60.0 m/ms` (with 12-click smoothing, ~14–17 m 1-sigma; strict sensitivity tier: `sig_xy <= 25.0 m/ms` AND `sig_z <= 30.0 m/ms`)
     - Horizontal range from array centroid `<= 2500 m`.
   - **Kinematic sanity:** `>= 5` matched clicks spanning `>= 15 s` in each B window (`pre`: `[t_arr_B - 40, t_arr_B]`, `post`: `[t_arr_B + 20, t_arr_B + 60]`), Theil-Sen linear TDOA fit, `||v_pre|| <= 4.5 m/s`, `||v_post_eff|| <= 4.5 m/s`. For A's buzz position `p_A_buzz`, `>= 4` regular matched clicks in `[t_buzz - 30, t_buzz + 10]`.
   - **Track independence:** `100 m <= ||p_B0 - p_A_buzz|| <= 3000 m`, `max_k |d_A,k - d_B,k| >= 25 ms`, zero shared detections on any buoy across `[t_arr_B - 40, t_arr_B + 60]`.
7. **Track-anchored buzz detector with off-track crowd veto:**
   - Symmetric `>= 3 of 4` buoys detecting a `SNR >= 4.0`, `min_gap = 15 ms` click within `±5 ms` of track A's piecewise-linear interpolated delay curve `d_A(t)`.
   - Fresh onset: `>= 5` consecutive ICIs `< 0.20 s`, preceded by `< 5` ICIs `< 0.20 s` in `[t_buzz - 15 s, t_buzz - 1 s]`.
   - **Crowd veto:** Run the exact same matcher (matched to tier: `4/4` against `4/4`, `3/4` against `3/4`) on 8 off-track delay offsets `(±40 ms, ±40 ms, ±40 ms)` across `[t_buzz - 2 s, t_buzz_end + 2 s]`. Veto if **any** of the 8 offsets yields `>= 4` consecutive ICIs `< 0.20 s`.
   - **Refractory spacing:** At most 1 buzz per `(track A, track B)` pair per `60 s`.

## 4. Development vs held-out split and prior-use audit

All dates have `recs = [A, B, C, D]`, all 4 `Tetra-Top` channels present, `median_pairwise_baseline >= 396 m`, and `max_pairwise_baseline >= 522 m`. Prior S09 uses are listed honestly (no prior PR tested feeding-buzz 3D spatial approach).

| Split | Date | File | Span (s) | Min/Med/Max baseline (m) | c (m/s) | Prior S09 repo overlap |
| --- | --- | --- | --- | --- | ---: | --- |
| **DEV** (excluded) | 2024-01-01 | `2024-01-01--17-01-42--00-25-39.hdf5` | 0..1539 (25.6 m) | 536 / 741 / 981 | 1470.674 | PR #1030 short excerpt (pace) |
| **HELD-OUT** | 2023-12-07 | `2023-12-07--08-22-00--01-15-10.hdf5` | 0..4500 (75 m) | 459 / 879 / 1079 | 1474.9 | PR #29/#1030 short excerpt (pace) |
| **HELD-OUT** | 2023-12-11 | `2023-12-11--09-49-30--01-02-50.hdf5` | 0..2400 (40 m) | 820 / 1036 / 1362 | 1472.0 | None in PR #1030 |
| **HELD-OUT** | 2023-12-14 | `2023-12-14--10-49-51--00-47-34.hdf5` | 0..1800 (30 m) | 367 / 605 / 786 | 1474.3 | None in PR #1030 |
| **HELD-OUT** | 2023-12-24 | `2023-12-24--23-05-40--01-02-52.hdf5` | 0..3770 (62.8 m) | 294 / 420 / 659 | 1471.2 | PR #29/#1030 short excerpt (pace) |
| **HELD-OUT** | 2023-12-29 | `2023-12-29--17-12-53--01-55-12.hdf5` | 0..3600 (60 m) | 436 / 843 / 1073 | 1471.1 | `#68` 120 s excerpt; PR #1030 short excerpt |
| **HELD-OUT** | 2024-01-02 | `2024-01-02--18-17-17--01-06-01.hdf5` | 0..3960 (66 m) | 309 / 403 / 544 | 1470.674* | F01/PR #1030 short excerpt |
| **HELD-OUT** | 2024-01-04 | `2024-01-04--20-55-35--00-56-36.hdf5` | 0..3396 (56.6 m) | 600 / 780 / 1073 | 1467.9† | PR #1030 short excerpt (pace) |
| **HELD-OUT** | 2024-01-05 | `2024-01-05--11-30-00--01-15-50.hdf5` | 0..1800 (30 m) | 409 / 455 / 704 | 1468.1 | None in PR #1030 |
| **HELD-OUT** | 2024-01-08 | `2024-01-08--16-57-00--00-51-16.hdf5` | 0..2700 (45 m) | 339 / 396 / 522 | 1467.8 | PR #87/#1030 short excerpt |
| **HELD-OUT** | 2024-01-11 | `2024-01-11--08-00-48--04-35-27.hdf5` | 0..5400 (90 m) | 495 / 580 / 854 | 1469.0 | PR #29/#87/#1030 short excerpt |

`*` File has 0 SVP casts; uses nearest-date cast `2024-01-01` (`1470.674 m/s`).
`†` File has 0 SVP casts; uses same-day `2024-01-04--19-28-27` cast (`1467.9 m/s`).
Excluded wide-baseline candidates: `2023-12-18--10-18-00` (`Rec-B` lacks `Tetra-Top`), `2023-12-19--10-45-27` (3-in-line collinear array, poor 2D GDOP). Compact-baseline files (`< 390 m` median) excluded: `2023-11-30`, `2023-12-10`, `2023-12-11 (22:17)`, `2023-12-15`, `2023-12-18 (23:53)`, `2023-12-19 (21:55)`, `2023-12-21`, `2023-12-28 (17:08)`, `2024-01-12`. Total held-out span: **555.4 minutes (9.26 hours)** across **10 independent winter dates**.

*(If this initial 555.4-min cycle finishes `INCONCLUSIVE (underpowered)`, the remaining unexamined spans `2024-01-11` `5400..16527 s` and `2023-12-29` `3600..6912 s` are pre-designated for a potential Cycle 2 under a separate frozen addendum before reading those spans.)*

## 5. Controls and pre-registered verdict rules

- **Matched non-buzz control:** For every eligible pair `(A, B)` in each recording, sample non-buzz regular-click moments on A (spaced `>= 60 s` apart, no buzz run in `[t - 30, t + 10]`) scored with the exact same causal kinematics pipeline (`v_pre`, `v_post_eff`, `Δv_close`).
- **Pre-buzz / reverse-time placebo:** For every scored buzz event, evaluate `[t_arr_B - 40, t_arr_B]` relative to `[t_arr_B - 80, t_arr_B - 40]` toward `p_A_buzz` (tests whether B was already turning toward A before sound arrival!).
- **Shifted-time null:** 1,000 circular time-shifts of `(t_buzz_A, p_A_buzz)` relative to B tracks (or shifts of B query times by uniform random offset in `[90 s, L - 90 s]`, re-evaluating `Δv_close` on real non-overlapping track positions — fixed seed `20261222`).
- **Swapped-date control:** Pair each date's B trajectories with A buzz `(t_rel, p_A_buzz)` events from other held-out dates (in local array-centroid frame, modulo recording span).
- **Decoy-buoy control:** Shift `Rec-D` timestamps by `+2.3 s` and `+7.1 s` modulo recording length and run the full 4-buoy tracker + 3D solver + buzz detector on every held-out recording.
- **Damped-persistence baseline:** Fit `α ∈ [0, 1]` on non-buzz matched control events (leave-one-date-out) predicting `v_post_eff · u_AB ≈ α * v_pre · u_AB`.

**Frozen verdict rule (no post-hoc changes):**
- **Minimum support floor:** `>= 25` scored buzz-approach events across `>= 4` held-out dates (`>= 2` scored events per qualifying date). Below this floor -> **`INCONCLUSIVE` (underpowered)**.
- **`SUPPORTED`:** Support floor met **AND** all 6 hold: (1) equal-date mean `Δv_close >= +0.10 m/s`; (2) one-sided date sign-flip `p <= 0.05` and positive on `>= 75%` of qualifying dates; (3) beats matched non-buzz control, pre-buzz placebo, shifted-time null (`p <= 0.05`), and swapped-date control (`p <= 0.05`); (4) every leave-one-date-out mean `Δv_close > 0`; (5) LODO `p_B0 + v_pre*Δt + β_train*Δt*u_AB` reduces 3D position RMSE vs both inertial (`β=0`) and damped (`α_train`) persistence.
- **`FAILED`:** Support floor met **AND** (equal-date mean `Δv_close <= 0.0 m/s`, **OR** 95% date-cluster bootstrap CI upper bound `< +0.10 m/s`, **OR** fails to beat the matched non-buzz control or LODO inertial/damped persistence).
- **`INCONCLUSIVE`:** Either below support floor (underpowered) or ambiguous (between `SUPPORTED` and `FAILED`).

## 6. Independent verification and replay artifacts

- `experiments/s09_buzz_approach.py`: primary streaming + extraction + 3D tracking + scoring script (reuses `numpy`, `scipy`, `h5py`).
- `experiments/s09_buzz_approach_check.py`: zero-shared-code independent verifier (direct biquad/FFT filter, custom peak detector, independent Powell/Nelder-Mead 3D TDOA solver vs TRF, separate buzz/kinematics/permutation code).
- `experiments/s09-buzz-approach-rows.tsv`: derived event table (zero raw audio, zero absolute file paths, array-relative derived kinematics only).
- `experiments/s09_buzz_approach_replay_table.py`: `< 5 s` offline replay reproducing every score, null, CI, and leave-one-date-out number from the derived TSV without re-downloading archives.
- `experiments/s09-buzz-approach-archives.sha256`: full 64-char official SHA-256 checksums of all 11 HDF5 archive files plus `recording_overview.xlsx` and `SHA256SUMS.txt`.

## Post-review disclosure addendum (2026-12-22)

Lines 1–115 above are preserved verbatim as frozen at commit `fc67a8e71` before opening any held-out audio. Maintainership review of PR #1444 identified the following prior-use omissions, design limitations, and script-vs-plan departures, recorded here without altering the frozen Cycle 1 verdict (`0` scored buzz-approach pairs; `INCONCLUSIVE (underpowered)`):

1. **Missing `#85` prior-use overlap:** Prior S09 sound-path work in `#85` ([experiments/pulse-path.md](pulse-path.md), manifests `pulse_path.sha256`, `pulse_direction.sha256`, `pulse_early.sha256`) used the first `180 s` of 8 exact files listed in Section 4: the dev file `2024-01-01--17-01-42` (`Rec-B, D`) plus 7 held-out files — `2023-12-07--08-22-00` (`Rec-A, C`), `2023-12-24--23-05-40` (`Rec-B, D`), `2023-12-29--17-12-53` (`Rec-B, D`), `2024-01-02--18-17-17` (`Rec-A, C`), `2024-01-05--11-30-00` (`Rec-A, B`), `2024-01-08--16-57-00` (`Rec-A, C`), and `2024-01-11--08-00-48` (`Rec-B`). `#85` also used separate files on the remaining 3 dates (`2023-12-11--22-17-30`, `2023-12-14--01-07-10`, `2024-01-04--17-32-53`). Consequently, no date in this 10-date split was untouched by prior repository work (`2023-12-11--09-49-30` and `2023-12-14--10-49-51` were the only two files with no prior file-level excerpts in `#85` or `#1030`, and both shared dates with other files used in `#85`).
2. **Support floor cannot reach `p <= 0.05` at 4 dates:** With `4` qualifying dates, the smallest possible one-sided exact sign-flip `p`-value is `1 / 2^4 = 1/16 = 0.0625 > 0.05`, so the frozen 4-date floor could never satisfy the `SUPPORTED` rule. Any future cycle must require at least `5` qualifying dates (`1/32 = 0.03125 <= 0.05`).
3. **Uncalibrated event floor and listener multiplicity:** The `25`-event floor was not calibrated by a power calculation and counted `(caller A, listener B)` pairs rather than distinct buzzes (one buzz with three listeners counted as three events). With ~`15 m` anchor position error over `40 s` windows (~`0.9 m/s` per-event noise), `25` independent events at a true `+0.10 m/s` shift still yield a negative sample mean ~`29%` of the time (triggering `FAILED`). Any future cycle must set the floor from a power calculation on distinct buzzes.
4. **Frozen script (`s09_buzz_approach.py`) departures from the plan text:**
   - *Shifted-time null* (`lines 919–938`): draws up to `100` random offsets per buzz event (reseeded per date rather than `20261222`, not `1,000`) and evaluates `evaluate_pair_window` at the shifted query time `t_q`, which shifts A's position `p_A` as well rather than holding `p_A_buzz` fixed.
   - *Matched non-buzz controls* (`line 896`, `line 1175`): excludes only `all_buzzes` (buzzes that passed the quietness and crowd-veto filters), allowing crowd-vetoed or quietness-rejected buzzes to enter the non-buzz control pool; and `line 1175` averages non-buzz controls across all dates rather than matching the exact pairs and dates of scored buzzes.
   - *Sensitivity subsets*: the four pre-registered sensitivity subsets (`4/4-only`, `ICI < 0.15 s`, `strict_geom`, `min_base >= 300 m`) are scored in `s09_buzz_approach_replay_table.py` rather than inside `s09_buzz_approach.py`.
   - *Decoy stopping rate*: decoy-buoy counts (`+2.3 s`, `+7.1 s`) were logged without a pre-registered stopping rate; any future cycle must state one in advance.
   - *Chunk hashing*: `s09_buzz_approach.py` computes SHA-256 hashes of decoded audio chunks into a local manifest (`chunks.sha256`) without comparing them to an external chunk digest; only the full HDF5 archive hashes in `s09-buzz-approach-archives.sha256` match the official S09 `SHA256SUMS.txt`.
5. **Independent verification upgrade:** The initial checker read the primary script's cached clicks and verified only the single surviving control row without an independent click detector, buzz detector, or crowd veto. `experiments/s09_buzz_approach_check.py` has been replaced by an independent verifier (zero shared imports) with four modes: (a) `--mode offline` re-solves all `17` buzzes and `15` rejected pairs from committed arrival times and buoy geometry (`experiments/s09-buzz-candidates.tsv`, `experiments/s09-buzz-rejected-pairs.tsv`), (b) `--mode raw-audio` streams raw 100 kHz S09 HDF5 excerpts directly with an independent FFT-bandpass click detector, 4-buoy tracker, buzz detector, and 8-offset crowd veto (`9 of 17` buzzes found again, `B17/P15` not confirmed, control not reproduced [`-0.132` → `+1.182 m/s`], `0` passing buzz pairs; `P15`'s exclusion in the frozen run rests on the primary clicks), (c) `--mode p15-audio` directly checks `P15`'s `5060.302 s` `Rec-D` arrival in a `5 s` raw-audio slice, and (d) `--mode full-cache` checks cached clicks across all buzz-bearing dates.
6. **Decisive primary click-window export (2026-12-24):** In response to review requesting the click times for the 16 unchecked buzzes and the 6 zero-buzz dates (plus searched windows), all retained primary click windows around `B01–B17` and `CTRL1` (`63,937` Butterworth `3–22 kHz`, `SNR >= 4.0` rows in `s09-buzz-click-windows.tsv.gz`, SHA-256 `828b0234eab0cb3a4df14c28376c3da34dde7e9c9e9a816d7912b5924d00d2e7`), `1,901` 1 Hz centroid-subtracted buoy coordinates (`s09-buzz-nav-windows.tsv.gz`), `297` track fragments (`s09-buzz-tracks.tsv`), `1,338` delay nodes (`s09-buzz-track-nodes.tsv`), and the searched-window manifest (`s09-buzz-windows-searched.tsv`) are committed and checked offline in `--mode offline`. Primary click caches for the `6` zero-buzz dates (`2023-12-07`, `2023-12-11`, `2023-12-14`, `2024-01-04`, `2024-01-05`, `2024-01-08`, `18` track fragments) and dev date were not retained locally; no alternate automated-access S09 mirror under `5 GB` exists (`doi:10.3929/ethz-b-000722140` is hosted only on ETH's `libdrive.ethz.ch`, whose `robots.txt` sets `User-agent: * / Disallow: /`), so those 6 dates were not re-streamed.
