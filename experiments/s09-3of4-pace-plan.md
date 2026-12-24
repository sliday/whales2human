# Does 3-of-4 buoy continuation pace coupling hold across multi-hour wide-baseline S09 recordings?

@meowfield · 2026-12-22 · pre-registered plan · Parent: [T02 Shared rhythm](../theories/current/shared-rhythm.md) · Predecessor: [T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030)

## 1. Scientific question and hypothesis

[T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) tested whether one foraging sperm whale's 10-second echolocation pace shift forecasts a second whale's 10-second pace shift 4 seconds later on 4-buoy [S09 WhaleSonic](../SOURCES.md#s09-whalesonic) recordings. Its strict 4-buoy 3D closure seeding achieved `0` false decoy windows across all 23 runs, but requiring all four buoys continuously for 34 s on 8-minute slices left both cycles underpowered (`26` and `10` scored windows vs `100` required; negative savings `-0.024212` and `-0.002751`). Related tests: [T-1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) (BMH-7 bottom hydrophones, 104 windows / 9 dates, `-6.00%`, `p_shift = 0.992`, 4% power at `beta = 0.20`) and [T-1171](../theories/current/side-by-side.md) (Hawaii towed array, `<5%` pace following, `p = 0.19`, warning of a `+0.022` shared-recording tracker bias).

This study tests whether **initializing tracks strictly on 4-buoy 3D closure (`<= 2.0 ms`)** and **allowing bounded 3-of-4 buoy continuation during temporary single-buoy dropouts** across **multi-hour wide-baseline S09 recordings** reaches `>= 100` causally verified recipient windows across `>= 5` independent dates, and whether neighbor whale A's 10-second log-ICI shift then predicts recipient whale B's 10-second log-ICI shift 4 seconds later beyond B's own history, persistence, circular-shift permutations, reverse-time future-A placebos, and shifted-buoy decoy controls.

- **Acoustic distinction (cue):** Neighbor whale A's clipped 10-second log median ICI shift over two consecutive 10 s windows prior to decision time $t_0$:
  $$\Delta_A(t_0) = m_A([t_0 - 10,\; t_0)) - m_A([t_0 - 20,\; t_0 - 10)), \quad \tilde{\Delta}_A = \text{clip}(\Delta_A, -0.5, +0.5)$$
  where $m_k([t_a, t_b)) = \log(\text{median}\{\Delta t_i\})$ over valid track intervals in $[0.25, 2.00]\text{ s}$ with end click in $[t_a, t_b)$ and start click $\ge t_a - 2.0\text{ s}$ (requiring at least 3 valid intervals).
- **Prediction time:** $t_0 + 0.6\text{ s}$ (strictly causal single-pass online tracking using only clicks arriving at the reference buoy before $t_0$ plus propagation across the array for predictor and eligibility decisions; note outcome window `b3` is observed after `t0`).
- **Caller (A) and recipient (B):** Two distinct tracks initialized on strict 4-buoy 3D closure (`<= 2.0 ms`), separated by $\ge 35.0\text{ ms}$ in Euclidean 3-component TDOA space across their latest `<= 7` 4-buoy anchor clicks, with **strictly causal past-only eligibility at `t0`**: each track has $\ge 10$ past clicks before $t_0$, $\ge 6$ past 4-buoy anchor clicks before $t_0$ with latest 4-buoy anchor within $15.0\text{ s}$ of $t_0$, past 3D closure residual $\le 2.5\text{ ms}$, past median ICI in $[0.30, 1.80]\text{ s}$, fraction of 4-buoy clicks $\ge 0.40$ in each 10 s window (`a1`, `a2`, `b1`, `b2`, and outcome `b3`), and zero multi-buoy shared clicks ($\ge 2$ observed buoys within $\pm 3\text{ ms}$) in $[t_0 - 20, t_0)$. (Track-end longevity is NOT used for eligibility, avoiding post-$t_0$ selection bias.)
- **Behavior and horizon:** Recipient B's log median ICI change over $[t_0 + 4, t_0 + 14)$ relative to $[t_0 - 10, t_0)$:
  $$y_B(t_0) = m_B([t_0 + 4,\; t_0 + 14)) - m_B([t_0 - 10,\; t_0))$$
- **Unit of comparison:** One row per unique `(date, t0, tid_b)` on a non-overlapping 10 s grid (`step = 10 s`), selecting the single strongest eligible neighbor A deterministically by past `min_r`, then click count, then lowest `tid_a` (identical to T-1030). Recording dates are the cluster/exchangeable unit for cross-validation, bootstrapping, and permutation inference.
- **Expected direction (primary hypothesis):** **Positive coupling ($\beta_A > 0$)** — when A accelerates ($\Delta_A < 0$) or slows ($\Delta_A > 0$), B shifts in the same direction beyond B's own prior pace and trend.
- **Strongest competing explanations:**
  1. Recipient's own pace dynamics (persistence, mean reversion, dive trend): controlled by `M0 = (b2, db_prev)` and zero-parameter persistence (`y_hat = 0`).
  2. Shared slow environment / prey patch: tested by reverse-time future-A placebo (`[t0+14, t0+34)`, strictly after B's outcome window ends) and within-date circular-shift permutations of `da`.
  3. False tracks, track swapping, or single-buoy chance alignment during 3-of-4 continuation: controlled by strict 4-buoy initialization (`<= 2.0 ms`), bounded 3-of-4 continuation (`max_consec_3of4 = 4`, `last4_max = 12.0 s`, `min_frac4_win = 0.40`), exclusive margin `>= 0.06`, `>= 35 ms` TDOA separation, shared-click rejection, trimmed-track-end sensitivity, **standard shifted-buoy decoy (`Rec-C +3 s, Rec-D +7 s`) AND single-buoy shifted decoy (`Rec-B +5 s`) on every recording segment**.
  4. Far-field 3D range ill-conditioning: avoided by selecting wide-baseline deployments and requiring **both** independent 3D solvers (`least_squares` TRF and `L-BFGS-B`) to yield $\hat{\Delta}_{\text{causal}} \le 4.0\text{ s}$ and $|\hat{\Delta}_{\text{TRF}} - \hat{\Delta}_{\text{L-BFGS-B}}| \le 0.5\text{ s}$ for a window to enter the primary causally verified set.

## 2. Calibration disclosure (excluded from confirmation)

Only the already-spent [T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) calibration excerpt `2024-01-01--17-01-42--00-25-39.hdf5` (`[240, 720) s`, `dmin 510–541 m`, `dmax 934–1025 m`) was used to benchmark keep-alive streaming speed (`~3.9 MB/s`), `4-of-4` vs `ref+2-of-3` vs `any-3-of-4` continuation yield, and decoy controls. **No pace-coupling forecast scores were computed or inspected during calibration.** Key calibration findings:

- `4-of-4` baseline: `8` verified tracks, `34` windows, `0` (`C+3, D+7`) decoy windows, `0` (`B+5`) decoy windows.
- `any-3-of-4` (scanning all 4 buoys asynchronously): `15` tracks, `40` windows, `547` ambiguous clicks (vs `146` for `ref+2-of-3`), dropped due to high ambiguity and imputed reference timestamps.
- Unbounded `ref+2-of-3` (`last4 <= 25 s`, no `frac4` cap): `10` tracks, `41` windows, `0` (`C+3, D+7`) decoy windows, **but `2` false windows on single-buoy decoy (`B+5`)** (riding the 3 unshifted real buoys after 3 coincidental 4-buoy hits).
- **Selected bounded `ref+2-of-3` (`max_consec_3of4 = 4`, `last4_max = 12.0 s`, `min_frac4_win = 0.40`, `min_n4_track = 8`):** `13` verified tracks (`+62.5%` vs `4-of-4`), `35` windows, **`0` (`C+3, D+7`) decoy windows, AND `0` (`B+5`) single-buoy decoy windows**.

`2024-01-01` and `2023-12-15` (T-1030 development date) are **strictly excluded** from all held-out primary sets.

## 3. Data split and overlap audit (frozen before reading any held-out audio)

Source: [S09 WhaleSonic](../SOURCES.md#s09-whalesonic) (Rychen et al., ETH Zurich 2026, CC BY 4.0, DOI `10.3929/ethz-b-000722140`), calibrated 100 kHz `Tetra-Top` channels and 1 Hz `(x, y, z)` buoy tracks across `Rec-A..D`, nominal sound speed `c = 1469.1 m/s` from `bottom_hydrophones.yaml`. Full 64-character official archive SHA-256 checksums are pinned in [`experiments/s09-3of4-pace-archives.sha256`](s09-3of4-pace-archives.sha256). Only HDF5 metadata/tracks (no audio!) were inspected to verify wide baselines (`dmax >= 511 m`) and durations prior to freezing.

### Prior-PR overlap audit

Every segment below is **100% temporally disjoint** from all prior S09 PR excerpts we audited (`#29`: `0–180 s`; `#68`: `2023-12-29` `480–600 s`; `#85`: `0–180 s`; `#87`: `2024-01-11` `7200–7380 s` and `2024-01-08` `0–180 s`; `#608`: `600–720 s` on `12-11/09-49-30`, `12-15`, `12-29`, `01-04/20-55-35`; `#1030`: `480 s` slices listed below). **Honest independence limit:** six of the seven Wave-1 dates appeared in T-1030 at other timestamps (only `2023-12-11--09-49-30` was not touched by T-1030, which used compact `22-17-30`). Of the six shared dates, `2023-12-07`, `12-29`, `2024-01-04`, and `01-11` produced `0` scored windows in T-1030 (`2023-12-24` had 4, `2024-01-02` had 2). Whales recorded hours apart on the same date may include returning individuals; therefore this study tests **held-out disjoint multi-hour segments on S09's wide-baseline winter dates**, not transfer to an independent ocean/population.

### Wave 1 primary held-out set (7 dates, 12,240 s = 3.40 h)

| Date | HDF5 file | Segment `[start, end)` s | Dur s | Prior exclusions on file | Buoy baseline `dmin / dmax` (m) |
| --- | --- | --- | ---: | --- | --- |
| 2023-12-07 | `2023-12-07--08-22-00--01-15-10.hdf5` | `[180, 1500)` | 1320 | `[0,180)` #29/#85; `[2760,3240)` #1030 | 439–592 / 979–1204 |
| 2023-12-11 | `2023-12-11--09-49-30--01-02-50.hdf5` | `[840, 2340)` | 1500 | `[600,720)` #608 | 781–864 / 1303–1478 |
| 2023-12-24 | `2023-12-24--23-05-40--01-02-52.hdf5` | `[480, 2280)` | 1800 | `[0,180)` #29/#85; `[2400,2880)` #1030 | 279–328 / 533–824 |
| 2023-12-29 | `2023-12-29--17-12-53--01-55-12.hdf5` | `[1800, 3600)` | 1800 | `[0,180)` #85; `[480,720)` #68/#608; `[1200,1680)` #1030 | 288–684 / 1038–1097 |
| 2024-01-02 | `2024-01-02--18-17-17--01-06-01.hdf5` | `[1740, 3540)` | 1800 | `[0,180)` #85; `[1200,1680)` #1030 | 295–311 / 511–552 |
| 2024-01-04 | `2024-01-04--20-55-35--00-56-36.hdf5` | `[1740, 3360)` | 1620 | `[600,720)` #608; `[1200,1680)` #1030 | 595–618 / 1016–1130 |
| 2024-01-11 | `2024-01-11--08-00-48--04-35-27.hdf5` | `[4200, 6600)` | 2400 | `[0,180)` #29/#85; `[3600,4080)` #1030; `[7200,7380)` #87 | 417–519 / 774–939 |

Note: `recording_overview.xlsx` notes "Rec-B has two merged tracks" on `2024-01-11`; any clock seam breaks 4-buoy 3D closure `<= 2.0 ms` and is excluded automatically (and reported if detected).

### Wave 2 pre-registered reserve (executed ONLY if Wave 1 < 100 causally verified windows or < 5 dates; +9,780 s = 2.72 h)

| Date | HDF5 file | Segment `[start, end)` s | Dur s | Buoy baseline `dmin / dmax` (m) |
| --- | --- | --- | ---: | --- |
| 2023-12-07 | `2023-12-07--08-22-00--01-15-10.hdf5` | `[3240, 3840)` | 600 | 439–592 / 979–1204 |
| 2023-12-24 | `2023-12-24--23-05-40--01-02-52.hdf5` | `[2940, 3720)` | 780 | 279–328 / 533–824 |
| 2023-12-29 | `2023-12-29--17-12-53--01-55-12.hdf5` | `[3600, 5400)` | 1800 | 288–684 / 1038–1097 |
| 2024-01-04 | `2024-01-04--17-32-53--01-15-57.hdf5` | `[240, 2040)` | 1800 | 423–491 / 736–927 |
| 2024-01-08 | `2024-01-08--16-57-00--00-51-16.hdf5` | `[840, 2040)` | 1200 | 327–343 / 515–540 |
| 2024-01-11 | `2024-01-11--08-00-48--04-35-27.hdf5` | `[7500, 11100)` | 3600 | 417–519 / 774–939 |

If Wave 2 is triggered, Wave 1 and Wave 2 are combined into one pre-registered test (never peeking at Wave 1 coupling scores to decide whether to run Wave 2 — the trigger checks **count of causally verified windows and dates only**!).

## 4. Tracking and causal-verification specification (frozen)

- **Envelope & peak detection:** Same as T-1030 Cycle 2 — 4th-order Butterworth bandpass `1.5–12 kHz` (sperm whale) and `15–35 kHz` (high-frequency screen), 0.5 ms RMS (`FS_E = 2000 Hz`), continuous `zi` state across 120 s streaming chunks. Reference buoy `ref` chosen per segment as minimum median `env_sw` over the first 20 s (consistent with T-1030). Running 1 s causal background median, peak height `SNR >= 3.0`, min peak distance `25 ms`, spectral screen `10*log10(E_sw / E_vh) >= +6.0 dB` over `±5 ms`.
- **Track initialization (strict 4-buoy ONLY):** Top-K (`k <= 5`, min separation `15 ms`, `r >= 0.58`, `SNR >= 2.0`) per non-ref buoy within triangle delay bounds (`max_dist + 15 m` at `1450 m/s`), requiring `>= 2` non-ref buoys with `r >= 0.68` and `SNR >= 2.2`, all pairwise triangle bounds, AND exact 4-buoy 3D closure residual `<= 2.0 ms` (analytical Gauss-Newton prefilter polished with `scipy.optimize.least_squares` TRF in primary and `L-BFGS-B` in checker).
- **4-buoy continuation:** Last `<= 7` observed delays per buoy, `0.04 <= dt <= 45.0 s`, `min(r) >= 0.45`, `>= 2` buoys `r >= 0.65` and `SNR >= 2.0`, `|dtau| <= 6.0 ms` on all 3 non-ref buoys, no buoy-index collision (`<= 2` bins = `1 ms`), mean error `<= 8.0 + 0.25 * dt ms`.
- **Bounded 3-of-4 continuation (`ref + 2-of-3`):** Allowed only when track has `len >= 3`, `n4 >= 3`, `consec_3of4 < 4`, and `t_sec - last4_t <= 12.0 s`. Requires **both** matched non-ref buoys to satisfy `r >= 0.62`, `SNR >= 2.2`, `|dtau| <= 5.5 ms`, pairwise triangle bound between the two matched non-ref buoys, and mean error `<= 6.0 + 0.20 * dt ms`. Strictly prioritizes 4-buoy candidates over 3-of-4 candidates; rejects ambiguous clicks with top-2 score margin `< 0.06`.
- **Window qualification at `t0`:**
  - Strictly causal track eligibility using clicks `< t0` only: `>= 10` past clicks and `>= 6` past 4-buoy clicks, with `t0 - last4 <= 15.0 s`.
  - Each 10 s window (`a1`, `a2`, `b1`, `b2`, and outcome `b3`) has `>= 3` valid ICIs in `[0.25, 2.00] s` and `frac4 >= 0.40`.
  - Median past ICI in `[0.30, 1.80] s`, 3D closure of median last-7 4-buoy delays `<= 2.5 ms`.
  - Pair separation `||med_ta - med_tb||_2 >= 35.0 ms` and zero multi-buoy shared clicks (`>= 2` observed buoys within `±3 ms`) in `[t0-20, t0)`.
- **Primary causally verified gate:** Compute $\hat{\Delta}_{\text{causal}} = (d_{AB} + d_{Br} - d_{Ar}) / c$ using **both** TRF (`least_squares`) and `L-BFGS-B` 3D positions at `t0`. Keep a window in the **primary causally verified set** iff $\max(\hat{\Delta}_{\text{TRF}}, \hat{\Delta}_{\text{L-BFGS-B}}) \le 4.0\text{ s}$ AND $|\hat{\Delta}_{\text{TRF}} - \hat{\Delta}_{\text{L-BFGS-B}}| \le 0.5\text{ s}$. Also report unfiltered `all_eligible` as a secondary sensitivity.

## 5. Statistical models, baselines, controls, and verdict rule (frozen)

- **Primary model:** Capped-date-weighted leave-one-date-out (LODO) ridge regression (`w_d = min(n_d, 10) / n_d`, `lambda = 20.0`, identical to T-1030 Cycle 2):
  - `M0`: `y ~ (b2, db_prev)` (recipient history and trend)
  - `M1`: `y ~ (b2, db_prev, da)` (adding neighbor A's clipped 10 s pace shift)
  - Primary saving: `S = MSE_capped(M0) - MSE_capped(M1)`.
- **Baselines & controls:**
  1. Zero-parameter persistence (`y_hat = 0`), fixed `+0.05 * da`, `+0.10 * da`, `-0.10 * da`, plus `M0 + 0.10 * da` and `M0 - 0.10 * da`.
  2. Within-date circular-shift permutation of `da` (`999` draws, seed `20261221`) on `S`, `pers - (+0.10 * da)`, and `pers - (+0.05 * da)`.
  3. Reverse-time future-A placebo (`da_fut` from `[t0+14, t0+34)`, strictly after `b3` ends) on matched rows: compare `S_past` vs `S_future`.
  4. **Standard shifted-buoy decoy (`Rec-C +3 s, Rec-D +7 s`) AND single-buoy shifted decoy (`Rec-B +5 s`)** run on EVERY segment (required decoy rate `< 5%` of real causally verified windows, target `0`).
  5. Uncertainty & robustness: 2,000-draw date-cluster bootstrap 95% CI (seed `20261222`) on `S`, relative saving `S / MSE(M0)`, and median LODO slope `beta_A`; leave-one-date-out jackknife; largest-pair-per-date deletion; strict unweighted equal-date MSE on dates with `n_d >= 10`; pooled MSE; cluster-robust OLS slope `beta_A` (controlling for `b2, db_prev`).
  6. **Additional diagnostics (reported separately, never altering verdict):** `all_eligible` (including `dc > 4.0 s` or solver disagreement), `4-of-4`-only subset vs `3-of-4`-rescued subset, trimmed-track-end sensitivity (dropping windows where A's last click is within `10 s` after `t0` or B's last click is within `10 s` after `t0+14`), and **synthetic power calibration** (`500` draws each at planted `beta ∈ {0.05, 0.10, 0.20, 0.30, 0.50}` on within-date circularly shifted residuals of the realized design matrix).
- **Independent verification:** Zero-shared-code `experiments/s09_3of4_pace_check.py` (5 s block `float64` envelope, custom greedy peak finder, FFT Pearson cross-correlation, L-BFGS-B 3D solver, augmented SVD ridge regression).
- **Frozen verdict rule:**
  - **Inconclusive (underpowered or tracker gate failed):** Fewer than `5` dates with causally verified windows, OR fewer than `100` total causally verified windows, OR fewer than `3` dates with `>= 10` causally verified windows, OR combined decoy windows (`C+3,D+7` or `B+5`) `>= 5%` of real causally verified windows.
  - **Pass (supported positive coupling on S09; still open for independent-population transfer):** Adequate power AND decoy `< 5%` AND `S >= 0.0005` AND `MSE(M1) < MSE(pers)` AND positive `beta_A` on majority of LODO folds AND 95% date-bootstrap CI of `S > 0` AND `S > 0` after dropping any single date AND wins on `>= 70%` of dates with `n_d >= 5` AND `p_shift <= 0.05` AND `S_past > S_future` with `S_past > 0` AND `S > 0` on trimmed-track-end sensitivity.
  - **Fail (retire positive 10 s pace-coupling forecast on S09):** Adequate power AND decoy `< 5%` AND (`S <= 0` OR `MSE(M1) >= MSE(pers)` OR (`p_shift > 0.10` AND bootstrap upper 95% CI on relative saving `< 2%`) OR `S_future >= S_past` on the matched future-A subset). Report the exact 95% upper bound on `beta_A` and synthetic power curve so small undetectable effects are never overclaimed as ruled out.
