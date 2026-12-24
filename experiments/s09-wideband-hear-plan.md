# Frozen Plan: Wideband (`100 kHz`) Single-Hydrophone Click Attribution, Seawater-Absorption Confounding, and Cross-Buoy Transfer on Arctic Sperm Whales (`S09`)

**Status:** Pre-registered frozen plan committed on branch `research/s09-wideband-hear` **before downloading or decoding a single byte of any of the 19 evaluation dates below**. All method constants, feature definitions, and hypotheses were calibrated solely on one local development slice (`2023-12-15`, `0–180 s`, `2023-12-15--21-24-43--00-50-34.hdf5`, SHA-256 `c8599ac13e059055517d1f7d2928ae7d2514a901b1b86f5c6c98ce4d0c11d9c2`), which is **strictly excluded** from all 19 confirmation dates.

**Closest prior work & distinguishing observation:** Directly follows merged [T-1858](../theories/current/adeon-timescale-decay.md) (`#1858`) and [T-1435](../theories/current/adeon-click-attribution.md) (`#1435`), which established on `16` Atlantic seafloor `16 kHz` dates (`SADEON`) that short-lag mono received level (`M_AMP`) and `16 kHz` spectral shape (`M_SPEC_16K`) decay sharply from `0.05–2.50 s` to `20–60 s` (`16/16` dates) while `16 kHz` IPI is near chance. On an independent Arctic `100 kHz` 4-buoy array ([S09](../SOURCES.md#s09-whalesonic), Rychen et al. 2025, `0` recordings shared with `SADEON`), we test whether wideband (`2–42 kHz`) direct-pulse spectra and `100 kHz` IPI overcome the `5–60 s` decay — and use **orthogonal spectral absorption detrending (`[1, f, f^2]`), 4-buoy 3D range multilateration, and cross-buoy comparison (`150–600 m` baselines at `~10 m` vs `~19 m` depths)** to separate two competing explanations that make opposite predictions:
1. **Intrinsic individual voice / head resonance:** Wideband spectral shape and `100 kHz` IPI persist over `20–60 s` *even after* removing the smooth `[1, f, f^2]` seawater-absorption slope, matching pairs at similar 3D range (`|Δr| <= 400 m`), and transferring across buoys at different ranges/depths.
2. **Propagation physics (frequency-dependent seawater absorption $\alpha(f)\cdot r$ + shallow-buoy surface echo):** The apparent `20–60 s` persistence of `2–42 kHz` spectra is largely carried by the smooth high-frequency rolloff (`M_SLOPE_WB`, tracking 3D range $r$ which varies slowly over `20–60 s` compared to head aspect), collapses on range-matched pairs, and `2–9 ms` single-buoy IPI is corrupted by the shallow-buoy surface reflection ($2 d \sin\theta / c \le 13.8\text{ ms}$ at $d \approx 10\text{ m}$), breaking when transferred between `~10 m` and `~19 m` buoys.

---

## 1. Data Source, Split Audit, and 19-Date Blind Manifest

**Source:** [S09 WhaleSonic](../SOURCES.md#s09-whalesonic) — ETH Zürich (`doi:10.3929/ethz-b-000722140`), Northern Norway (`Skjervøy`, Nov 2023 – Jan 2024), calibrated 24-bit `100,000 Hz` drifting 4-buoy array (`Rec-A`, `Rec-B`, `Rec-C`, `Rec-D`; each buoy is a `0.5 m` 4-channel tetrahedron `Tetra-Top`, `Tetra-A`, `Tetra-B`, `Tetra-C` with `< 1 µs` UTC GPS sync and `2 m` track positions). No raw waveforms will be committed to Git; slices are stored outside the repository under `$S09_DIR` and pinned by SHA-256.

**Overlap & split discipline (`whale-data-audit`):**
- **Development date (excluded from all evaluation scores):** `2023-12-15` (`2023-12-15--21-24-43--00-50-34.hdf5`, `0–180 s`).
- **Evaluation dates (`19` distinct UTC dates, `1` file and `1` pre-selected `240 s` slice per date):** Selected deterministically before downloading any audio strictly from `recording_overview.xlsx` (`sperm` present, `>= 3` buoys operational, `>= 15 min` duration, avoiding documented speaker emissions and high engine-noise intervals). Prior repo studies used excerpts from several of these dates for unrelated click-timing/pace questions ([T-1030](../theories/current/array-pace-coupling.md), [T-608](../theories/current/arrival-rebound.md), [T-736](../theories/current/spacing-transfer.md), [T-87](../theories/current/close-lead.md)); **none** of these `19` dates was examined for wideband click attribution, timescale decay, or seawater absorption prior to this plan, and **`5` dates (`2023-12-01`, `2023-12-03`, `2023-12-14`, `2023-12-22`, `2024-01-05`)** were not in `T-1030`.
- **Adjacent-date sensitivity:** Dates separated by `< 24 h` (`2023-12-18`/`19`, `2024-01-04`/`05`) are flagged in advance for a drop-adjacent sensitivity check, alongside a non-`T-1030` subset check.

| Date (UTC) | Official HDF5 Filename (`Recordings/`) | Frozen Slice | Official Full-HDF5 SHA-256 (`SHA256SUMS.txt`) | Metadata selection basis (`recording_overview.xlsx`) |
| --- | --- | ---: | --- | --- |
| `2023-11-30` | `2023-11-30--04-00-37--00-40-15.hdf5` | `60–300 s` | `3f985869e9f75ded477e5131ff8360eb1fbc9abc161cb41e4451c094fa3a28e9` | 4 buoys; medium SW before 04h08 engine |
| `2023-12-01` | `2023-12-01--01-20-59--02-08-58.hdf5` | `1500–1740 s` | `547f5a55ebd783377e9fbc0e52e5f0576d2d812408b00d9a9316cc59f7a01e39` | 3 buoys (A/B/D); SW after 01h25 engine |
| `2023-12-03` | `2023-12-03--02-12-21--01-19-42.hdf5` | `120–360 s` | `cb317a2f567490789f0482ba2c2a6ad11db1d53694095b735b1e6bc85ff817f7` | 3 buoys (B/C/D); SW from start before 02h32 orcas |
| `2023-12-07` | `2023-12-07--08-22-00--01-15-10.hdf5` | `2760–3000 s` | `667c83d512c1d13a89de56d96d975b022f1c7c96ea26ea8b5a61201393d514d1` | 4 buoys; SW dominant after 09h07 |
| `2023-12-11` | `2023-12-11--22-17-30--02-03-33.hdf5` | `5460–5700 s` | `ce55601a699404745fd34ce4908b5803422a4af863aef4567331db5280ae40a0` | 4 buoys; SW dense after 23h47 |
| `2023-12-14` | `2023-12-14--01-07-10--00-45-50.hdf5` | `120–360 s` | `ed1d05b6e28d2e0e3adcc40fbe7047c39d24914487a919c971122f41ecf07370` | 3 buoys (A/B/C); SW from start before 01h17 engine |
| `2023-12-18` | `2023-12-18--23-53-51--00-15-28.hdf5` | `60–300 s` | `34ce9e57700f5c3a3d6fa50dfb06e3a3b63291c9931ae3953c04458776e49c20` | 4 buoys; SW very dense before Rec-B stop at ~00h10 |
| `2023-12-19` | `2023-12-19--21-55-13--01-42-19.hdf5` | `600–840 s` | `7b5d85bd830bd8f319fc897bfac1aa5ef3e458f15f73628a507adff4d34ce254` | 4 buoys; SW dominant after 22h05 before 22h12 orcas |
| `2023-12-22` | `2023-12-22--10-14-30--00-26-35.hdf5` | `60–300 s` | `8153046229340498a41cf24ae56226b8f702c393fca58c5b9c4023bf0782a83d` | 3 buoys (B/C/D); SW high density before 10h21 stop |
| `2023-12-24` | `2023-12-24--23-05-40--01-02-52.hdf5` | `2400–2640 s` | `961e0fc0b51db784d8988dc7193167dcbb6abd21d70125c501f79778d0785eaf` | 4 buoys; SW high density after 23h45 |
| `2023-12-28` | `2023-12-28--17-08-10--01-16-10.hdf5` | `60–300 s` | `6502d9f48d2beeaf44535db137bf19bf8de6a7503053cd95c7f2d9b08f6c58ca` | 4 buoys; medium SW before 17h15 speaker |
| `2023-12-29` | `2023-12-29--17-12-53--01-55-12.hdf5` | `120–360 s` | `98d05915c2fcf7a8b3009b1f43d43b21946e02bae41fc8f48a12221f4fa289a0` | 4 buoys; multiple SW high density from start |
| `2024-01-01` | `2024-01-01--17-01-42--00-25-39.hdf5` | `120–360 s` | `8199b25415762b04c4ab6a07fdb3d7dcfaffe5590148326f75ed417ca50ab2b0` | 4 buoys; SW high density & intensity dominant |
| `2024-01-02` | `2024-01-02--18-17-17--01-06-01.hdf5` | `660–900 s` | `4b3cdc976c4c9f83cc0bb6ebad4c5b9fcbf97b8a536cc4a4817cd00485c0d8bf` | 4 buoys; SW high density after 18h27 |
| `2024-01-04` | `2024-01-04--20-55-35--00-56-36.hdf5` | `120–360 s` | `9a33db74b2b6455d35e7f2d71337a4dfe17a89452cc2ff1345ff216d8f2f8576` | 4 buoys; SW high density from start |
| `2024-01-05` | `2024-01-05--11-30-00--01-15-50.hdf5` | `780–1020 s` | `84c5292edd68dd9ca095d1fb91236b1a57ab461ba1370a27b9b81e01b592e384` | 4 buoys; lower engine noise after 11h42 |
| `2024-01-08` | `2024-01-08--16-57-00--00-51-16.hdf5` | `120–360 s` | `5777f32030273a95d9631b4210a69640755e1bcf39cbb2614e2204c1365ae258` | 4 buoys; medium SW before 17h30 orcas |
| `2024-01-11` | `2024-01-11--08-00-48--04-35-27.hdf5` | `600–840 s` | `862dba21b0255a67903fda393c3476dba6085be47cfb3baa6aaa453fe20adbc9` | 4 buoys; dedicated SW recording |
| `2024-01-12` | `2024-01-12--09-40-29--01-18-54.hdf5` | `3900–4140 s` | `a454c91ec2011d9cf42cca7bec2c8620e5e3f9419d43310d5c843bd97d3cd170` | 4 buoys; medium SW after 10h42 speaker end |

---

## 2. Exact Protocol & Frozen Constants

### 2.1 Buoy Selection & Reference 4-Channel Tetrahedral Tracking (`ref_buoy`)

- **Reference buoy (`ref_buoy`):** First buoy in priority order `("B", "C", "A", "D")` present in the HDF5 file with all four tetrahedral channels (`Tetra-Top`, `Tetra-A`, `Tetra-B`, `Tetra-C`) finite and non-zero throughout `[start_s, start_s + 240)` (`24,000,000` samples at `fs = 100,000 Hz`). This prefers deep (`~19 m`) buoys `B`/`C`.
- **Partner buoys (`other_buoys`):** All remaining available buoys in `("A", "B", "C", "D")` with `Tetra-Top` finite and non-zero across the same `240 s` slice, plus `track/{x, y, z}` (1 Hz) and `array_depth_m` attribute.
- **4-channel coherent click detector on `ref_buoy`:**
  - Filter all 4 channels with 4th-order zero-phase Butterworth `2.0–20.0 kHz` (`sosfiltfilt`, `float32`).
  - On `ch0` (`Tetra-Top`), compute `0.5 ms` (`50`-sample) block RMS, `SNR_dB = 20 log10((rms + 1e-12) / (median(rms) + 1e-12))`, and locate peaks with `scipy.signal.find_peaks(snr_db, height=13.0, distance=30)` (`15 ms` min spacing).
  - Refine each peak `c0 = pk * 50` to exact sample `c = c0 + argmax(|x_det[c0-250:c0+250]|) - 250`; require `1500 <= c < N - 3000`.
  - Compute normalized cross-correlation (`Nfft = 1024`, window `±2.5 ms = 500` samples) between `ch0` and each of `ch1, ch2, ch3` over lags `[-45, +45]` samples (`±0.45 ms`, exceeding the `0.5 m / 1474 m/s = 0.34 ms` physical maximum), with 3-point parabolic sub-sample refinement. Retain clicks with `min(r_1, r_2, r_3) >= 0.55`.
- **Causal 3D-TDOA tracking & sperm whale (`SW`) species filter (zero amplitude, spectral, or IPI features enter tracking):**
  - Greedy causal association in tetrahedral delay space `tau = (tau_01, tau_02, tau_03)` (ms): link click to closest active track satisfying `0.0 < dt <= 10.0 s` and `||tau - tau_ema||_2 < 0.040 ms` (EMA `0.85 * tau_ema + 0.15 * tau`).
  - Retain tracks passing ALL four `SW` criteria:
    1. `n_clicks >= 20`;
    2. Median inter-click interval `med_ICI ∈ [0.25, 2.00] s`;
    3. Regularity fraction `mean(0.20 <= ICI <= 2.50) >= 0.50`;
    4. Low/mid-band sperm whale dominance over orca high-frequency clicks: on the `±1.5 ms` Hanning-windowed direct pulse (`Nfft = 1024`), `median(10 log10(mean_PSD[2–16 kHz] / mean_PSD[20–42 kHz])) >= 6.0 dB`.
- **Different-source geometric gate:** Negative pairs `(i, j)` require distinct `SW` tracks AND `||tau_i - tau_j||_2 >= 0.080 ms` (corresponding to `>= ~14°` 3D bearing separation on a `0.5 m` tetrahedron).

### 2.2 Single-Channel (`Tetra-Top` `ch0`) Feature Sets

All amplitude and spectral features are extracted strictly from the **`±1.5 ms` (`300`-sample, `3.0 ms` total) direct-arrival pulse window** around `c` (excluding `>= 4 ms` surface reflections on deep buoys). Let `P(f)` be the `Nfft = 1024` Hanning-windowed power spectrum of raw `ch0[c-150:c+150]`.

1. **`M_AMP16` (`2` features):** `|Δpk_16_dB|`, `|Δrms_16_dB|` on 4th-order Butterworth `2.0–7.5 kHz` (`±1.5 ms` window).
2. **`M_SPEC16` (`3` features):** `L2` distance and cosine distance on 10 equal-width zero-mean `10 log10` PSD bands over `2.0–7.5 kHz`, plus `|Δcent_16|` (power-weighted spectral centroid in kHz over `2.0–7.5 kHz`).
3. **`M_SPEC_WB` (`3` features):** `L2` distance and cosine distance on 16 equal-width zero-mean `10 log10` PSD bands over `2.0–42.0 kHz`, plus `|Δcent_wb|` (centroid over `2.0–42.0 kHz`).
4. **`M_SLOPE_WB` (`2` features — smooth absorption-manifold proxy):** Project the 16-band zero-mean `2–42 kHz` vector `sp_zm` orthogonally onto `X_abs = [1, f_c, f_c^2]` (`f_c` = band centers in kHz): `sp_smooth = P_abs @ sp_zm`. Features: `||sp_smooth_i - sp_smooth_j||_2` and `|ΔHF_tilt|`, where `HF_tilt = mean(bands 8..15 [22–42 kHz]) − mean(bands 0..3 [2–12 kHz])`.
5. **`M_RESID_WB` (`2` features — absorption-detrended fine spectral shape):** Let `sp_resid = sp_zm - sp_smooth` (strictly orthogonal to `[1, f_c, f_c^2]`). Features: `L2` distance and cosine distance on `sp_resid`.
6. **`M_IPI_WB` (`2` features — `100 kHz` single-buoy IPI):** On 4th-order Butterworth `2.0–45.0 kHz` `ch0[c-200:c+1800]` (`[-2, +18] ms`), compute zero-mean Hilbert envelope autocorrelation `ac[lag] / ac[0]`: `ipi_2_9 = argmax(ac[200:900]) / fs * 1000` (`[2.0, 9.0] ms`) and `ipi_bull = argmax(ac[450:900]) / fs * 1000` (`[4.5, 9.0] ms`, adult male bull head-size window). Features: `|Δipi_2_9|`, `|Δipi_bull|`.

### 2.3 Pair Construction, Lag Regimes, Matching, and LODO Classifier

- **Active-overlap click gate (fixed across all lag regimes):** Keep click `i` iff another `SW` click `j` within `±10.0 s` belongs to a different `SW` track with `||tau_i - tau_j||_2 >= 0.080 ms`.
- **Track-span overlap gate (built into primary):** Every negative pair `(i, j)` must belong to two tracks whose time spans `[t_min, t_max]` overlap (`min(end_a, end_b) >= max(start_a, start_b)`), ensuring `0` non-overlapping sequential track pairs in primary. (Stricter both-endpoints active is also tested in sensitivity.)
- **Three `1:1` `Δt`-matched lag regimes** (all three matched so `dt_sanity_auc ∈ [0.48, 0.52]` everywhere):
  1. **`SHORT` (`0.05–2.50 s`, `0.25 s` bins, `match_dt = True`)**
  2. **`MEDIUM` (`5.0–20.0 s`, `2.0 s` bins, `match_dt = True`)**
  3. **`LONG` (`20.0–60.0 s`, `2.0 s` bins, `match_dt = True`)**
- **Subsampling & matching (`SEED = 42`, single `default_rng(42)` per regime iterating sorted UTC dates):** `FILE_PRECAP = 6,000`/class before matching; exact `1:1` matching `min(n_pos_bin, n_neg_bin)` per bin without replacement; require `MIN_PAIRS_CLASS = 50` matched pairs/class; cap at `MAX_PAIRS_PER_CLASS = 4,000`/class.
- **Classifier:** Equal-date Leave-One-Date-Out (LODO) class-balanced L2 logistic regression (`L2 = 1.0`, intercept reg `1e-6`, standardized on training fold only, sample-size-scaled exact-gradient `L-BFGS-B` with strict convergence check in primary; Newton-IRLS in companion verifier). Report equal-date mean `ROC-AUC`, `BER`, `95%` Student-`t` CI (`df = N - 1`), leave-one-date-out true refit deletion range, and exact two-sided `2^N` sign-flip `p_date` (for `N <= 19`, exact enumeration via `2^N` vectorized sign flips).

### 2.4 Cross-Buoy Matching & 4-Buoy 3D Range Multilateration

On each date, detect single-channel peaks on `other_buoys` (`Tetra-Top`, `2–20 kHz`, `height = 13.0 dB`, `distance = 30`). For each `ref_buoy` `SW` track and each `other_buoy`, compute inter-buoy candidate delays `t_other - t_ref` within `±(baseline / 1474.5 + 0.005 s)`, locate the `4 ms`-bin mode (requiring `>= 8` hits in `±8 ms` of the mode), and match each click to its closest partner within `±8 ms` of the mode.
- **4-buoy 3D range (`r_ref`):** On dates with `4` operational buoys, for every track matching all `3` other buoys, solve 3D hyperbolic multilateration `min_X sum_b ((||X - p_b|| - ||X - p_ref||)/1474.5 - dt_b)^2` bounded to `z ∈ [-450, -5] m` (multi-start over `12` azimuths × `3` radii `300, 1000, 2500 m`). Retain tracks with `fit_rms <= 3.0 ms` and `r_ref <= 6000 m`.
- **Cross-buoy attribution:** For each date with `>= 2` tracks matched to a partner buoy (`>= 50` matched pairs/class in `SHORT` and `LONG`), evaluate the frozen LODO feature models when click `i` is measured on `ref_buoy` and click `j` is measured on `partner_buoy` (comparing same-depth partner `|Δdepth| <= 3.0 m` vs cross-depth partner `|Δdepth| >= 5.0 m`).

---

## 3. Pre-Registered Hypotheses & Decision Gates (`H1–H4`)

All four primary hypotheses are evaluated strictly on the `19` blind dates (`2023-12-15` excluded):

1. **`H1_TRANSFER` (Cross-ocean replication of `T-1858` `16 kHz` decay):**
   - *Pass criterion:* `N >= 8` eligible dates in both `SHORT` and `LONG`; `dt_sanity_auc ∈ [0.48, 0.52]` on `SHORT` and `LONG`; equal-date mean `AUC` drop `SHORT → LONG >= +0.08` AND exact `p_date < 0.05` on BOTH `M_AMP16` and `M_SPEC16`.
2. **`H2_WIDEBAND_GAIN` (`2–42 kHz` direct-pulse gain over `16 kHz` at `LONG 20–60 s`):**
   - *Pass criterion:* `N >= 8` eligible dates; equal-date mean `AUC(M_SPEC_WB) − AUC(M_SPEC16) >= +0.05` on `LONG (20–60 s)` AND exact `p_date < 0.05`.
3. **`H3_ABSORPTION_VS_VOICE` (Mechanism decomposition: seawater absorption vs intrinsic fine structure):**
   - *H3a (Range–slope physical link):* Across dates with `>= 4` 4-buoy-localized `SW` tracks (`fit_rms <= 3.0 ms`), mean within-date `Spearman(r_ref, HF_tilt) < 0` with exact `p_date < 0.05` (confirming `HF_tilt` tracks 3D range).
   - *H3b (Absorption slope vs detrended residual at `LONG 20–60 s`):* Report both `AUC(M_SLOPE_WB)` and `AUC(M_RESID_WB)` on `LONG`, the incremental gain `AUC(M_SPEC_WB) − AUC(M_SLOPE_WB)` (`p_date`), and the controlled split on 4-buoy-localized negative pairs with **matched 3D range (`|Δr_ref| <= 400 m`)** vs **unmatched 3D range (`|Δr_ref| >= 800 m`)**. If `M_SLOPE_WB` drops sharply when `|Δr_ref| <= 400 m` while `M_RESID_WB` stays `< 0.65` (or collapses cross-buoy), seawater absorption explains the wideband gain; if `M_RESID_WB` maintains `AUC >= 0.68` (`p_date < 0.05` above `0.50`) on range-matched and cross-buoy `LONG` pairs, genuine fine spectral identity survives.
4. **`H4_IPI_DEPTH_TRAP` (Shallow-buoy surface-echo corruption of single-buoy `2–9 ms` IPI):**
   - *Pass criterion:* Across dates with both a same-depth buoy pair (`|Δdepth| <= 3.0 m`, e.g., `B↔C`) and a cross-depth buoy pair (`|Δdepth| >= 5.0 m`, e.g., `B↔A` or `B↔D`) having `>= 30` matched clicks each, same-click `Spearman(IPI_2_9_ref, IPI_2_9_other)` is strictly lower on cross-depth pairs than on same-depth pairs (`p_date < 0.05`), and cross-buoy `LONG` `AUC(M_IPI_WB)` drops below `SAME-BUOY SHORT` by `>= +0.08` (`p_date < 0.05`).

### Pre-Planned Sensitivities (in independent companion verifier `experiments/s09_wideband_hear_check.py`)
1. Zero-shared-code parity check using Newton-IRLS + independent FFT/Hilbert implementation (`tol = 1e-4` across all primary metrics).
2. Alternative reference buoy (`Rec-C` instead of `Rec-B` where 4-channel `C` is present).
3. Unmatched `SHORT` (`match_dt = False`, matching `T-1435`/`T-1858` primary), strict both-endpoints-active overlap, frozen `SHORT` model applied unchanged to `MEDIUM`/`LONG`, per-date RNG re-seeding, drop `< 24 h` adjacent dates (`2023-12-19`, `2024-01-05`), and non-`T-1030` date subset.
4. Shifted-buoy negative control (rolling partner buoy by `+5.0 s`) verifying `0` spurious 4-buoy localized tracks.
