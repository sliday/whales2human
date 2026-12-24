# Pre-registered Plan: Vertical-Stereo Click-Rate Shift and Burst Coupling on California Current Hydrophone Drifters (PASCAL 2016 + CCES 2018)

**Status:** Frozen before downloading or inspecting any held-out audio (`P1_UNTOUCHED` or `P2_DISJOINT_DENSE`).
**Owner:** `@meowfield` (with Antigravity autonomous research agent).
**Track:** `[NEW]` (to become `T-<PR#>` immediately after opening the draft PR).
**Stage:** 4 (`LISTENER`).
**Sources:** [S279A](../SOURCES.md#s279a-california-current-audio) (NOAA SWFSC CCES 2018, `doi:10.25921/dyh7-sb91`), [S285P](../SOURCES.md#s285p-pascal-recordings) (NOAA SWFSC PASCAL 2016, `doi:10.25921/nbme-wn64`), [S285A](../SOURCES.md#s285a-adrift-markers) (Adrift `AllDetections_wGPS.csv`, `CC0 1.0`, metadata selection only), [S279R](../SOURCES.md#s279r-california-current-field-methods) (Simonis et al. 2020, 9.1 m vertical baseline reference).

## 1. Archive survey summary (why S279A + S285P)

Before choosing this test, we surveyed the non-Dominica multi-channel archives referenced in `SOURCES.md` against open PRs, `theories/failed/`, download throughput, and a strict `< 500 MB` peak disk budget:

| Archive | Multi-channel / dates | Status in repo & open PRs | Decision |
| --- | --- | --- | --- |
| `SMBARC` (`doi:10.25921/sgng-j363`) | 4-HARP diamond, Nov–Dec 2007 & Oct–Dec 2008 | Retired in `T-1207`: raw public GCS release has `+174.5 ms` to `+1,056.5 ms` speed-of-sound lag violations, `−6.920 s` header jumps on `flip07-4w`, planar `cond(J) = 46.9–4,753.5`, and `0` confirmed sperm whale encounters in `196.76 s` pinned raw audio. | Excluded (unusable raw timing) |
| `S2BM` (BOMBYX Mediterranean) | 2-ch 50 kHz, 2 short supplementary WAVs (`MOESM1` 1 whale, `MOESM2` 2 whales) | Single encounter; already scored in open `#421` and merged `#423`. | Excluded (insufficient independent dates) |
| `S365O` (Azores arrival angles) | PDF figures only | No raw synchronized audio; already analyzed in `T-630`. | Excluded (no multi-channel series) |
| `S744A` (Azores click trains) | Single tagged whale `sw17_196a_data.mat` | Cannot yield `>= 2` simultaneous localized whales. | Excluded (single animal) |
| `SADEON` (`doi:10.25921/0ysj-0c90`) | 4-ch 16 kHz bottom landers (2018–2020) | Heavily mined: `T-1060` (26 holdout + 5 dev dates), `T-1152` (96 dates, 127 clips), open `#1255` (38 dev days + 37 test station-days testing next click, phase, slow pace, pauses, approach), open `#1302` (7 dates in 2018). Only 39 validated positive station-hours (32 dates) remain unspent across `hours.csv`, mostly shallow `VAC`/`WIL`/`JAX`. | Excluded (exhausted / low remaining deep yield) |
| `S285P` PASCAL 2016 (`doi:10.25921/nbme-wn64`) | 2-ch synchronized vertical stereo (`192–288 kHz`, 16-bit, 120 s FLACs, `~30–47 MB`, measured `7.7 MB/s`) | `51,857` unused GCS FLACs across 19 `Pm` drifts (`38` `Pm` dates in `S285A`); prior PRs (`#285`, `#410`, `#415`, `#443`) tested 4-click micro-timing only. `3` strictly untouched GCS-present dates remain (`2016-08-28`, `2016-09-02`, `2016-09-03`). | **Selected (Panel 1 + Panel 2)** |
| `S279A` CCES 2018 (`doi:10.25921/dyh7-sb91`) | 2-ch synchronized vertical stereo (`256–576 kHz`, 16-bit, 120 s FLACs, `~23–58 MB`, measured `3.8–4.3 MB/s`) | `47,235` unused GCS FLACs across 11 `Pm` drifts (`52` `Pm` dates in `S285A`); prior PRs (`#279`, `#415`, `#423`, `#443`) tested 4-click micro-timing and level rise only. `18` strictly untouched GCS-present dates remain (`9` selected with `>= 10` `Pm` marks). | **Selected (Panel 1 + Panel 2)** |

## 2. Prior data examined (development only)

Before freezing this plan, we inspected only **four** already-spent recordings (all listed in merged manifests, excluded from both test panels) to confirm file headers, download speed, noise floors, and multipulse/echo behavior:
- `1208791071.180814184750.flac` (`CCES d7`, `2018-08-14`, `shared-drift.sha256`, `288 kHz`, 2-ch, 120 s, 2 lag clusters).
- `SM3-3_0_1_20180801_012000.flac` (`CCES d4`, `2018-08-01`, `beam-cces.sha256`, `256 kHz`, 2-ch, 120 s, 4 lag clusters, `std = 0.08–0.12 ms`, `max_lock <= 0.11`).
- `SM3-3_0_1_20180801_012400.flac` (`CCES d4`, `2018-08-01`, `beam-cces.sha256`, `256 kHz`, 2-ch, 120 s, 8 lag clusters, `C1` had 10 ICIs `< 0.20 s`, `C2-C7` caught at `max_lock = 0.19`).
- `DASBR4_20160904_224000.flac` (`PASCAL d18`, `2016-09-04`, `late-arrivals.sha256`, `192 kHz`, 2-ch, 120 s, 1 lag cluster).

We also fetched 64-byte `fLaC` `STREAMINFO` headers (no audio samples) from one sample file per untouched drift (`d4, d8, d12, d18, d20` in CCES; `d2, d11` in PASCAL) strictly to verify 2-channel stereo format and sample rates (`192–576 kHz`). Zero audio from any file in [california-rate-coupling-manifest.tsv](california-rate-coupling-manifest.tsv) has been downloaded or inspected.

## 3. Splits and anti-overlap rules

We excluded all **585** filenames appearing in `experiments/shared-drift.sha256`, `experiments/shared-repeat.sha256`, `experiments/late-arrivals.sha256`, `experiments/late-cces.sha256`, `experiments/beam-cces.sha256`, and open PR manifests `#279` (`cc-pace-files.tsv`), `#285` (`pascal-files.sha256`), and `#410` (`paired-drifters.sha256`).

The frozen manifest [california-rate-coupling-manifest.tsv](california-rate-coupling-manifest.tsv) (`64` FLACs, `2.79 GB` streamed one file at a time, peak disk `< 65 MB`) contains two **strictly separated** pre-registered panels selected deterministically from `S285A` peak-`Pm` hours without inspecting audio:

1. **`P1_UNTOUCHED` (primary confirmatory holdout on untouched dates):** **12 strictly untouched calendar dates** (`9 CCES 2018` + `3 PASCAL 2016`, `36` FLACs, `0` date overlap and `0` file overlap with any merged or open PR in `DenisSergeevitch/whales2human`), up to 3 evenly spaced FLACs from the highest-`Pm` UTC hour of each date.
2. **`P2_DISJOINT_DENSE` (separate new-hypothesis replication on high-density dates):** **15 high-density calendar dates** (`8 CCES 2018` + `7 PASCAL 2016`, `28` FLACs, `0` file overlap with any merged or open PR, disjoint in date from `P1_UNTOUCHED`), up to 2 evenly spaced unused FLACs from the highest-`Pm` UTC hour. These dates were previously touched for 4-click micro-timing (`#279`, `#285`, `#415`, `#423`, `#443`), so `P2_DISJOINT_DENSE` tests a new macro 6-second click-rate/burst endpoint on unseen recordings and is **always reported separately** from `P1_UNTOUCHED`.

Unit of independent inference: **UTC calendar date** (all files, drifts, pairs, and overlapping windows on the same date stay together). Every file is processed independently with no cross-file concatenation so duty-cycle gaps never bias windows.

## 4. Question, signal processing, and causal prediction

**Question:** On vertical 2-channel hydrophone drifters, does one localized sperm whale's (`A`) recent 6-second click-rate shift `u_A(t0)` (or rapid-click burst onset `A_BURST`) predict a second vertically separated sperm whale's (`B`) click-rate shift over the next 6 seconds (after a 1.0 s propagation guard), beyond `B`'s own prior pace persistence, broadband noise-floor slope, within-date circular time-shift permutations, reverse-time placebo, and channel-shift decoys?

**Strongest competing explanations:**
1. **Recipient pace persistence / AR(1) mean reversion:** `B`'s post-cue rate depends strongly on `B`'s own pre-cue rate and trend.
2. **Shared prey layer / encounter activity drift:** Both whales forage in the same slow-changing environment, producing zero-lag/symmetric rate covariation that survives time reversal.
3. **Broadband noise steps / masking:** Passing vessels or wave noise simultaneously hide clicks from both whales (the ADEON artifact documented in open `#1255`).
4. **Multipath / surface echoes or track splitting:** One whale's direct and surface-reflected clicks appear as two vertical elevation delays `tau`, creating trivial locked rate covariation.

### Fixed acoustic pipeline (zero post-hoc tuning)

1. **Decoding & decimation:** Decode exact 16-bit 2-ch PCM via `ffmpeg`. Integer-decimate by `max(1, sr // 96000)` to `fs` in `[96, 192] kHz` (keeping anti-aliased `3–24 kHz` sperm whale click energy cleanly below Nyquist; apply zero-phase 4th-order Butterworth bandpass `[3000, 24000] Hz` before decimation when `sr > 96000`, otherwise at native `fs`).
   - Note: we use the full-file zero-phase filter for click detection (standard acoustic preprocessing), while all forecasting features and cue/outcome boundaries strictly respect `t0` and the `+1.0 s` guard.
2. **Noise-floor envelope (20th percentile):** Compute the 20th percentile of `|y[:, 0]|` in every 1-s bin (`noise_db[s]`). Unlike RMS, the 20th percentile measures broadband background noise without being inflated by sparse loud sperm whale clicks.
3. **Click detection & multipulse suppression:** Compute local 4-s block MAD (`1.4826 * median(|y[:,0]|)`) and global MAD. Detect peaks on `|y[:, 0]|` above `max(10 * local_MAD, 6 * global_MAD)` with **minimum spacing `25 ms`** (suppresses `p0–p1–p2` internal click multipulses for whales up to ~15 m while retaining rapid-click buzzes/bursts down to `40 clicks/s`). Reject peaks with `max(|x_ch0|, |x_ch1|) >= 0.98 * 32768` (clipping).
4. **Stereo vertical TDOA matching:** Around each `ch0` peak (`[-0.5 ms, +2.0 ms]`), compute normalized cross-correlation against `ch1` over `|tau| <= 7.0 ms` (covers `9.1 m` baseline at `c >= 1,450 m/s` with margin). Require:
   - Peak `ncc >= 0.60` (positive polarity enforced, suppressing inverted surface reflections).
   - Peak-to-second-peak margin `>= 0.08` outside `±0.15 ms` of the peak lag (rejects ambiguous multi-click overlaps).
5. **Causal delay tracking:** Maintain active tracks with running median lag over the last 10 clicks, max gap `12.0 s`, and association gate `|tau - tau_med| <= 0.30 ms` (assign to nearest eligible track). Keep tracks with `>= 15` clicks and span `>= 30.0 s`.
6. **Ordered pair `(A, B)` eligibility (anti-split & anti-echo):**
   - **Elevation separation:** `|median(tau_A) - median(tau_B)| >= 0.75 ms` AND minimum instantaneous separation across overlapping 5-s epochs `>= 0.45 ms`.
   - **Constant-lag echo veto:** Over all click differences `dt = t_A - t_B` with `0.005 s <= |dt| <= 2.5 s`, bin at `20 ms`; veto if `max_bin >= 5` AND `max_bin / min(n_A, n_B) >= 0.20`.
   - **Drifting-echo linear-stretch veto:** Across ordered triples inside each train (subsampled up to first 60 clicks if huge, checking every triple against lag differences), veto if `>= max(4, ceil(0.25 * min(n_A, n_B)))` clicks match under a constant offset and stretch in `[0.98, 1.02]` with `<= 3 ms` residual spread.
   - This separation cannot guarantee species ID, individual ID, or that `B` heard `A` (direction of travel and exact range are unmeasured on 2-channel vertical buoys).

### Fixed causal variables and horizon

Evaluate anchor times `t0` on a regular **`2.0 s` grid** inside `[12.0, dur - 13.0]` (full coverage guaranteed):
- `pre_early = [t0 - 12.0, t0 - 6.0)` (6 s)
- `pre_late = [t0 - 6.0, t0)` (6 s)
- `guard = [t0, t0 + 1.0)` (1.0 s causal propagation guard, covers `~1.5 km` travel time)
- `post = [t0 + 1.0, t0 + 7.0)` (6 s)
- `post_late = [t0 + 7.0, t0 + 13.0)` (6 s, used only for the reverse-time placebo)

Regularized log click rate for any 6-s window `w`: `L(w) = log((count(w) + 0.5) / 6.0)`.
- **Window eligibility:**
  - `count_A(pre_early) + count_A(pre_late) >= 2` and `count_B(pre_early) + count_B(pre_late) >= 2` (both tracks active before `t0`; never conditions on post-cue activity, avoiding selection on the outcome!).
  - **Broadband noise-step guard:** Reject if `max(noise_db[post]) - median(noise_db[pre]) > 6.0 dB` OR `|median(noise_db[post]) - median(noise_db[pre])| > 4.0 dB` (prevents ship/wave masking artifacts).
- **Predictor (strictly available at `t0`):** `u_A = L_A(pre_late) - L_A(pre_early)`.
- **Outcome (strictly after `+1.0 s` guard):** `L_B_post = L_B(post)`.
- **Baseline covariates (strictly available at `t0`):** `Z = [1, L_B(pre_late), L_B(pre_early), noise_pre_slope]` where `noise_pre_slope = median(noise_db[pre_late]) - median(noise_db[pre_early])`.
- **Secondary binary burst cue (`A_BURST`):** `count_A(pre_late) >= 3` AND (`u_A >= log(2.0)` OR `>= 2` ICIs `< 0.25 s` in `pre_late`), contrasted against ordinary windows (`|u_A| < 0.30`). Outcome: `y_B_delta = L_B(post) - L_B(pre_late)`.

## 5. Statistics, controls, and frozen verdict gates

1. **Primary statistic (`Δ_r`):** Within each scored date `d`, compute the partial Pearson correlation `r_d = corr(resid(u_A | Z), resid(L_B_post | Z))` (requiring `>= 10` windows and non-zero residual variance on date `d`). Compute `r_shift_d` as the mean over **`999` circular shifts** of `A`'s click times inside `[0, dur)` per file (shift drawn uniformly from `[15.0, dur - 15.0]`, deterministic seed `20261222`). Primary effect: `Δ_r = mean_d(r_d - r_shift_d)` (equal weight per UTC date).
   - `p_shift`: two-sided permutation tail across the `999` date-averaged shifted partial correlations.
   - `p_date` and 95% CI: two-sided Student-t test on `{r_d - r_shift_d}` across scored dates.
2. **Recipient persistence forecast (`M0` vs `M1`, Leave-One-Date-Out ridge regression, `λ = 1.0`):** Fit `M0` (`Z -> L_B_post`) and `M1` (`[Z, u_A] -> L_B_post`) strictly on all dates except `d`. Report equal-date `MSE_gain = mean_d(MSE_M0,d - MSE_M1,d)` (must be `> 0` for `PASS`).
3. **Reverse-time placebo:** On the exact same eligible windows (with identical noise-step check extended across `[t0-12, t0+13)`? Specifically, use the exact symmetric test: flip every track's click times and noise array `t -> dur - t`, re-evaluate the **identical** pipeline and shift null!). `PASS` requires `Δ_r_fwd > 0` AND `mean_d(Δ_d_fwd - Δ_d_rev) > 0` with paired-date two-sided `p_fwd_rev < 0.05`.
4. **Channel-shift decoy control:** On **every** downloaded FLAC, shift `ch1` forward by `+1.037 s` (circular wrap) and run the exact same detector and tracker. `PASS` requires `>= 98%` collapse in matched stereo clicks AND `0` eligible `(A, B)` pairs.
5. **Planted-coupling positive control (`--inject`):** Tested in `--selftest` before scoring any real audio: when `A` drives `B` to add clicks with lag `1.5–4.5 s` after `A` bursts on synthetic 2-channel waveforms (same noise, tracker, and `1.0 s` guard), the pipeline must recover `Δ_r > 0.15`, `MSE_gain > 0`, `p_shift < 0.01`, and `Δ_r_fwd - Δ_r_rev > 0.10`.
6. **Subgroup & sensitivity disclosures (reported, no vote):** `CCES` vs `PASCAL`, `SM3` vs `SoundTrap`, `|tau_A - tau_B| >= 1.5 ms`, `A_BURST` vs ordinary, leave-one-date-out range, and `Δ_r` with `+3.0 s` propagation guard.

### Exact Verdict Rules (evaluated separately on `P1_UNTOUCHED` and `P2_DISJOINT_DENSE`)

- **`INCONCLUSIVE` (underpowered):** `< 5` scored UTC dates OR `< 100` eligible pair-windows in that panel.
- **`PASS` (positive coupling, requires ALL):**
  1. `>= 5` scored dates and `>= 100` windows;
  2. `Δ_r > 0` with `p_shift < 0.05` AND `p_date < 0.05` (95% Student-t CI lower bound `> 0`);
  3. `LODO MSE_gain > 0`;
  4. `Δ_r_fwd > Δ_r_rev` with paired-date two-sided `p_fwd_rev < 0.05` (rules out symmetric shared-environment drift);
  5. Positive `Δ_r` preserved under every leave-one-date-out omission;
  6. Channel-shift decoy collapses matched clicks by `>= 98%` and yields `0` eligible pairs.
- **`FAIL` (not supported):** Panel is well-powered (`>= 5` scored dates and `>= 100` windows) and fails any of gates 2–5.
- **Overall Track Verdict:** `PASS` only if **both** `P1_UNTOUCHED` and `P2_DISJOINT_DENSE` pass; `FAIL` if either well-powered panel fails (or if both fail); `INCONCLUSIVE` only if both panels are underpowered (or `P1` is underpowered and `P2` is not clearly failed — reported transparently with both panel verdicts side by side).

## 6. Independent verification and offline replay

- `experiments/california_rate_coupling_check.py`: zero-shared-code second implementation (different bandpass implementation, FFT-based cross-correlation, independent tracking/echo-veto, and pure-Python matrix/OLS & permutation check) run on the same streamed FLACs alongside the primary scorer.
- `experiments/california-rate-coupling-rows.tsv`: committed derived window table (panel, survey, drift, date, file, pair ID, `median_tau` difference, `t0`, click counts, noise slope, `u_A`, `L_B_pre_early`, `L_B_pre_late`, `L_B_post`, `a_burst` — zero raw audio, zero coordinates).
- `experiments/california-rate-coupling-archives.sha256`: full 64-character SHA-256 checksums of every streamed source FLAC.
- `experiments/california_rate_coupling_replay_table.py`: offline `< 5 s` script reproducing every reported score, shift null, LODO MSE, and date breakdown strictly from `california-rate-coupling-rows.tsv` (and per-track summary table for exact circular-shift replay).
