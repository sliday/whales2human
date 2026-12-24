# Frozen pre-registration: Do male slow-click bouts change another male's regular click rate?

Track: `[NEW]` (will adopt `T-<PR#>` upon draft PR creation) · Stage 4 (Listener) · Owner: `@meowfield` · Status: **Frozen before any held-out audio inspection or scoring**

## Question and why it differs from existing work

Nearly all analyses in this repository test female/social-unit codas in the Caribbean or regular echolocation click pace (`ICI ~ 0.5-1.5 s`). [Oliveira et al. 2013 (S378O)](../SOURCES.md#s378o-male-slow-clicks) note that male sperm whale slow clicks (clangs: long-range, resonant, low-mid-frequency clicks at ~5-7 s ICI) have a communicative function inferred mainly from behavioral context.

Existing slow-click PRs checked before freezing:
- [PR #378](../theories/failed/slow-ascent.md) (`S378O`, merged): single-day 2005 tag figure test asking whether another male's slow click predicted a shallower 5-minute depth forecast (failed, 189.17 to 191.95 m).
- [PR #382](../theories/failed/bleik-clangs.md) (`S382B`, merged): two-channel hull hydrophone test in 2011 for an immediate pause (0 qualifying warnings in 7 decisions; 4 of 5 empty windows had a competing stereo peak).
- [PR #441](../theories/failed/adrift-hours.md) (`S441A`, merged): California Current hourly presence logs (no overlap between slow and regular intervals).
- Open [PR #1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) and [PR #1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) on `S09` test regular foraging click 10-second pace coupling, not slow clicks / clangs.

This study chooses **Option A (Stage 4 Listener)** over Option B (Stage 3 Caller on tagged males) because:
1. Repository goal prioritizes independent listener evidence over caller-state prediction.
2. [S09 WhaleSonic](../SOURCES.md#s09-whalesonic) (Northern Norway, 70 N, polar winter 2023-2024, CC BY 4.0) provides GPS-locked (`<1 us` UTC, `~2 m` position), calibrated 100 kHz 3-4 buoy arrays (`110-2,366 m` baselines) in a male foraging habitat with raw waveforms, enabling independent acoustic classification, echo rejection, and azimuth separation of caller and recipient.
3. Public tag click-time table `S429C` (`clall.txt`, 417 MB) lacks raw waveforms to distinguish slow clicks from missed regular clicks or surface pauses.

## Pilot inspection already performed (excluded from holdout)

Strictly on **one development date (`2023-12-15`)**, file `Recordings/2023-12-15--21-24-43--00-50-34.hdf5`, seconds `240..1140` (`15 min`, 4 buoys `Rec-A..D`, `Tetra-Top`, `SVP = 1474.32 m/s`, `0` speaker emissions):
- Inspected click waveforms, spectra, leading-edge TDOAs, 3D/2D residuals, `+1.0 s` decoy matches, azimuth clusters, and pure opportunity counts.
- **Zero A->B outcomes, click-rate changes, or correlations were computed or inspected.**
- Key pilot discoveries used to freeze the detector:
  1. Surface reflections at ~10-20 m buoy depth produce +6-13 ms replicas; leading-edge onset picking in `0.5 ms` bins eliminates bounce hopping.
  2. Distant/off-axis regular clicks (`ICI ~ 0.65-1.4 s`) also have high `1.5-5.5 kHz` fraction (`fL >= 0.80`), so spectrum alone cannot isolate slow clicks; slow ICI (`2.8-12.0 s`) plus neighbor isolation (`no comparable click within +/- 2.2 s at +/- 5 deg`) is required.
  3. Seafloor/fjord-wall multipath replicas occur ~113 ms after loud slow clicks; a multipath echo veto (`no preceding click in [t - 0.30 s, t - 0.02 s]` that is either clang-band and `>= 0.7x` amplitude or within `+/- 15 deg` azimuth) rejects them without falsely suppressing real slow clicks during unrelated foraging clicking.
  4. Periodic regular clicks near 1.0 s alias under a `+1.0 s` buoy shift; the decoy control uses an incommensurate `+1.37 s` shift on the last buoy (`Rec-D`).
  5. Pilot yield: 4-9 slow-click bouts and 17-52 regular track segments in 15 min, motivating an 8-date holdout scan.
- Metadata only (HDF5 keys, buoy count, spacings, SVP, speaker emission timestamps, zero audio bytes) was inspected on the 8 holdout files to verify channel availability and exclude speaker emissions.

## Data split (date-level, fixed before holdout audio access)

Archive SHA-256 digests are pinned in `experiments/male-slow-clicks-archives.sha256` from `S09/SHA256SUMS.txt` (verified external cache; zero raw audio committed).

- **Development (permanently excluded from holdout scoring):**
  - `2023-12-15`: `2023-12-15--21-24-43--00-50-34.hdf5` (`240..1140 s` inspected).
- **Holdout Tier 1 (all 4 untouched dates explicitly noting `clangs` in `recording_overview.xlsx` with >=3 buoys):**
  1. `2023-12-01`: `2023-12-01--01-20-59--02-08-58.hdf5`, window `3600..7200 s` (60 min, 3 buoys `A,B,D`, 139-199 m, SVP 1477.63 m/s, exclude speaker `[em-10, em+70]` around `03:06:29 UTC`). Prior PRs (`array-pace`, `pulse-early`) touched only `0..180 s`.
  2. `2023-12-19`: `2023-12-19--10-45-27--00-20-48.hdf5`, window `0..1248 s` (20.8 min, 4 buoys, **1053-2366 m baseline**, SVP 1473.20 m/s, 0 emissions). No prior PR overlap.
  3. `2023-12-28`: `2023-12-28--17-08-10--01-16-10.hdf5`, window `300..2700 s` (40 min, 4 buoys, 110-261 m, SVP 1471.00 m/s, exclude speakers `[em-10, em+70]` at `17:15:27` and `17:40:02 UTC`). Prior PRs (`lead_download`, `pulse-direction`) touched only `0..180 s`.
  4. `2024-01-12`: `2024-01-12--07-45-06--01-33-37.hdf5`, window `3800..5600 s` (30 min post-calibration, 4 buoys, 114-245 m, SVP 1469.26 m/s, 0 emissions in window). No prior PR overlap.
- **Holdout Tier 2 (4 additional untouched high-density sperm-whale-highlighted 4-buoy dates, 20 min each starting at `300 s`, avoiding prior `0..180 s` and `7200..7380 s` slices):**
  5. `2023-12-07`: `2023-12-07--08-22-00--01-15-10.hdf5`, window `300..1500 s` (459-1079 m, SVP 1474.86 m/s, 0 emissions).
  6. `2023-12-24`: `2023-12-24--23-05-40--01-02-52.hdf5`, window `300..1500 s` (294-659 m, SVP 1471.19 m/s, 0 emissions).
  7. `2023-12-29`: `2023-12-29--17-12-53--01-55-12.hdf5`, window `300..1500 s` (437-1079 m, SVP 1471.09 m/s, 0 emissions).
  8. `2024-01-11`: `2024-01-11--08-00-48--04-35-27.hdf5`, window `300..1500 s` (489-866 m, SVP 1469.01 m/s, 0 emissions).

Total planned holdout audio: `210.8 min` (`3.51 h`) across `8` independent dates (`7` with 4 buoys, `1` with 3 buoys). Single persistent HTTP/1.1 keep-alive connection (`http.client.HTTPSConnection`) streaming `Tetra-Top` in `150 s` chunks with zero raw audio written to disk.

## Acoustic definitions and frozen detection pipeline

All audio is read from `channels/Tetra-Top` (100 kHz, Pa), decimated by factor 2 to 50 kHz (`scipy.signal.resample_poly` or anti-aliased block decimation via `sosfiltfilt` + `::2`). Zero-phase 4th-order Butterworth bandpass envelopes (`0.5 ms` = 25-sample RMS bins):
- `all`: `1.5-18 kHz`
- `low`: `1.5-5.5 kHz`
- `hi`: `5.5-18 kHz`
- `vl`: `0.5-1.5 kHz`
- `clang`: `1.5-6.0 kHz`
- `vh`: `10-20 kHz`

Per-buoy peak detection (`50 ms` refractory skips local surface bounces):
- `ea >= 7.0 * med_ea` OR `el >= 8.0 * med_el` (within 150 s chunk).
- Merge peaks within `25 ms`, keeping stronger `ea`.
- Leading-edge onset `t_on`: first `0.5 ms` bin in `[dp - 25 ms, dp]` reaching `>= 0.35 * dom[dp]` in the dominant band (`low` if `fL >= 0.5` else `hi`).
- Impulsiveness `imp`: mean squared energy in `[on, on+20ms]` / `[on-40ms, on-10ms]`.
- Anchor buoy is `Rec-B` (present in all 9 files).

Cross-buoy association (per-second buoy GPS tracks interpolated at `round(t_ref)`):
- Max pairwise delay: `dist / (c_svp - 15.0) + 0.005 s`.
- Anchor candidates require `snr >= 10.0`, `imp >= 4.0`. Other buoys require `snr >= 8.0`, `imp >= 3.0`, `|fL - fL_ref| <= 0.35`. Up to top 6 by SNR per buoy (top 8 when `fL_ref >= 0.60`), checking all triangle inequalities.
- **4-buoy fit:** 2D plane-wave prefilter (`|u| <= 1.15`), then 3D bounded nonlinear least squares (`z in [-600, -5] m`, 4 radial starts along plane-wave azimuth). Accept if `rms3 <= 2.0 ms` and `|u| <= 1.05`.
- **3-buoy fit (`2023-12-01`):** exact 2D plane-wave fit (unique horizontal azimuth `atan2(u_y, u_x)`), accept if `|u| <= 1.02` (`cos(el) <= 1.02`). Range/depth recorded as `NaN`.
- **Decoy buoy-shift control:** repeat association after shifting the last buoy (`Rec-D`) timestamps by `+1.37 s`.

Slow-click / clang classification (measured on anchor `Rec-B` `[-15 ms, +45 ms]` high-passed >200 Hz raw waveform):
- `f_pk in [1800, 5500] Hz` (spectrum over `0.5-20 kHz`)
- `f_c (1.5-6 kHz / 0.5-20 kHz) >= 0.55`
- `f_vl (0.5-1.5 kHz / 0.5-20 kHz) <= 0.25`
- `f_vh (10-20 kHz / 0.5-20 kHz) <= 0.15`
- `dur25 <= 18 ms` (number of 1-ms bins in `[0, 42 ms]` after onset > `0.25 * peak`)
- `pk_pre >= 8.0` (peak 1-ms RMS / median pre-onset 1-ms RMS)
- **Multipath echo veto:** no preceding localized click within `[t - 0.30 s, t - 0.02 s]` with either (`f_c >= 0.50` and `amp >= 0.7 * amp_cand`) or `|daz| <= 15 deg`.
- **Regular-neighbor veto:** no other localized click within `|daz| <= 5.0 deg` and `|dt| <= 2.2 s` with `amp >= 0.4 * amp_cand`.
- **Slow-click bout `A`:** greedy chain of `>= 2` slow-click candidates with consecutive `dt in [2.8, 12.0] s` and `|daz| <= 5.0 deg` (to the previous click in the bout).

## Prediction time, caller, recipient, outcome, and baselines

- **Caller `A`:** slow-click bout with onset `t_0` (1st slow click arrival at `Rec-B`), confirmation `t_1` (2nd slow click), and **causal issue time `t_issue = t_1 + 0.5 s`**. Exclude any bout overlapping `[em_s - 10, em_s + 70]` or whose `[t_0 - 20, t_issue + 20]` exits the scanned window or hits an emission mask.
- **Recipient `B`:** strictly causal at `t_q` (`t_issue` for cue, grid time for controls). From localized clicks in `[t_q - 20.0 s, t_q]` (any spectral class), cluster into azimuth-consistent streams (`|daz| <= 4.0 deg`, consecutive gap `<= 4.5 s`). Keep every stream distinct from A (`|daz(az_B_pre, az_A)| >= 15.0 deg`) with `n_pre20 >= 4` and latest click in `[t_q - 5.0 s, t_q]`. Enforce a `20 s` cooldown per B azimuth (`|daz| <= 10 deg`) to prevent overlapping forecasts on the same whale.
- **Outcome `r_post`:** count of localized clicks in `(t_q, t_q + 20.0 s]` within `|daz - az_B_pre| <= 6.0 deg` (azimuth **frozen at `t_q`**), divided by `20.0 s` (`clicks/s`). Zero post-cue clicks yields `r_post = 0.0` (no survivorship exclusion).
- **Expected direction:** slow clicks elicit a reduction in B's foraging click rate (`r_post - r_pred < 0`, i.e., slowdown or pause).
- **Strongest competing explanation:** shared dive ending, fading range, ambient noise shift, or regression to the mean from conditioning on active clicking at `t_q`.
- **History baseline (LODO):** ridge regression (`alpha = 1.0`, standardized on training dates only) fit **strictly leave-one-date-out** on the matched control pool (`5 s` grid, strictly `>= 30 s` away from any slow-click bout `[t_0 - 30, t_end + 30]` and emission masks, same active-B eligibility and `20 s` per-B cooldown). Features: `[r_pre20, r_pre10, r_pre10 - r_pre_first10, med_ici_pre, t_since_last, log1p(snr_pre), fL_pre]`. Also report simple persistence (`r_pre20`) baseline.
- **Matched controls:** for each eligible cue `(A, B)`, pick up to `5` nearest control rows on the **same date** (by standardized Euclidean distance on `[r_pre20, t_since_last, log1p(snr_pre)]`, without replacement where possible; fallback to all date controls if fewer than 5).

## Nulls, placebos, and pre-registered verdict rules

Primary statistics are **equal-weight across eligible holdout dates** (date-level cluster unit, never treating correlated clicks as independent):
1. `Delta_rate = mean_date(mean_pair(r_post - r_pred_LODO) on cue - mean_pair(r_post - r_pred_LODO) on matched controls)` (expected `< 0`).
2. `Delta_MSE = mean_date(MSE_hist(cue) - MSE_hist_plus_cue(cue))` using leave-one-date-out fitting of a single constant shift `delta` learned on training dates' cue residuals (positive = cue improves out-of-date forecast error).
3. **Within-recording circular time-shift null:** 999 circular shifts (seed `20261222`, min shift `>= 45 s`) of A's slow-click bout `(t_0, t_1, t_end)` times across each date's scanned span, re-evaluating eligible B pairs with the identical frozen scorer; add-one upper/lower tail `p_shift = (1 + count(sim <= obs)) / 1000`.
4. **Reverse-time / future-cue placebo:** evaluate active B at `t_future = t_0 - 30.0 s` (before A's first slow click!) predicting `(t_0 - 30.0, t_0 - 10.0]`.
5. **Acoustic-distinction control (regular-click burst onset):** detect `>= 4`-click regular burst onsets (`ICI in [0.3, 1.8] s`, `f_vh > 0.15` or `f_pk > 5500 Hz`, preceded by `>= 20 s` silence at that azimuth) and score identical `t_issue = t_1 + 0.5 s` listener reaction on distinct active B (`|daz| >= 15 deg`).
6. **Sensitivities:** (a) 4-buoy dates only (exclude 3-buoy `2023-12-01`), (b) `>= 3`-click slow bouts only, (c) `t_0 + 0.5 s` anchored onset, (d) leave-one-date-out sign/magnitude, (e) secondary endpoints (clearly labeled secondary, never used to rescue primary): B cessation (`r_post == 0`), B slow-click reply (`any slow click at az_B +/- 6 deg in [t_0, t_0 + 45 s]`), and B azimuth-rate shift (`|daz_B/dt|` post vs pre for continuing tracks with `>= 3` post clicks).
7. **Synthetic planted-effect power calibration:** plant additive rate shifts `Delta_r in {0.0, -0.10, -0.20, -0.30} clicks/s` (clipped at `>= 0`) onto each date's matched-control residual distribution matching the observed cue counts (200 Monte Carlo replicates per effect size) and measure fraction passing `Delta_rate <= -0.05`, `Delta_MSE > 0`, and `Delta_rate <= p05(null draws at Delta_r = 0.0)`.

**Verdict criteria (frozen):**
- **Support / power floor:** `>= 20` eligible cue `(A, B)` pairs across `>= 4` independent holdout dates AND synthetic power `>= 70%` at `Delta_r = -0.20 clicks/s`. If not met -> **Inconclusive (underpowered)** (`theories/current/`).
- **PASS (Supported):** support floor met AND ALL of:
  1. `Delta_rate <= -0.05 clicks/s`
  2. `Delta_MSE > 0`
  3. `p_shift < 0.05` (999 circular shifts)
  4. Leave-one-date-out keeps `Delta_rate < 0` for every dropped date AND `>= 75%` of eligible dates have negative `cue - ctrl` residual
  5. Beats reverse-time/future placebo (`Delta_rate < Delta_rate_future` and `|Delta_rate_future| < 0.5 * |Delta_rate|` when `Delta_rate_future < 0`)
  6. Beats regular-click onset control (`Delta_rate < Delta_rate_reg_onset`)
  7. Decoy `+1.37 s` buoy shift retains `<= 10%` of real slow-click bout count.
- **FAIL / RETIRE:** support floor met AND any of gates 1-7 fails -> `theories/failed/`.
