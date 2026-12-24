# Method Specification: Timescale Decay of Single-Hydrophone Sperm Whale Click Attribution on Stationary Seafloor Tracks (`SADEON`)

**Status:** Reanalysis of reused `#1060` / `T-1435` Atlantic seafloor recordings (`0` new `SADEON` dates opened). The `SHORT (0.05–2.50 s)` outcomes on these `26` evaluation dates were previously published in [T-1435](../theories/current/adeon-click-attribution.md); the `MEDIUM (5–20 s)` and `LONG (20–60 s)` decay protocol and `H3a_ATL` pass gate below were fixed prior to running any `MEDIUM`/`LONG` evaluation on `SADEON` and are reproduced here without changing any feature, threshold, or gate, alongside explicitly labeled post-hoc sensitivity checks.

**Sources:** [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) & [SADEONP](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) — exact `26` pinned deep-lander evaluation FLACs (`13 BLE + 13 SAV`, `734.86 MB`, `16 kHz / 24-bit`, 1 nine-minute file per calendar date) pinned in [adeon-listener.sha256](adeon-listener.sha256).

**Related prior work:** Directly qualifies [T-1435](../theories/current/adeon-click-attribution.md) (`#1435`, short-lag `0.05–2.50 s` mono attribution) and informs [T-1570](../theories/current/id-adeonline.md) (`#1570`, short-horizon two-track attribution with self-update degradation), reusing unmodified 3D-DOA reference tracks from [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) ([adeon_listener.py](adeon_listener.py)) and mono-`Ch1` features from [adeon_attribution.py](adeon_attribution.py).

---

## 1. Scientific Question & Strongest Competing Explanations

[T-1435](../theories/current/adeon-click-attribution.md) showed that on short `0.05–2.50 s` click pairs from `16` multi-whale `SADEON` dates, single-hydrophone `Ch1` received level (`M_AMP`, LODO `BER = 0.2781`, `AUC = 0.7974`) and gain-invariant `16 kHz` spectral shape (`M_SPEC`, `BER = 0.2662`, `AUC = 0.8209`) strongly outperform strictly causal click rhythm (`M_ICI`, `BER = 0.4395`), yet conditional causal streaming trackers still suffered `39%–46%` within-track switch rates (and [T-1570](../theories/current/id-adeonline.md) found only `394 / 2,719` intact five-mark self-updated blocks).

**Question:** Do single-hydrophone received-level (`M_AMP`) and gain-invariant `16 kHz` spectral-shape (`M_SPEC_16K`) discrimination hold across `5–60 s` intervals on a stationary seafloor hydrophone, or do they decay sharply over tens of seconds?

- **Hypothesis (transient-continuity decay):** If short-lag `M_AMP` and `M_SPEC_16K` mainly track short-lived source–receiver geometry (such as off-axis sonar beam orientation, local propagation-path/multipath interference, or short-term range/depth stability) rather than durable individual vocal identity, then `1:1` `Δt`-matched discrimination will decay substantially from `SHORT (0.05–2.50 s)` to `MEDIUM (5.0–20.0 s)` to `LONG (20.0–60.0 s)` even on a stationary bottom receiver (`790–900 m` seafloor depth, zero vessel motion).
- **Strongest competing explanations to test via sensitivities:**
  1. *Lag-distribution or overlap-window artifact:* Widening the active-overlap gate (`±10 s` on `SHORT` to `±60 s` on `LONG`) or matching `Δt` only on `MEDIUM`/`LONG` might shift the click sample or admit non-overlapping sequential tracks as negative pairs. Tested via fixed `±10 s` overlap + strict simultaneous track-span overlap (`0` non-overlapping negative pairs) and `Δt`-matched `SHORT`.
  2. *Classifier-refit / sample-size weighting artifact:* Refitting separate LODO models per lag regime or weighting training folds by pair count rather than equal date weight might induce an apparent drop. Tested via applying a single frozen `SHORT`-trained LODO model across all lags and equal-date training weights.
  3. *3D-DOA tracker fragmentation or pooled-deployment calibration dependence:* `#1060` pools each deployment's files for 6-DOF `L_eff` calibration (with `amar679` sensitivity documented in `T-1435`) and `3D` tracks could fragment or drift over `20–60 s`. Tested via cross-tracker verification on `#1060`'s independent blind 3D tracker ([adeon_listener_check.py](adeon_listener_check.py)), measuring within-track vs between-track `3D` angular drift and raw mono feature drift (`|Δpk_dB|`, `spec_l2`), and true LODO refits dropping `< 24 h` adjacent date `2019-05-01` and excluding all `ADEON4_SAV` (`amar679`) dates.

---

## 2. Exact Protocol & Constants

### Inputs & Ground-Truth Reference Tracks (Unmodified `#1060` / `T-1435`)

- **Files:** All `26` nine-minute 4-channel `16 kHz / 24-bit` FLACs in `adeon_listener.HOLDOUT_MANIFEST` (`13 BLE + 13 SAV`, exactly `1` file per UTC date; `0` new `SADEON` dates opened). Every file is SHA-256 verified against [adeon-listener.sha256](adeon-listener.sha256) prior to decoding.
- **Reference tracks & features:** Run unmodified `adeon_listener.py` per-deployment 6-DOF orthogonal-triad calibration (`strict=True` in companion checker; `strict=False` with `assert all(passed)` in primary — identical pass on all four deployments `amar384, amar509, amar679, amar705`), `invert_3d_phys_clicks`, `track_whales_3d`, `cluster_whales_no_chaining`, `classify_track_species == "SW"`, and `check_multipath_link`. Extract the exact mono-`Ch1` per-click features from `adeon_attribution.extract_click_mono_features` and pairwise non-ICI feature vector from `adeon_attribution.compute_non_ici_pair_features` (`9` features: `M_AMP` `[0, 1]`, `M_SPEC_16K` `[2, 3, 4, 5, 6]`, `M_IPI_16K` `[7, 8]`, `M_ACOUST_16K` `[0..8]`). Zero `4`-channel TDOAs or `3D` directions enter any classifier feature.

### Pair Construction, Lag Regimes & Matching

For each date with `>= 2` `SW` tracks and `>= 30` total `SW` clicks, evaluate three lag regimes:

1. **`SHORT` (`dmin = 0.05 s`, `dmax = 2.50 s`, `match_dt = False`, `ov_w = 10.0 s`):** Direct match to `T-1435`'s short-lag overlap regime.
2. **`MEDIUM` (`dmin = 5.0 s`, `dmax = 20.0 s`, `match_dt = True`, `ov_w = 20.0 s`):** Exact `1:1` matching of same-whale and different-whale pairs inside `2.0 s` lag bins (`int(dt // 2.0)`).
3. **`LONG` (`dmin = 20.0 s`, `dmax = 60.0 s`, `match_dt = True`, `ov_w = 60.0 s`):** Exact `1:1` matching inside `2.0 s` lag bins.

Within each regime and date (`PAIR_SEED = 42`, `np.random.default_rng(42)`):
- **Active-overlap click gate:** Keep click `i` iff another click `j` within `±ov_w` belongs to a different `SW` track, is not linked by `check_multipath_link`, and has 3D angular separation `ang_dist_deg(u_i, u_j) >= 15.0°`.
- **Eligible ordered pairs `(i, j)` with `dmin <= t_j - t_i <= dmax` and both clicks active-overlap:**
  - Positive (`y = 1`): same `SW` track.
  - Negative (`y = 0`): different `SW` track, not multipath-linked, and `ang_dist_deg(u_i, u_j) >= 15.0°`.
- **Deterministic subsampling:** Before feature computation, cap each class per file at `6,000` pairs without replacement (`rng.choice`); require `>= 50` pairs per class (`MIN_PAIRS_CLASS = 50`). For `match_dt = True`, match `min(n_pos_bin, n_neg_bin)` per `2.0 s` bin without replacement, require `>= 50` matched pairs per class, and cap at `MAX_PAIRS_PER_CLASS = 4,000` matched pairs per class. For `match_dt = False`, cap each class at `4,000` pairs without replacement.

### Classifier, Unit of Inference & Primary Decision Gate (`H3a_ATL`)

- **Classifier:** Leave-One-Date-Out (LODO) class-balanced L2 logistic regression (`L2_REG = 1.0`, intercept reg `1e-6`, Newton-IRLS, standardized on training fold only, sample weights `w_i = 0.5 / n_c * N_train`, fixed decision threshold `p >= 0.50`).
- **Unit of inference:** Recording date (equal weight per eligible date; `1` file per date). Report equal-date mean `BER`, exact tie-averaged Mann–Whitney `ROC-AUC`, `95%` Student-`t` CI (`df = N - 1`), `BLE` vs `SAV` station split, leave-one-date-out deletion range, max single-date leverage, and exact two-sided `2^N` whole-date sign-flip `p_date` on `ΔAUC_d = AUC(SHORT, d) − AUC(LONG, d)` and `ΔBER_d = BER(LONG, d) − BER(SHORT, d)`.
- **Primary decision gate (`H3a_ATL`):** A model earns `PASS_DECAY` iff ALL four clauses hold simultaneously:
  1. `N >= 10` paired multi-whale dates eligible in both `SHORT` and `LONG`;
  2. `dt` matching sanity check passes on both `MEDIUM` and `LONG` (`mean dt_sanity_auc ∈ [0.48, 0.52]`);
  3. Equal-date mean `AUC` drop `SHORT → LONG >= +0.10`;
  4. Exact two-sided whole-date sign-flip `p_auc < 0.05`.

### Inherited Limitations & Post-Hoc Sensitivities (Clearly Labeled)

- **Inherited `#1060`/`T-1435` caveats:** This is a conditional benchmark on pre-extracted `#1060` 4-channel direct-path `SW` reference tracks (`35,577` `SW` clicks on the `16` overlap dates); per-deployment pooled 6-DOF calibration (`amar679` sensitivity noted in `T-1435`) means LODO isolates classifier fitting, not full-pipeline calibration. `ADEON4_2019-10_SAV.csv` lacked a `ValidatedSeismic` column (`4` scored dates), and `2019-05-01 SAV` occurred `14 h` after `2019-04-30 SAV`.
- **Post-hoc scripted sensitivities** (executed in [adeon_timescale_decay_check.py](adeon_timescale_decay_check.py), labeled post-hoc on the result page):
  1. Independent `flac -dc` WAV pipe + `L-BFGS-B` + `rankdata` + `itertools.product` parity check;
  2. Fixed `±10 s` overlap gate + strict simultaneous track-span overlap (`0` non-overlapping negative track pairs);
  3. Single frozen `SHORT`-trained LODO model applied unchanged to `SHORT`, `MEDIUM`, and `LONG`;
  4. `Δt`-matched `SHORT` (`0.25 s` bins) + equal-date training weights;
  5. Raw feature & 3D-DOA angular drift comparison (`|Δpk_dB|`, `spec_l2`, `ang_dist_deg`) for same-track vs different-track pairs across `SHORT`/`MEDIUM`/`LONG`;
  6. True LODO refits dropping `2019-05-01` (`n = 15`) and excluding all `ADEON4_SAV` / `amar679` dates (`n = 12`);
  7. Cross-tracker sensitivity using `#1060`'s independent blind 3D tracker ([adeon_listener_check.py](adeon_listener_check.py)).

---

## 3. Dated Method Clarifications (2026-12-23, Post-Review Audit)

Added after independent code review while preserving Sections 1–2 above unchanged:

- **Scope & retrospective status:** This is a retrospective Stage 1 (`HEAR`) conditional click-pair attribution reanalysis on `26` reused `#1060` / `T-1435` recording dates (`0` new dates opened); `SHORT (0.05–2.50 s)` outcomes on these dates were previously published in `T-1435`, and behavioral caller/recipient forecasting does not apply. All conclusions apply conditionally to `#1060` 3D-DOA reference tracks rather than independently verified animal IDs.
- **Exact inherited `#1060` / `T-1435` constants (reproduced unchanged from [adeon-listener-plan.md](adeon-listener-plan.md) & [adeon-attribution-plan.md](adeon-attribution-plan.md)):**
  - *4-channel detection & 3D-DOA tracking ([adeon_listener.py](adeon_listener.py)):* `16,000 Hz` sample rate; 4th-order zero-phase Butterworth `2.0–7.5 kHz` bandpass; Hilbert envelope; click trigger `min_snr >= 6 dB` (`>= 12 dB` for calibration pool), `>= 4 ms` spacing; per-deployment pooled 6-DOF orthogonal-triad calibration (`Ch3` corner, `Ch1 +Z` mast, `CV <= 6%`, `arm_leg_cv <= 6%`, Mackenzie CTD bottom sound speeds `BLE 1494.2 m/s`, `SAV 1488.1 m/s`); causal 3D tracker `track_whales_3d` (`dt <= 10.0 s`, 3D angular gate `<= 6.5°`, minimum `>= 20` clicks per track); multipath collapse `cluster_whales_no_chaining` (lowest-elevation direct path); species filter `classify_track_species == "SW"` on `Ch1` `50–7,800 Hz` full-band PSD vs quiet floor; cross-track echo veto `check_multipath_link`.
  - *Mono-`Ch1` per-click & pairwise features ([adeon_attribution.py](adeon_attribution.py)):* `M_AMP` (`2` features: `|Δpk_dB|`, `|Δrms_dB|` on `±4.0 ms` `2.0–7.5 kHz` window); `M_SPEC_16K` (`5` gain-invariant features: cosine distance & L2 distance on 12-band zero-mean log-PSD `0.5–7.8 kHz`, cosine & L2 distance on 10-band zero-mean log-PSD `2.0–7.5 kHz`, and `|Δcent_bp|` in kHz); `M_IPI_16K` (`2` gain-invariant features: `|Δipi_env_ms|` and `|Δipi_cep_ms|` over `[1.5, 8.0] ms` on `±12 ms` window).
- **RNG & pair-boundary implementation details:** Primary `adeon_timescale_decay.py` instantiates a single `np.random.default_rng(42)` per regime (`SHORT`, `MEDIUM`, `LONG`) iterating dates in sorted UTC order, and locates lag windows via `np.searchsorted(ts, ts[i] + dmin, "left")` and `np.searchsorted(ts, ts[i] + dmax, "right")` (yielding `490,591` pre-subsample `SHORT` pairs vs `490,590` under literal float subtraction `ts[j] - ts[i]` and `490,593` on integer samples). Alternative per-date RNG re-seeding, stricter both-endpoints simultaneous-track overlap, track-composition balancing between `SHORT` and `LONG`, and true LODO deletion refits are evaluated explicitly as post-hoc sensitivities in [adeon_timescale_decay_check.py](adeon_timescale_decay_check.py).

---

## 4. Dated Corrections to Inherited `#1060` Detector Summary (2026-12-23)

Added after final pre-PR code audit while preserving Sections 1–3 above unchanged. Section 3 above misstated several inherited `#1060` (`adeon_listener.py`) trigger, calibration, and tracker thresholds; the exact unmodified constants executed by `adeon_listener.py` (see [adeon-listener-plan.md](adeon-listener-plan.md)) are:

- **4-channel click trigger & pre-geometry coherence (`detect_coherent_clicks`):** `Ch1` trigger `min_trig_snr_db = 8.0 dB`, minimum peak spacing `min_peak_dist_ms = 12.0 ms`, `win_half_ms = 4.0 ms` (`±4 ms`); 4-channel coherence gate `min_snr >= 6.0 dB` (`>= 12.0 dB` for calibration pool), `min_env >= 0.70`, `min_wav >= 0.45`, closure `<= 0.030 ms`, PHAT–waveform agreement `<= 0.080 ms`, `max_lag <= 0.55 ms`.
- **6-DOF orthogonal-triad calibration (`calibrate_deployment_geometry`):** Calibration click pool selects coherent clicks with `min_snr_db >= 12.0 dB`, `min_env_r >= 0.78`, `min_wav_r >= 0.50`, `clos_ms <= 0.025 ms` (requiring `>= 20` pooled calibration clicks per deployment); acceptance requires `best_corner == 2` (`Ch3`), strict `< 6.0%` on both `rob_cv_pct` and `arm_leg_cv_pct`, `0.44 <= L_eff_m <= 0.56 m`, triad angles in `[80°, 100°]`, `tau_13_p95 >= 0.10 ms`, `tau_13_p95 + tau_13_p05 >= 0.05 ms`.
- **Physical 3D inversion & causal tracking (`invert_3d_phys_clicks`, `track_whales_3d`):** `0.88 <= ||u_raw|| <= 1.12`, `fit_rms <= 25.0 us`; causal tracker `0.0 <= dt <= 10.0 s`, strict angular gate `ang < 6.5°` (EMA `0.85/0.15`), `>= 20` clicks/track, followed by `cluster_whales_no_chaining`, `classify_track_species == "SW"`, and `check_multipath_link`.
- **Primary `SHORT` matching clarity & exploratory status:** As specified in Section 2 (`match_dt = False`), primary `SHORT` is intentionally unmatched on `Δt` to match `T-1435` (`dt AUC = 0.5202`), whereas `MEDIUM` (`dt AUC = 0.4995`) and `LONG` (`dt AUC = 0.500001`) are `1:1` `Δt`-matched; `1:1` `Δt`-matched `SHORT` (`dt AUC = 0.499999`) is evaluated as a post-hoc sensitivity. Because all `26` dates were previously seen in `#1060` / `T-1435` (`0` new dates opened), this study is an **exploratory retrospective reanalysis** rather than an unseen-date confirmation (`AGENTS.md`).
