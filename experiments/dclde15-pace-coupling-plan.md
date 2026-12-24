# Pre-registered Plan: Multi-train Click-Pace Coupling on DCLDE 2015 (`SDCLDE15`)

- **Track / PR:** `[NEW]` (will update to `T-<PR#>` after opening draft PR)
- **Owner:** `@meowfield`
- **Status:** Frozen before downloading or inspecting any `SDCLDE15` audio file
- **Date:** 2026-12-22
- **Source:** New source **`SDCLDE15`** — Scripps Institution of Oceanography (2024/2025), *DCLDE 2015 Datasets*, NOAA National Centers for Environmental Information, [doi:10.25921/shcg-1p67](https://doi.org/10.25921/shcg-1p67), public Google Cloud Storage bucket `noaa-passive-bioacoustic/dclde/2015/`. No overlap with Dominica (`S01`, `S19A`, `S04`, `S05`, `S06`), Pacific/Galapagos (`S02`, `S03`), Hawaii (`S08`), WhaleSonic (`S09`), MBARC FLIP (`SMBARC`, 2007–2008), SWFSC CCES (`S279A`, 2018), ADRIFT (`S441A`, 2021–2023), or MBARI MARS (`S470M`, 2015–2022).

## Scientific Question and Claim Limit

Does a 10-second log-inter-click-interval (log-ICI) pace change in a louder concurrent sperm whale (`Pm`) regular click train (`A`) forecast the next 10-second log-ICI pace change in a quieter concurrent click train (`B`) inside the same expert-annotated `SDCLDE15` encounter, **beyond** `B`'s own prior pace history, a within-segment circular-shift null, and a time-reversed future-cue placebo?

**Explicit claim limit:** `SDCLDE15` consists of single-channel stationary bottom-moored HARPs (200 kHz or 320 kHz, 16-bit) with **no** animal-borne movement tags and **no** multi-hydrophone caller localization. Therefore, even a positive result **cannot** establish listener behavior, causation, or Stage 4 ("Listener") progress in `assets/progress.json`; it can only establish or refute candidate multi-train acoustic pace coupling in Pacific HARP encounters.

## Competing Explanations

1. **Slow shared environment or prey-layer drift:** Two whales foraging in the same scattering layer adjust click pace together slowly. Tested by comparing the **causal cue** (`ΔlogICI_A[k-1]`) against the **future-cue placebo** (`ΔlogICI_A[k+1]`) predicting the **exact same target** `ΔlogICI_B[k]` on the exact same matched rows.
2. **Surface/bottom multipath echo splitting:** One whale's direct arrival plus surface/bottom reflection mimics two amplitude-separated trains. Screened by cross-correlogram echo-lag veto across `|Δt| ∈ [0.03, 3.00] s` in 10 ms bins (`z_max > 6.0` AND `frac_max >= 0.15`), with sensitivities at `z_max > 4.0` and no veto.
3. **Single-whale amplitude/beam sweep:** One rotating whale crosses an amplitude threshold slowly. Guarded by requiring `>= 60%` of active 10-s bins to contain `>= 2` clicks from `A` AND `>= 2` clicks from `B` simultaneously, and reported with an `IPI`-difference diagnostic (`|med(IPI_A) - med(IPI_B)| >= 0.3 ms` sensitivity).
4. **Autocorrelation / mean reversion in `B`:** Tested by placing `FULL` directly against `BASE` (which includes `ΔlogICI_B[k-1]` and centered `logICI_B[k-1]`) and a 500-draw within-segment circular-shift null (`>= 60 s` shift).
5. **Non-sperm-whale click contamination:** Guarded by restricting strictly to NOAA/Scripps analyst-annotated `Pm` intervals and rejecting broadband clicks with `18–45 kHz` RMS exceeding `2–12 kHz` RMS by `> +3.0 dB`.
6. **Loudness/tracker leakage:** Diagnosed by also running the reverse direction (`B -> A`) on the exact same segments.

## Pre-registered Data Split and Deterministic File Selection

Manifest frozen in [dclde15-manifest.tsv](dclde15-manifest.tsv) (metadata only; zero audio fetched before commit #1):

- **DEV (8 UTC dates, Southern California 2009–2010):** `SOCAL-E hf_dev` (1 date: `2009-04-23`) and `SOCAL-R hf_dev` (7 dates: `2009-11-06`, `2009-11-07`, `2009-11-08`, `2009-11-10`, `2010-04-13`, `2010-04-17`, `2010-04-18`). Used only to verify `.x.flac` decoding and pipeline integrity.
- **EVAL (16 UTC dates, Channel Islands & Diablo Canyon 2012–2013, held out geographically and temporally):**
  - `CINMS-B hf_dev` (2 dates: `2012-04-16`, `2012-04-17`)
  - `CINMS-C hf_dev` (4 dates: `2012-04-07`, `2012-04-08`, `2012-04-13`, `2012-11-05`)
  - `DCPP-C hf_dev` (8 dates: `2012-12-09`, `2012-12-11`, `2012-12-12`, `2012-12-14`, `2013-02-05`, `2013-02-06`, `2013-02-07`, `2013-02-09`)
  - `DCPP-C hf_eval` (2 dates: `2013-03-11`, `2013-03-13`)
- **Excluded malformed annotation rows (CSV date typos identified before downloading audio):**
  - `SOCAL-E hf_dev` row 66 (`2009-04-23T13:11:32.0` to `2012-04-23T13:11:48.0`, 3-year typo)
  - `SOCAL-R hf_dev` row 178 (`2010-04-18T04:27:34.0` to `2010-04-28T04:59:31.0`, 10-day typo)
  - `DCPP-C hf_dev` row 103 (`2013-02-06T20:13:23.0` to `2013-03-12T20:35:59.0`, 34-day typo)
- **Unavailable raw audio in GCS (recorded transparently):** `CINMS-C hf_eval` (`2012-06-19`, 4 `Pm` rows) and `SOCAL-E hf_eval` (`2009-01-21`, 10 `Pm` rows) have annotation CSVs but no matching `.x.flac` deployments in the public bucket.
- **Deterministic file rule:** For each `(site, split, date_utc)`, select the single `.x.flac` file with the largest merged annotated `Pm` overlap duration on that UTC date (ties broken chronologically). Peak disk stays under 500 MB by streaming one `.x.flac` at a time (largest file: 489.6 MB), computing its full 64-character SHA-256, decoding only the annotated `Pm` intervals via `ffmpeg` stdout pipe, and immediately deleting the raw `.x.flac`.
- **Short-span abstentions:** Files whose total annotated `Pm` overlap is `< 60 s` (namely `CINMS-C 2012-04-07` at `15.8 s` and `DCPP-C 2013-03-13` at `33.0 s`) are logged as `abstain_short_span` and not downloaded.

## Fixed Signal Processing and Feature Pipeline

1. **Decoding:** Read actual sample rate `fs` (200 kHz or 320 kHz) from `ffmpeg` header inspection; decode annotated `Pm` segments as mono `float32` PCM via stdout pipe in 60-s chunks. No WAV written to disk.
2. **Filtering (4th-order zero-phase Butterworth SOS):**
   - Primary click band: `2–15 kHz`
   - Species-purity check bands: `2–12 kHz` vs `18–45 kHz`
3. **Click detection (per 10-s block):**
   - Robust noise floor `σ = 1.4826 * median(|x_2_15|)`
   - Threshold `max(6.0 * σ, 0.002)`, refractory spacing `15 ms` (retaining strongest peak inside refractory window).
   - Reject click if `20 * log10(rms_18_45 / rms_2_12) > +3.0 dB` over `[t - 1 ms, t + 4 ms]`.
   - Record `ipi_ms`: lag of maximum normalized envelope autocorrelation in `[1.8, 9.0] ms` over `[t - 1 ms, t + 14 ms]` if peak `>= 0.25`, else `NaN`.
4. **Segment qualification and two-train separation (`A` = louder, `B` = quieter):**
   - Require contiguous annotated `Pm` overlap segment duration `>= 60 s` and `>= 60` clean clicks.
   - Compute 1-D Otsu threshold `θ` on `log10(amp)` across clean clicks in the segment (strictly marginal amplitude distribution; no temporal coupling used).
   - Require mean log10 separation `μ_A - μ_B >= 0.25` (`>= 5.0 dB`), `N_A >= 25`, and `N_B >= 25`.
   - Require **interleaved concurrency:** at least `60%` of active 10-s bins (bins with `>= 1` click from either stream) contain `>= 2` clicks from `A` AND `>= 2` clicks from `B`.
5. **Echo/multipath veto (primary):**
   - Compute raw click-time cross-correlogram `C_AB(Δt)` over `|Δt| ∈ [0.03, 3.00] s` in 10 ms bins.
   - For each bin `b`, baseline `med_local(b)` and `mad_local(b)` are computed over surrounding `±10` bins excluding `[b-1, b+1]`.
   - `z_max = max_b (C_AB(b) - med_local(b)) / max(1.0, 1.4826 * mad_local(b))` and `frac_max = max_b C_AB(b) / max(1, min(N_A, N_B))`.
   - Veto the entire segment if `z_max > 6.0 AND frac_max >= 0.15`.
6. **Within-stream regular ICIs and 10-s binning:**
   - Within `A` and `B` separately, keep consecutive click intervals in `[0.25, 2.00] s` (regular echolocation range).
   - For each non-overlapping 10-s bin `k`, `r_X[k] = median(ln(ICI))` if `>= 3` regular ICIs start in bin `k`, else `NaN`.
   - `y_X[k] = r_X[k] - r_X[k-1]`.
7. **Target rows and matched causal vs future-placebo subset:**
   - Primary prediction time: end of bin `k-1`.
   - Target: `y_B[k]` (change from bin `k-1` to bin `k`).
   - Primary row qualifies when `r_B[k]`, `r_B[k-1]`, `r_B[k-2]`, `r_A[k-1]`, `r_A[k-2]` are all finite.
   - Matched future-placebo subset additionally requires `r_A[k+1]` and `r_A[k]` finite so `y_A[k+1]` exists for the **exact same target `y_B[k]`**.

## Frozen Models, Scoring, Nulls, and Verdict Gates

- **Models** (ridge regression, `λ = 1.0`, predictors z-scored on training dates only, intercept unpenalized, fitted via **leave-one-date-out cross-validation** across qualifying dates in `EVAL`, and separately across `DEV` for diagnostics):
  - `BASE`: `[1, y_B[k-1], r_B[k-1]]`
  - `FULL`: `[1, y_B[k-1], r_B[k-1], y_A[k-1]]`
  - `FUTURE`: `[1, y_B[k-1], r_B[k-1], y_A[k+1]]` (exact matched subset)
- **Unit of scoring:** UTC date. A date qualifies if it has `>= 10` valid primary rows after all exclusions and vetoes.
- **Primary score:** Equal-date mean `ΔMSE = MSE_base - MSE_full` and relative skill `ΔMSE / MSE_base`.
- **Nulls & diagnostics:**
  - `SHIFT`: 500 fixed-seed (`seed = 20261222`) within-segment circular shifts of `A`'s bin series `r_A` by an offset drawn uniformly from `[6, T-6]` bins (`>= 60 s`), preserving `A`'s marginal autocorrelation; skip segments with `T < 13` bins (exclude from shift comparison if unshiftable, or require `T >= 13`).
  - `FUTURE` placebo: equal-date mean `ΔMSE_fwd - ΔMSE_future` on matched rows.
  - Reverse direction `B -> A`, echo veto sensitivities (`z > 4.0`, no veto), `|ΔIPI| >= 0.3 ms` subset, site breakdown, leave-one-date-out dominant-date drop, and 2,000-draw date-level bootstrap 95% CI.
- **Pre-registered verdict criteria on `EVAL`:**
  - **`supported` (candidate coupling only, NOT listener causation):** ALL 5 gates pass:
    1. Coverage: `>= 5` qualifying EVAL dates, `>= 100` qualifying EVAL rows, and `>= 2` distinct EVAL sites.
    2. Skill & direction: equal-date mean `ΔMSE > 0`, relative skill `ΔMSE / MSE_base >= 0.01`, AND LODO `β_A > 0` in `> 50%` of qualifying dates.
    3. Circular-shift null: one-sided `p_shift < 0.05` (observed equal-date `ΔMSE` beats `> 95%` of 500 shifts).
    4. Future-cue placebo: equal-date mean `ΔMSE_fwd - ΔMSE_future > 0` on the matched subset.
    5. Dominant-date robustness: removing the single date with the most qualifying rows leaves equal-date mean `ΔMSE > 0`.
  - **`failed`:** Coverage gate (1) passes, AND at least one of: `ΔMSE <= 0`, relative skill `< 0.01`, `p_shift >= 0.05`, or `ΔMSE_fwd <= ΔMSE_future`.
  - **`inconclusive`:** Coverage gate (1) fails (too few qualifying multi-train dates/rows/sites in `EVAL`), OR gates (1)–(4) pass while only gate (5) (dominant-date robustness) fails.

## Reproducibility and Deliverables

- Independent zero-shared-code verifier (`experiments/dclde15_pace_coupling_check.py`) recomputing stats and spot-checking raw metrics.
- Offline table replay (`experiments/dclde15_pace_coupling_replay_table.py`, `< 5 s`) reproducing every score from committed derived rows (`experiments/dclde15-pace-coupling-rows.tsv`, zero raw audio or coordinates).
- Full 64-character SHA-256 archive manifest (`experiments/dclde15-pace-coupling-archives.sha256`).
