# Frozen Plan: Level-Invariant Physical Wearer-vs-Other Caller Attribution on Raw Tag Audio

- **Track:** `[NEW]` (will rename to `T-<PR#>` once the draft PR exists)
- **Owner:** `@meowfield` (autonomous research run using Antigravity)
- **Date frozen:** 2026-12-22 (before downloading or inspecting any S04/S07 audio waveforms or feature-label outcomes)
- **Stage / Mission:** Stage 1 (`HEAR`, 3/4 -> 4/4 candidate test). Strictly complementary to existing caller tracks.

## 1. Non-Duplication Check Against Existing Tracks and Open PRs

| Prior track / PR | What it tested | How this plan differs |
| --- | --- | --- |
| `T-71` (`voice-marker.md`) | S19A table-IPI signature matching on 2014-2016 tags (inconclusive, 8 far views). | Raw waveforms only; no table IPI used as a classifier feature. |
| `T-202` (`sensor-shape.md`) | Cross-receiver log-spectral shape matching of the same event (S04 paired tags vs S09 bottom array). | Single-tag wearer-vs-other attribution using propagation and within-coda coherence physics. |
| `T-215` (`spectral-change.md`) | Between-click spectral differences (S182C) for naming individuals across dates. | Binary wearer vs non-wearer physical classification; no individual IDN naming. |
| `T-297` / `T-747` (`pair-range.md`, `pair-voice.md`) | Paired-tag arrival delays and bout-level table IPI on S01/S19A. | Raw audio physics on S04 + S07, tested out-of-date; paired tags used only as an independent diagnostic check. |
| `T-21` (`role-one.md`) | Role 1 double credits in S01 tables. | Uses waveforms to test a physical classifier, not table role conflicts alone. |
| `T-748` (`caller-audio.md`) | Level (`peak`), envelope-autocorr IPI distance to a 75th-pct loud reference, and spectral centroid on S04 + S07. Found labels behave as loudness (AUC 0.94-0.99) and audio IPI/centroid add nothing measurable. | Excludes raw level, SNR, clipping, IPI distance-to-reference, and spectral centroid from `M2`. Tests **within-coda cross-click envelope/waveform coherence, within-coda IPI dispersion (`ipi_mad_ms`), autocorrelation peak crispness (`acf_peak`), background-subtracted direct-to-early-multipath ratio (`d2m_db`), and onset P0 energy share (`p0_share`)**, plus noise-equalized SNR controls and 12-date boat stranger rejection. |
| `T-749` (`two-tag-labels.md`) | Arrival order on S04 `a15/b19`, `a16/b21` (290 s; evidence gap). | Uses those 22 links only as a secondary diagnostic on `M2`, not the primary test. |
| `T-787` (`focal-band.md`) | First-click low/high energy ratio (`0.5-2.5 kHz / 3-18 kHz`, 4 ms) on S04 + S07 (failed). | Does not use `0.5-2.5 / 3-18 kHz` spectral tilt. Tests multi-click coherence, pulse-train consistency, and time-domain direct-to-multipath structure. |
| `T-914` (`stereo-caller-label.md`) | Stereo TDOA difference between pairs of codas on S07 `sw061b` (two-source separator only). | Mono physics classifier (`ch0` only on stereo clips) tested out-of-date; stereo TDOA is used strictly as an independent label-free validation check on `sw061b`. |
| `T-1395`, `T-1399`, `T-1407` (open PRs) | Individual `IDN` classification and omitted-caller rejection on S07 44.1 kHz boat clips using spectral bands and 2-5 ms delay profiles. | Does not classify individual `IDN`s. Uses S07 44.1 kHz boat clips (`1-362`, 12 dates in 2005) solely as an out-of-distribution **zero-wearer false-alarm / stranger rejection** stress test. |
| `T-615`, `T-685` | S04 4-click IPI vs worksheet (`T-615`); S19A table IPI1-3 steadiness as listener timing cue (`T-685`). | Waveform-based wearer-vs-other attribution, no timing/turn prediction. |

## 2. Scientific Question and Physical Hypothesis

- **Acoustic distinction:** Strictly dimensionless, level-invariant physical features of a single coda's waveform (`2-20 kHz`, 4th-order zero-phase Butterworth bandpass, native sampling rate for energy/envelope features and common 60 kHz grid for waveform cross-correlation):
  1. `env_coh`: Median pairwise Pearson correlation of pre-click-baseline-subtracted Hilbert envelopes over `[-1.0, +8.0] ms` across distinct clicks in the coda. Wearer hypothesis: **higher** (rigid head-to-tag body path yields repeatable multipulse envelope shape across clicks).
  2. `wav_coh`: Median pairwise shift-tolerant (`|tau| <= 0.15 ms`) maximum absolute normalized cross-correlation of bandpass click waveforms over `[-0.5, +6.0] ms`, linearly interpolated onto a common 60 kHz grid. Wearer hypothesis: **higher** (rigid body path preserves fine multipulse phase structure; swimming non-wearers vary in aspect and Lloyd's-mirror phase).
  3. `ipi_mad_ms`: Median absolute deviation (ms) of per-click Hilbert-envelope autocorrelation lag peaks searched in `[1.5, 5.5] ms` over `[-1.5, +10.0] ms` (clicks with peak height `>= 0.05`, requiring `>= 3` such clicks; transformed as `log1p(ipi_mad_ms / 0.05)` in the linear model). Wearer hypothesis: **lower** dispersion (consistent internal head reflection geometry; aligns with `T-748`'s observation of 0-1% wearer vs 17-30% non-wearer IPI errors).
  4. `acf_peak`: Median across clicks of the peak normalized mean-subtracted Hilbert-envelope autocorrelation height in `[1.5, 5.5] ms`. Wearer hypothesis: **higher** (cleaner multi-pulse periodicity inside the click).
  5. `d2m_db`: Median across clean non-colliding clicks of `10 * log10(p_d_net / p_m_net)`, where `p_d_net` and `p_m_net` are background-noise-subtracted mean squared bandpass amplitudes in the direct click body `[-0.5, +6.0] ms` and the early multipath tail `[+8.0, +25.0] ms`, with noise variance `sigma_n^2 = median(bp[-10.0, -2.0 ms]^2) / 0.454936` (each net power floored at `0.1 * sigma_n^2`). Wearer hypothesis: **higher** (direct head-coupled energy dominates early water-path/surface-reflection multipath, whereas non-wearers at range incur earlier grazing surface reflections).
  6. `p0_share`: Median across clicks of the fraction of excess bandpass energy `max(bp^2 - sigma_n^2, 0)` in `[-0.5, +1.5] ms` out of `[-0.5, +10.0] ms` (clipped to `[0, 1]`). Hypothesis: backward-path P0 vs forward-bounced P1 energy balance differs between wearer (tag behind phonic lips) and non-wearer (direction signed solely by training dates, never hand-tuned).
- **Prediction time:** End of the coda (`last_click + 25 ms`), using only samples from that single coda (zero future codas, zero turn/timing gaps, zero `ICI`, zero `TsTo`, zero coda type, zero role history, zero table IPI).
- **Caller / target:** Binary `is_wearer` (`1` = `Focal = 1` tag-wearer credit, `0` = `Focal = 0` non-wearer credit). Caveat explicitly carried from `T-748`: `Focal` credits on S04/S07 track loudness (`AUC 0.94-0.99`), so agreement with `Focal` alone cannot prove biological identity without passing level-matched, unclipped, SNR-equalized, and multi-receiver controls.
- **Strongest competing explanation:** Received loudness, SNR, and clipping saturation (33-35% of wearer clicks clip on `sw140a` and `sw143a`). Secondary rival: hardware/recording-system domain shift (60 kHz mono S04 vs 120 kHz stereo S07 vs 44.1 kHz boat hydrophone S07).
- **Forbidden features in `M2`:** Any raw amplitude (`peak`, `rms`, `dBFS`), SNR, clipping indicator, `Intensity`, table `IPI`, `IPI` distance to reference, `ICI`, `Duration`, `nClicks`, turn timing, or spectral centroid.

## 3. Data, Splits, Overlap, and Eligibility

| Source | Role | Recording dates | Tags / files | Rate / ch | Independence note |
| --- | --- | --- | --- | --- | --- |
| `S04` (Gubnitsky et al. 2025) | Primary LODO tag panel | `2018-05-20` (`sw140a`, `sw140b`), `2018-05-23` (`sw143a`) | 27 launch + 3 overlapping (`b19`, `b21`, `b26`) FLAC/XLS pairs | 60 kHz mono | Launch inventory excludes `b19`, `b21`, `b26` from primary scoring to prevent duplicate views of the same 22 codas; those 3 clips are used only in the dual-tag diagnostic. Sheets with blank `Focal` (`b7,8,28,30,31,33,36,38`) are excluded from binary classification. |
| `S07` tag block `1204-1422` (Paradise et al. 2025, CC BY 4.0) joined to `S19A` lines `2-219` (Assayag et al. 2026) | Primary LODO tag panel + stereo TDOA check | `2015-03-02` (`sw061b`) | 218 matched WAVs (clip `1390` unmatched, excluded) | 120 kHz stereo (`ch0` only for `F_phys`) | Sequence join by first-appearance `REC`, `Whale`, line (`Duration + 1 s` matches within 2 samples for all 218). Note: many S07 clips share exact PCM overlaps (T-83), so clips on `2015-03-02` are NOT independent encounters; the date is the unit of holdout. |
| `S07` boat block `1-362` (Paradise et al. 2025, CC BY 4.0) joined to `S01` `DominicaCodas.csv` lines `611-972` via `T-1011` `clip-rows.csv` | Zero-wearer OOD stranger-rejection test | 12 dates in Jan-Mar 2005 (`2005-01-23` through `2005-03-02`) | 362 WAVs | 44.1 kHz mono | Boat towed hydrophone, zero tagged whales wearing the recorder. Hardware/system differs from DTAG-3; reported explicitly with domain-shift caveat. |

- **Already seen before freezing:** Published summaries of `T-748`, `T-787`, `T-914`, `T-749`, `T-202`, `T-215`, `T-1011`, and `S01`/`S19A` metadata row counts (2005 date counts). Zero S04 or S07 waveforms were downloaded or inspected before this plan commit.
- **Exact split:** Strictly leave-one-date-out (LODO) over the 3 tag dates (`2015-03-02`, `2018-05-20`, `2018-05-23`). Standardizers and L2 logistic regression weights (`C = 1.0`, inverse-class-balanced? No: un-reweighted MLE with L2 penalty so probabilities are calibrated to base rate; training prevalence also reported) are fitted **exclusively** on the 2 training dates and evaluated on the held-out 3rd date.
- **Eligibility & abstention:**
  - Require a binary `Focal` label (`0` or `1`) on tag codas.
  - Locate each marked click as the maximum Hilbert envelope peak within `+-2.0 ms` of the marked click time (`+-5.0 ms` on boat clips `1-362`).
  - For `S04`, flag any click having another marked click (same or different row) inside `[-10.0, +26.0] ms` as colliding; exclude colliding clicks from `d2m_db` and `p0_share`, and keep all non-border clicks within file bounds (`>= 10 ms` pre, `>= 25 ms` post).
  - Require `>= 3` usable clicks for pairwise coherence (`env_coh`, `wav_coh`), `>= 3` clicks with `acf_peak >= 0.05` for `ipi_mad_ms`, and `>= 2` clean non-colliding clicks for `d2m_db`. Otherwise mark `eligible = 0` and log the exact exclusion reason.
  - Abstention band for calibrated-decision reporting: `0.2 < P < 0.8` (same as `T-748`). Primary forced metrics use `P >= 0.5`.

## 4. Models, Baselines, Controls, and Nulls

- **Models (identical L2 logistic regression, Newton-Raphson / L-BFGS, `lambda = 1.0`, standardized using training-date mean/SD only):**
  - `M0`: Training-date constant class prior.
  - `M1_rel`: `rel_level_db` (`coda_peak_dbfs - 75th_pct_tag_peak_dbfs`, label-free per-tag reference as in `T-748`) + `snr_db` (median `10 * log10(p_d_raw / sigma_n^2)`).
  - `M1_raw`: `peak_dbfs` + `snr_db`.
  - `M1_clip`: `rel_level_db` + `snr_db` + `clipped_frac`.
  - `M2`: **6 `F_phys` features only** (`env_coh`, `wav_coh`, `log1p(ipi_mad_ms / 0.05)`, `acf_peak`, `d2m_db`, `p0_share`). Zero loudness, SNR, or clipping.
  - `M3`: `M1_rel` + 6 `F_phys` features (incremental gain over loudness + SNR).
- **Controls and falsification tests:**
  1. **Unclipped-only subset** (`max |raw| < 0.999` across all click windows `[-1.0, +10.0] ms` of the coda): re-score `M1_rel`, `M2`, `M3` (and refit LODO on unclipped rows only as well as evaluating the all-row models on unclipped rows).
  2. **Disjoint `+-3.0 dB` RMS level-matched opposite-label pairs** within each recording (greedy minimum `|dB_diff|` without reuse; all pairs and unclipped-only pairs): test whether `M2` picks the wearer above chance (`> 60%`) and beats `M1_rel`.
  3. **Noise-injection SNR-equalization control:** For each eligible unclipped wearer coda whose `snr_db > tag_median_nonwearer_snr_db + 1.0`, inject quiet background noise taken from the same recording (`>= 50 ms` from any marked click; fallback to band-matched synthetic Gaussian noise if insufficient quiet frames exist, logging fallback count) scaled to match the tag's median non-wearer `snr_db`. Re-extract all 6 `F_phys` features and score with the frozen training-date `M2` against unclipped non-wearer codas.
  4. **Stratified within-loudness-quartile label permutation null** (1,000 permutations within each `(tag, rel_level_db_quartile)` stratum): evaluates whether `M3`'s log-loss gain over `M1_rel` (and `M2`'s AUC) exceeds chance conditional on loudness!
  5. **Pre-click time-shift placebo (`-30 ms`):** Re-extract `F_phys` shifted `-30 ms` earlier (avoiding `T-748`'s `+30 ms` reverberation flaw) and verify `M2` AUC collapses toward 0.50.
  6. **Time-reversed waveform control:** Reverse each click snippet `[-10.0, +25.0] ms` before computing `d2m_db` and `p0_share`; verify physical asymmetry flips (`d2m_db` falls markedly on wearers).
  7. **Stranger-whale rejection:** (a) Same-tag far-IPI non-wearer codas (`|table_ipi - wearer_median_table_ipi| > 0.25 ms`, also reported strictly for `table_ipi > wearer_med + 0.25 ms` and `2.0 <= table_ipi <= 5.0 ms` to guard against `IPI/2` table errors); (b) 12-date `S07` boat-hydrophone clips `1-362` (zero wearers), scored with all-3-date `M2` and each 2-date LODO fold.
  8. **Multi-receiver ground-truth checks (label-free):**
     - `S07` stereo `sw061b`: independent `ch0`/`ch1` GCC TDOA (1 ms Hann, `+-50 us`, x16 FFT interpolation) on overlapping pairs (`|dTDOA| > 4 us` -> two sources) and descriptive inspection of quiet `T-1232`-style codas (`Focal = 0`, `|table_ipi - wearer_med| <= 0.10 ms`, on-wearer TDOA track within `3 us`).
     - `S04` dual-tag overlap (`a15/b19`, `a16/b21`): check `M2` on neither-credited (third-whale), single-credited, and double-credited matched codas.

## 5. Frozen Verdict Criteria (Unbendable)

All primary scores use **equal-date means** across the 3 tag dates (`2015-03-02`, `2018-05-20`, `2018-05-23`).

- **SUPPORTED (physically informative beyond loudness)** requires **ALL 6** gates:
  1. `M2` LODO equal-date mean ROC-AUC `>= 0.75`, every date ROC-AUC `>= 0.65`, and equal-date mean forced balanced accuracy `>= 0.65`.
  2. `M3` beats `M1_rel` on **all views**: equal-date mean log loss drops by `>= 0.05 bits` (or ROC-AUC rises by `>= 0.02`) on `>= 2/3` dates AND improves in mean; AND on **unclipped views**, `M3` beats `M1_rel` in equal-date mean log loss and ROC-AUC with stratified within-loudness-quartile permutation `p <= 0.05`.
  3. On disjoint `+-3.0 dB` RMS level-matched opposite-label pairs (`>= 20` pairs across `>= 2` dates), `M2` wearer-ranking accuracy `> 0.60` and strictly exceeds `M1_rel`.
  4. Under SNR-equalizing noise injection, `M2` equal-date mean ROC-AUC stays `>= 0.65`.
  5. Calibration: `M2` equal-date mean 10-bin ECE `<= 0.12` (or abstaining balanced accuracy `>= 0.85` with abstention rate `<= 0.40`).
  6. Same-tag far-IPI stranger false-wearer rate `<= 0.25` at `P >= 0.5` and `<= 0.10` at `P >= 0.8`.
- **FAILED / RETIRED** if ANY of:
  - `M2` equal-date mean ROC-AUC `< 0.65`; OR
  - On unclipped views `M3` fails to beat `M1_rel` AND `M2` scores `<= 0.55` (or fails to beat `M1_rel`) on `+-3.0 dB` level-matched pairs; OR
  - SNR-equalized `M2` equal-date mean ROC-AUC `< 0.55` (indicating the physical features reflect SNR/loudness in disguise).
- **INCONCLUSIVE** otherwise (e.g., missed sample floors or mixed gates).

## 6. Note on Redistribution and Reproducibility

No raw audio, waveforms, click timestamps (`ToA`), verbatim worksheet `IPI`/`Intensity` columns, or absolute local paths are committed. The repository stores:
- `experiments/wearer-physics-plan.md` (this frozen plan)
- `experiments/wearer_physics.py` (primary streaming extraction and LODO scorer, with `--selftest`)
- `experiments/wearer_physics_check.py` (independent zero-shared-code verification script)
- `experiments/wearer-physics-rows.tsv` (derived per-coda dimensionless features, binary flags, SNR/relative-level summaries, and out-of-fold probabilities only; no raw audio/timestamps/table values)
- `experiments/wearer-physics-archives.sha256` (full 64-character SHA-256 checksums of every source archive file read)
- `experiments/wearer_physics_replay_table.py` (fast `< 5 s` offline replay reproducing every reported metric directly from `wearer-physics-rows.tsv`)

S04 and S19A carry no standalone dataset licence; S07 is CC BY 4.0 (Paradise et al. / DSWP). Stage 1 (`assets/progress.json`) will be edited **only** if all frozen gates pass AND loudness-label circularity is genuinely resolved by independent physics checks (otherwise left at 3/4).
