# Blind raw-audio test of the W01 closing forecast without human boundaries

Frozen pre-registration plan. Committed and pushed as a draft PR BEFORE downloading or scoring any held-out recording. Accountable owner: `@meowfield`. Agent: Antigravity (research track `blind-audio-w01`).

Parents: [W01](../discoveries/closing.md) · [T03](../theories/current/endings.md) · [T-1177](../theories/failed/w01-count-clock.md) · [T-1299](../theories/current/w01-both-ends.md) · [T-619](../theories/current/post-ending-audio.md).

## Question

Stage 2 ("Pattern") stands at 3/4 because [W01](../discoveries/closing.md) rests on human-annotated coda CSVs where call boundaries are disputed ([T03](../theories/current/endings.md)) and click counting / continuous gap length explain part or all of the gain ([T-184](https://github.com/DenisSergeevitch/whales2human/pull/184), [T-193](../discoveries/closing-clan-ceiling.md), [T-1177](../theories/failed/w01-count-clock.md)).

We test two distinct hypotheses completely **blind to human coda boundaries** by running a strictly causal physical click detector directly on raw public sperm whale audio from two independent ocean collections:

- **H1 (Non-counting slowdown signal without human boundaries):** On rapid-opening sperm whale click trains detected blindly from raw audio (using zero human coda annotations), hearing the current inter-click gap beats click counting plus prior elapsed time and prior tempo (measured by leave-one-cluster-out log-loss gain `R_count - R_gap > 0`), **survives a completely boundary-free fixed-horizon outcome** (`<= 2` clicks arriving in the next `1.00 s` after click `j`), **survives 6-channel bearing separation** on `S08` (rejecting multi-whale overlaps and echoes), and shows **forward > time-reversed asymmetry** on `>= 12`-click trains.
- **H2 (Specific 100 ms threshold beats continuous gap length):** On top of H1, the binary W01 threshold `1[gap >= 100 ms]` adds reliable out-of-sample predictive information beyond models that already see the current gap continuously (`R_elapsed - W_elapsed > 0` and `R_gap - W_gap > 0`, `>= 1%` of rival loss, 95% cluster-bootstrap CI `> 0`, surviving omit-one-cluster) both within each collection and in cross-ocean transfer (`S08 -> S62R`, `S62R -> S08`), and beats W01's exact matched-peer baseline on ceiling-free `>= 12`-click trains in both collections.

## Acoustic distinction, prediction time, unit, and strongest rivals

- **Caller / recipient:** Single acoustic click stream at the receiver (and bearing-separated tracks on the 6-channel `S08` array). No whale identity, listener reception, semantics, or translation is claimed.
- **Acoustic distinction:** Rapid opening (`>= 9` clicks, first 8 gaps `>= 15 ms`, first 2 gaps `<= 230 ms`, opening median pace `30..60 ms`, exact `experiments/closing.py` `opening()` screen) followed by a long inter-click gap (`>= 100 ms` from click 9 onward) vs continuous gap length.
- **Prediction time:** Just after click `j >= 9` is detected (bounded internal peak-localization lag at most `14 ms`; zero future gap information).
- **Unit of comparison:** Primary grouping unit is the **independent encounter cluster** (UTC encounter `>= 35 h` apart in `S08`; recording numbers within `±5` merged in `S62R`). Individual click trains are nested inside clusters and never treated as independent trials.
- **Strongest competing explanations:**
  1. Human annotation boundary artifacts (T03) — removed by never reading any coda CSV/XLS.
  2. Click counting + prior elapsed time + prior tempo (`R_count`) and the `<= 11`-click structural ceiling (`T-184`, `T-193`) — removed by nested `R_count` comparison and `>= 12`-click subsets.
  3. Smooth continuous gap slowing (`R_elapsed`, `R_gap`) without any special `100 ms` cutoff (`T-1177`).
  4. Arbitrary silence-cut train boundary (`T_end`) — bypassed by the boundary-free fixed-horizon outcome `Y_h10` (`<= 2` clicks in `(t_j, t_j + 1.00 s]`).
  5. Multi-whale overlaps, multipath, and surface echoes — checked on `S08` via strictly causal 6-channel bearing separation vs single-channel detection on the exact same minutes.
  6. Non-sperm-whale transients (delphinid burst pulses, ship noise) — screened by spectral `high_share < 0.30` and end-fire rejection (`S08` 6-ch), and audited with waveform envelope IPIs.

## What was already examined (before freezing)

- Repository summaries and W01/T03/T-1177/T-1299/T-619 write-ups (`discoveries/closing.md`, `theories/current/endings.md`, `theories/failed/w01-count-clock.md`, `theories/current/w01-both-ends.md`, `theories/current/post-ending-audio.md`).
- `S08` `2017-07-19` (`experiments/far-groups-codas.csv` and `far-groups-clicks.csv`, already committed on `main`): inspected **opening eligibility, length, SNR, `high_share`, and pre-onset gap only** (no post-click-9 W01 endings scored). Treated strictly as `S08_DEV` reference, never pooled into holdout.
- One raw `S08` dev minute (`1706_20170719_004746_862.flac`), one `S62R` pilot file (`CETI22-027.WAV`, 2022-07-09), and one `S285P` pilot file (`1543540773.160820184406.flac`, 2016-08-20): checked only codec/sample rate/channel correlation, click count, and opening-eligible burst count (zero W01 endings or post-click-9 gaps inspected). All three are **permanently excluded from holdout**.
- `DCLDE2020_DetectionData.xlsx` metadata (`Species_Lookup` code 46 = *Physeter macrocephalus*, detection start times and durations) and `experiments/remote-shortage-files.tsv` Drive IDs.
- **No held-out recording listed below has been downloaded or listened to before this commit.** No `.xls` annotation file in `S62R` is ever opened.

## Independent collections and splits (zero overlap with S01-S05)

### Collection 1: Central Pacific, Hawaii — `S08` (NOAA PIFSC HICEAS 2017, 6-ch towed array)

Source ledger: [S08](../SOURCES.md#s08-hawaiian-array) (`doi:10.25921/e12p-gj65`). Bucket: `https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2022/`.

Deterministic selection from `DCLDE2020_DetectionData.xlsx`: species `46`, duration `>= 25 min`, excluding dev date `2017-07-19`, one encounter per UTC date separated by `>= 35 h` across cruises `1706` (7 dates) and `1705` (7 dates), 3 consecutive 1-minute 500 kHz 6-ch FLACs starting at `t0 + min(10 min, dur/3)` = **42 continuous minutes** across **14 independent encounter clusters**. (Note: `2017-07-16` det 53, `2017-07-31` det 121, `2017-09-18` det 291, and `2017-10-28` det 264 were previously used in `T-1171` for regular search clicks, never for W01 or codas; we disclose this and report sensitivity excluding those four dates.)

1. `2017-07-14` (`1706`, det 35): `1706_20170714_164309_438.flac`, `1706_20170714_164409_438.flac`, `1706_20170714_164509_438.flac`
2. `2017-07-16` (`1706`, det 53): `1706_20170716_034221_568.flac`, `1706_20170716_034321_569.flac`, `1706_20170716_034421_568.flac`
3. `2017-07-23` (`1706`, det 79): `1706_20170723_043056_240.flac`, `1706_20170723_043156_240.flac`, `1706_20170723_043256_240.flac`
4. `2017-07-31` (`1706`, det 121): `1706_20170731_232010_693.flac`, `1706_20170731_232110_694.flac`, `1706_20170731_232210_694.flac`
5. `2017-08-19` (`1706`, det 168): `1706_20170819_170858_638.flac`, `1706_20170819_170958_638.flac`, `1706_20170819_171058_638.flac`
6. `2017-08-23` (`1706`, det 188): `1706_20170823_220813_004.flac`, `1706_20170823_220913_004.flac`, `1706_20170823_221013_004.flac`
7. `2017-09-18` (`1706`, det 291): `1706_20170918_203220_615.flac`, `1706_20170918_203320_615.flac`, `1706_20170918_203420_615.flac`
8. `2017-09-04` (`1705`, det 98): `1705_20170904_200642_225.flac`, `1705_20170904_200742_225.flac`, `1705_20170904_200842_225.flac`
9. `2017-09-28` (`1705`, det 181): `1705_20170928_042333_023.flac`, `1705_20170928_042433_023.flac`, `1705_20170928_042533_023.flac`
10. `2017-10-02` (`1705`, det 196): `1705_20171002_031845_475.flac`, `1705_20171002_031945_475.flac`, `1705_20171002_032045_475.flac`
11. `2017-10-25` (`1705`, det 246): `1705_20171025_204457_142.flac`, `1705_20171025_204557_142.flac`, `1705_20171025_204657_142.flac`
12. `2017-10-28` (`1705`, det 264): `1705_20171028_174831_791.flac`, `1705_20171028_174931_791.flac`, `1705_20171028_175031_791.flac`
13. `2017-11-07` (`1705`, det 306): `1705_20171107_001353_253.flac`, `1705_20171107_001453_253.flac`, `1705_20171107_001553_253.flac`
14. `2017-11-21` (`1705`, det 352): `1705_20171121_020948_322.flac`, `1705_20171121_021048_322.flac`, `1705_20171121_021148_322.flac`

### Collection 2: Eastern Caribbean, Dominica — `S62R` (Project CETI / DSWP 2023 remote WAVs)

Source ledger: [S62R](../SOURCES.md#s62r-remote-codas). Drive IDs from `experiments/remote-shortage-files.tsv`. Pilot `CETI22-027.WAV` excluded. No `.xls` annotation files are read. Zero overlap with `S01` (2014-2016), `S02` (1985-2014), `S03` (2023 Galápagos), `S04` (May 2018), or `S05` (July 2023 birth, `CETI23-282..292`).

18 untouched 2023 WAV files (96 kHz → 48 kHz, lower-gain `ch0`), grouped into **15 conservative clusters** (any recordings within `±5` recording numbers merged):

- `C037`: `CETI23-037`
- `C070`: `CETI23-070`
- `C086`: `CETI23-086`
- `C093`: `CETI23-093`
- `C104`: `CETI23-104`, `CETI23-109` (`S120`: 109 = 2023-03-04)
- `C116`: `CETI23-116`
- `C131`: `CETI23-131`
- `C157`: `CETI23-157` (`S120`: 2023-03-07)
- `C163`: `CETI23-163`
- `C181`: `CETI23-181`, `CETI23-184` (`S120`: 184 = 2023-03-10)
- `C190`: `CETI23-190`
- `C203`: `CETI23-203`
- `C221`: `CETI23-221`, `CETI23-225` (`S120`: 225 = 2023-03-13)
- `C232`: `CETI23-232` (`S120`: 2023-03-15)
- `C239`: `CETI23-239`

## Strictly causal physical click detector (frozen)

- **1-channel primary (`S08` `ch4`, `S62R` `ch0`):**
  - Resample to `50000 Hz` (`S08`) or `48000 Hz` (`S62R`) via `ffmpeg`.
  - Forward-only 4th-order Butterworth SOS bandpass `[2500, 15000] Hz` (`scipy.signal.sosfilt`, zero lookahead).
  - Trailing `0.5 ms` boxcar energy `e[n]`.
  - Strictly past noise floor: median of `e` across the preceding `0.50 s` (updated every `0.25 s`, using only completed past blocks; first `0.50 s` skipped).
  - Trigger `SNR = e / floor >= 10.0` (10 dB linear power ratio; frozen sensitivities `thr = 8.0`, `15.0`).
  - Refractory peak picker: `ref = 14.0 ms` (allows W01 `min(g[:8]) >= 15 ms`; sensitivity `ref = 25.0 ms`). Within `[p, p + ref)` locate local maximum `pk`, then skip until `pk + ref`.
  - Spectral gate: on raw `[pk - 1.6 ms, pk + 1.6 ms]` (Hann FFT), keep only clicks with `high_share = P(>12 kHz) / P(>2 kHz) < 0.30`.
  - Diagnostic IPI (never used for filtering or cutting): mean-centered `0.15 ms`-smoothed envelope autocorrelation over `[pk - 1 ms, pk + 10 ms]`, highest interior local peak in `[2.0, 8.0] ms` with prominence ratio.
- **6-channel bearing-separated stream (`S08` only):**
  - Automatic acoustic-only calibration on minute 0 of each encounter: test the 12 `(pair, far)` combinations from `array_codas.py` on up to 40 loud clicks (`>= 40x` median energy, `20 ms` refractory); pick the `(pair, far, median_ratio)` with the most coherent inliers (`r_front >= 0.60`, `r_rear >= 0.50`, `|dt_ab| >= 2` samples, `|dt_far - ratio*dt_ab| <= 50` samples, `15 <= |ratio| <= 60`, minimum 5 inliers).
  - Same causal `sosfilt` bandpass, trailing floor, `thr = 8.0`, `ref = 14.0 ms`, `high_share < 0.30`, `r_front >= 0.60`, `r_rear >= 0.50` within `±1.0 ms` of predicted far delay.
  - Echo merge within `14 ms` at `|delay - old_delay| <= 0.30 ms` (keep stronger peak). End-fire ship-noise exclusion within `0.40 ms` of `max |delay_ms|` (when `>= 20` clicks).
  - Online bearing-grouped train assignment: attach click to active train with closest `median(last 4 delays)` if `<= 0.15 ms` and `gap <= T_end`.

## Train segmentation and outcomes (frozen)

- Concatenate the 3 consecutive `S08` 1-minute files into one continuous 180 s recording per encounter.
- Primary silence cutoff: `T_end = 1.00 s` (10× W01's `100 ms` trigger). Frozen sensitivities: `T_end = 0.60 s`, `1.50 s`, `2.00 s`.
- Edge-coverage guard: require full `T_end` s of valid audio before the first click (after the initial `0.50 s` skip) and after the last click of every burst; otherwise abstain.
- Exact `experiments/closing.py` `opening()` eligibility on first 8 gaps.
- Two outcomes per opportunity click `j = 9..first_trigger` (or end):
  1. `end`: `Y = 1` if at most 2 further clicks remain in the burst (`n - j <= 2`).
  2. `h10` (**completely boundary-free**, zero `T_end` cut): `Y = 1` if at most 2 clicks in the same stream arrive in `(t_j, t_j + 1.00 s]`. Sensitivities: `h06` (`0.60 s`), `h15` (`1.50 s`). Require `t_j + H <= recording_end` (otherwise abstain at that horizon).

## Models, baselines, controls, and decision rules (frozen)

All logistic models use ridge `1.0` on training-standardized features with free intercept, Newton-Raphson to `1e-10`, scored in equal-cluster bits per train (log loss):

- `R_count`: click-number bins `{10, 11, 12, 13-15, >=16}`, `log(pace)`, `log(elapsed_{j-1})`, `log(prev_gap)`, `log(mean_prev3_gaps)` (no current gap).
- `R_elapsed`: `R_count` + `log(elapsed_j)` (continuous current gap via total elapsed time, matching `T-1177` `R2`).
- `R_gap`: `R_count` + `log(cur_gap)` (explicit continuous current gap).
- `W_elapsed`: `R_elapsed` + `1[cur_gap >= 100 ms]`.
- `W_gap`: `R_gap` + `1[cur_gap >= 100 ms]`.

Evaluated via:
1. Leave-one-cluster-out CV within `S08-1ch`, `S62R-1ch`, and `S08-6ch`.
2. Cross-ocean transfer: `S08-1ch -> S62R-1ch` and `S62R-1ch -> S08-1ch` (on `end`, `h06`, `h10`, `h15`).
3. Exact W01 matched-peer rule (same collection and cluster, `dt <= 100 ms`, `dp <= 10 ms`, top 3 peers) on both all eligible trains and ceiling-free `>= 12`-click trains.
4. Adversarial controls: `S08` 6-ch bearing-separated vs 1-ch, `>= 12`-click subset, time-reversed W01 net score (`T-1299` style, exact sign test over non-tied clusters), 1,000-draw suffix gap-order permutation null (`g[8:]` shuffled, first 8 gaps and length fixed), shifted threshold sweep (`60, 80, 100, 120, 150 ms`), detector/boundary sensitivity sweep (`thr8`, `thr15`, `ref25`, `tend060`, `tend150`, `tend200`).

Uncertainty: 10,000 cluster bootstrap resamples (NumPy `default_rng(20261222)`), omit-one-cluster range, clusters won/tied/lost.

### Verdict rules (exact, implemented in `blind_audio_w01_replay_table.py`)

- **Support gate per primary collection (`S08-1ch`, `S62R-1ch`):** `>= 20` eligible trains, `>= 10` W01 triggers, `>= 4` clusters with triggers; else `INCONCLUSIVE`.
- **H1 (`SUPPORTED`):** In both `S08-1ch` and `S62R-1ch`, LOCO `R_count - R_gap > 0` with 95% cluster-bootstrap lower bound `> 0` on **both** `end` and boundary-free `h10`; forward exceeds time-reversed (`eq_gain > 0`) on `>= 12`-click trains in both collections; AND on `S08-6ch` LOCO `R_count - R_gap > 0`. **FAIL** if `R_count - R_gap <= 0` in either primary collection on `end` or `h10`, or on `S08-6ch`. Else `INCONCLUSIVE`.
- **H2 (`SUPPORTED`, candidate for Stage 2 3/4 → 4/4):** H1 is `SUPPORTED`, AND in both `S08-1ch` and `S62R-1ch` LOCO **and** both cross-ocean transfers (`S08 -> S62R`, `S62R -> S08`), both `R_elapsed - W_elapsed` and `R_gap - W_gap` have `gain > 0`, 95% CI lower bound `> 0`, omit-one-cluster min `> 0`, and `>= 1%` of rival loss, AND matched-peer `>= 12`-click `O > E` in both collections. **FAIL** if either `R_elapsed - W_elapsed <= 0` or `R_gap - W_gap <= 0` in either primary collection LOCO. Else `INCONCLUSIVE`.
- **Progress bar rule:** Update `assets/progress.json` from 3/4 to 4/4 **only** if both H1 and H2 are `SUPPORTED` cleanly and verified independently. Otherwise leave Stage 2 at 3/4.
