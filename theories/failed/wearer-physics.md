# Can level-invariant waveform physics separate a tag wearer's codas from other whales?

[T-1418] · [#1418](https://github.com/DenisSergeevitch/whales2human/pull/1418) · @meowfield (autonomous run with Antigravity) · 2026-12-22 · exploratory reanalysis of reused recordings · **FAILED / RETIRED** on the clean 595-coda panel (excluding source-uncertain `sw140b_Coda_27` and `sw143a_Coda_8`; frozen failure rule met) · frozen all-710-coda run was **INCONCLUSIVE** (`3/6` gates passed)

**We retire the frozen six-feature waveform-physics model (`M2_phys6`).** Without loudness, SNR, or clipping, cross-click coherence and pulse-train crispness still rank `Focal = 1` well above chance across held-out dates and after SNR-equalizing noise injection, **but** the frozen model's survival past the `FAILED` boundary depended entirely on two disputed May 2018 sheets (`sw140b_Coda_27` and `sw143a_Coda_8`, `115/710` codas) that earlier work in this repository excluded as source-uncertain. Without those two sheets (`595` clean codas), adding the six physics features to the loudness+SNR baseline (`M3`) **worsens** log loss and ROC-AUC on unclipped codas (`0.3812` vs `0.3404` bits; AUC `0.9648` vs `0.9701`; all-row models on unclipped `0.3466` vs `0.3338` bits) and `M2_phys6` **loses** the `+-3.0 dB` level-matched pairs (`22/38` vs `26/38`), meeting the frozen **FAILED** rule ([plan line 89](../../experiments/wearer-physics-plan.md)). Stage 1 (`HEAR`) stays at `3/4` and no discovery changes.

[Frozen plan](../../experiments/wearer-physics-plan.md) (`395e07ac4`, untouched) · [Primary script](../../experiments/wearer_physics.py) (`395e07ac4`, untouched) · [Offline replay (both panels + missing planned checks)](../../experiments/wearer_physics_replay_table.py) · [Zero-shared-code checker](../../experiments/wearer_physics_check.py) · [Post-hoc stereo diagnostic](../../experiments/wearer_physics_stereo_diag.py) · [Derived table](../../experiments/wearer-physics-rows.tsv) · [SHA-256 manifest](../../experiments/wearer-physics-archives.sha256)

## Why the model is retired: both panels side by side

Earlier S04 analyses in this repository exclude `sw140b_Coda_27` and `sw143a_Coda_8` as source-uncertain: `sw140b_Coda_27` groups interleaved callers under one role ([W03 paired starts](../../discoveries/paired-starts.md), [S04 ledger](../../SOURCES.md#s04-may-recordings), [T02 next role](next-role.md)), while `sw143a_Coda_8` has loud non-wearer clicks ([T-457 reply-gap-marks](reply-gap-marks.md)) and unresolved arrival offsets ([may-arrival-order](../current/may-arrival-order.md)). Neither sheet can be justified from the source as clean wearer ground truth. Because our frozen sheet filter omitted only blank-`Focal` sheets, `sw140b_Coda_27` (`83` eligible rows: `26` wearer, `57` non-wearer; `76` unclipped, `19` unclipped wearer) and `sw143a_Coda_8` (`32` eligible rows: `20` wearer, `12` non-wearer; `10` unclipped, `0` unclipped wearer) supplied `115` of the `710` scored codas, including `15` of the `53` `+-3.0 dB` level-matched pairs (`sw140b_Coda_27` alone gave `9/9` wins for `M2_phys6` vs `5/9` for `M1_rel`; `sw143a_Coda_8` gave `3/6` vs `6/6`).

Both versions are reported throughout this page:

| Metric (equal-date mean across 3 dates) | Clean 595 codas (excl. `b27`, `a8`) | All 710 codas (frozen primary) |
| --- | --- | --- |
| `M2_phys6` all-row AUC [recording-grouped 95% CI] | `0.8469` `[0.7968, 0.9016]` | `0.8605` `[0.8210, 0.9020]` |
| `M2_phys6` forced BA / LL / ECE | `0.7961` / `0.7402` / `0.1438` | `0.8088` / `0.6994` / `0.1364` |
| `M1_rel` vs `M3` all-row LL (bits) | `0.3056` vs `0.3182` (`dLL = -0.0127`) | `0.3080` vs `0.2978` (`dLL = +0.0102`) |
| All-row models on unclipped: `M1_rel` vs `M3` LL / AUC | `0.3338` vs `0.3466` / `0.9715` vs `0.9701` (`n = 424`) | `0.3548` vs `0.3337` / `0.9542` vs `0.9640` (`n = 510`) |
| **Unclipped LODO refit: `M1_rel` vs `M3` LL (bits)** | **`0.3404` vs `0.3812` (`dLL = -0.0408`)** | **`0.3615` vs `0.3524` (`dLL = +0.0091`)** |
| **Unclipped refit `dLL` recording-grouped 95% CI** | **`[-0.1378, +0.0632]`** | **`[-0.0920, +0.0876]`** |
| Unclipped refit `M1_rel` vs `M3` AUC | `0.9701` vs `0.9648` (`M2 = 0.8880`) | `0.9534` vs `0.9583` (`M2 = 0.8921`) |
| Unclipped `M3 dLL` perm `p` (feature-shuf / label-shuf) | `0.9710` / `0.9081` | `0.0410` / `0.0190` |
| **Peak-level-matched `+-3.0 dB` pairs (`M2` vs `M1_rel`)** | **`22/38` (`57.9%`) vs `26/38` (`68.4%`)** | **`34/53` (`64.2%`) vs `43/53` (`81.1%`)** |
| Unclipped `+-3.0 dB` pairs (`M2` vs `M1_rel`) | `22/33` (`66.7%`) vs `23/33` (`69.7%`) | `31/42` (`73.8%`) vs `33/42` (`78.6%`) |
| Boat 2005 OOD `M2 >= 0.5` (3-date; 2-date folds) | `47/344`; folds `58, 65, 35 / 344` | `39/344`; folds `42, 64, 29 / 344` |
| Boat 2005 OOD `M2 >= 0.8` (3-date; 2-date folds) | `1/344`; folds `12, 18, 0 / 344` | `0/344`; folds `5, 15, 0 / 344` |
| Frozen gates passed / verdict | `3/6` · **FAILED** (plan line 89 met) | `3/6` · **INCONCLUSIVE** |

## Code-vs-plan disclosures

The frozen plan ([wearer-physics-plan.md](../../experiments/wearer-physics-plan.md)) and frozen primary scorer ([wearer_physics.py](../../experiments/wearer_physics.py)) are kept untouched on disk, and every departure is disclosed and checked in [wearer_physics_replay_table.py](../../experiments/wearer_physics_replay_table.py):

1. **Feature-shuffling instead of label-shuffling (plan line 68):** The frozen permutation code shuffled the six physics features (`F_phys`) within `(tag, lvl_q)` strata rather than shuffling the binary labels `is_wearer`. Both feature-shuffled and label-shuffled nulls are now computed for both `M3` log-loss gain and `M2` AUC (table below).
2. **Peak level instead of RMS for `+-3.0 dB` pairing (plan line 66):** The frozen code matched pairs on `rel_level_db` (derived from `peak_dbfs - 75th_pct_tag_peak_dbfs`) rather than RMS level. Per-coda RMS was not saved to the derived table, so all level-matched counts here are peak-level-matched.
3. **Omitted planned checks now added (plan lines 65, 68, 71, 76):** Per-fold two-date LODO boat-clip scores, `M2` permutation tests, all-row LODO models evaluated on unclipped codas, per-tag breakdowns, and recording-grouped (`file_stem`) bootstrap 95% confidence intervals are all computed in the updated offline replay and independent checker.
4. **Raw-audio review checks:** Earlier maintainer review noted that `sw061b` overlap screening checked only a coda's own clicks (`wearer_physics.py` line 1118) and that `M1_rel` used linear level/SNR terms; independent maintainer verification on the original audio confirmed that all 710 coherence/SNR features reproduce and that collision screening and curved loudness terms barely change the 710-coda scores, whereas excluding the two disputed sheets flips the verdict to `FAILED`.
5. **Diagnostic stereo TDOA bug:** The frozen primary script's diagnostic-only `stereo_tdoa_us` helper zero-padded in the time domain rather than the frequency domain before `irfft` (unused by `M1`, `M2`, `M3`, and `G1-G6`). Corrected in [wearer_physics_stereo_diag.py](../../experiments/wearer_physics_stereo_diag.py).
6. **Clean-panel SNR-equalized check:** `wearer-physics-rows.tsv` stores `m2_eq_p` scored by the 710-coda LODO `M2` weights rather than raw degraded features, so the clean-595 `G4` value (`0.8707`) evaluates those stored degraded probabilities on the clean rows.

## How this complements existing tracks

- [T-71](../current/voice-marker.md): S19A table-IPI signatures (inconclusive, 8 far views). No table IPI enters any classifier here.
- [T-202](sensor-shape.md) and [T-215](spectral-change.md): cross-receiver spectral shape and between-click spectral changes for individual naming (failed).
- [T-748](../current/caller-audio.md): peak level, envelope-ACF IPI distance to a 75th-percentile reference, and spectral centroid on `S04` + `S07`. Showed `Focal` labels behave like loudness (`AUC 0.94-0.99`) and audio IPI/centroid add nothing measurable. We exclude raw level, SNR, clipping, reference-IPI distance, and centroid from `M2_phys6`.
- [T-787](focal-band.md): first-click `0.5-2.5 / 3-18 kHz` ratio in `4 ms` (failed). Not used here.
- [T-914](../current/stereo-caller-label.md): stereo TDOA difference between pairs of codas on `sw061b` (two-source separator only). We use single-hydrophone `ch0` for `M2_phys6` and stereo TDOA only as a diagnostic.
- [#1395](https://github.com/DenisSergeevitch/whales2human/pull/1395), [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399), and [#1407](https://github.com/DenisSergeevitch/whales2human/pull/1407): individual `IDN` classification and omitted-caller rejection on `S07` 44.1 kHz boat clips. We do no `IDN` naming; boat clips (`1-362`, 12 dates in 2005) serve solely as a zero-wearer false-alarm test.

## Data and eligibility

All audio files were streamed one at a time outside the checkout, SHA-256 verified (`642` archive entries in [wearer-physics-archives.sha256](../../experiments/wearer-physics-archives.sha256)), and deleted immediately after feature extraction (peak disk `< 25 MB`).

- **Primary tag panel (`710` eligible of `733` binary-labelled rows across `28` recordings; `595` clean across `26` recordings without `sw140b_Coda_27` and `sw143a_Coda_8`):**
  - `2015-03-02` (`sw061b`, `9` recordings, [S07](../../SOURCES.md#s07-wham-clips) stereo 120 kHz `ch0` only, sequence-joined to [S19A](../../SOURCES.md#s19a-retagged-deployment) lines `2-219`, clip `1390` unmatched): `209` eligible (`108` wearer, `203` unclipped, `102` unclipped wearers; `8` `too_few_ipi_clicks`, `1` `too_few_clean_d2m_clicks`). Clips on this date share exact PCM overlaps ([T-83](../../experiments/waveforms-report.md)), so the date is the holdout unit.
  - `2018-05-20` (`sw140a`, `sw140b`, [S04](../../SOURCES.md#s04-may-recordings) mono 60 kHz, launch inventory excluding `b19`, `b21`, `b26` and blank-`Focal` sheets): `330` eligible across `10` recordings (`153` wearer, `244` unclipped, `69` unclipped wearers; `12` `too_few_ipi_clicks`, `1` `too_few_clean_d2m_clicks`). Removing `sw140b_Coda_27` (`83` eligible of `84` rows) leaves **`247` clean codas** across `9` recordings (`127` wearer, `168` unclipped, `50` unclipped wearers).
  - `2018-05-23` (`sw143a`, [S04](../../SOURCES.md#s04-may-recordings) mono 60 kHz): `171` eligible across `9` recordings (`117` wearer, `63` unclipped, `13` unclipped wearers; `1` `too_few_ipi_clicks`). Removing `sw143a_Coda_8` (`32` eligible of `32` rows) leaves **`139` clean codas** across `8` recordings (`97` wearer, `53` unclipped, `13` unclipped wearers).
- **Dual-tag overlap diagnostic:** `S04` `sw140a_15`/`b_19` and `sw140a_16`/`b_21` (`22` matched codas, held out from primary scoring).
- **Zero-wearer boat-hydrophone stress set:** `S07` mono 44.1 kHz clips `1-362` joined to [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` lines `611-972` via [T-1011](../../experiments/s07-join-audit/clip-rows.csv) (`344` eligible across `12` dates in Jan-Mar 2005).

All features use a common `2-20 kHz` 4th-order zero-phase Butterworth bandpass and exact physical millisecond windows. No turn/timing gaps, `ICI`, `TsTo`, coda type, role history, or table IPI enter any model.

## Leave-one-date-out results (both panels)

### Clean 595-coda panel (excluding `sw140b_Coda_27` and `sw143a_Coda_8`)

| Model | Features | Eq-date AUC | Forced BA | Log loss (bits) | Brier | ECE (10-bin) | Abst. BA (`0.2-0.8`) | Abst. rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0_prior` | training prevalence | 0.5000 | 0.5000 | 1.0034 | 0.2511 | 0.1070 | n/a | 1.000 |
| `M1_raw` | `peak_dbfs`, `snr_db` | 0.9648 | 0.8294 | 0.5340 | 0.1136 | 0.1486 | 0.8762 | 0.209 |
| `M1_rel` | `rel_level_db`, `snr_db` | 0.9705 | 0.9197 | 0.3056 | 0.0608 | 0.0722 | 0.9547 | 0.140 |
| `M1_clip` | `rel_level_db`, `snr_db`, `clipped_frac` | 0.9723 | 0.9179 | 0.2948 | 0.0592 | 0.0577 | 0.9578 | 0.156 |
| **`M2_phys6`** | **6 level-invariant physics features only** | **0.8469** | **0.7961** | **0.7402** | **0.1562** | **0.1438** | **0.8392** | **0.390** |
| `M3_rel+phys6` | `M1_rel` + 6 physics features | 0.9740 | 0.9137 | 0.3182 | 0.0652 | 0.0772 | 0.9557 | 0.147 |

Per-date breakdown (clean 595 codas):

| Held-out date (n, wearers, rec) | `M1_rel` AUC / LL / ECE | `M2_phys6` AUC / BA / LL / ECE / abst. | `M3` AUC / LL / ECE |
| --- | --- | --- | --- |
| `2015-03-02` (`209`, `108`, `9`) | `0.977` / `0.278` / `0.050` | `0.844` / `0.847` / `0.635` / `0.111` / `0.28` | `0.984` / `0.241` / `0.033` |
| `2018-05-20` (`247`, `127`, `9`) | `0.975` / `0.375` / `0.069` | `0.839` / `0.737` / `0.866` / `0.149` / `0.25` | `0.958` / `0.460` / `0.097` |
| `2018-05-23` (`139`, `97`, `8`) | `0.960` / `0.264` / `0.098` | `0.857` / `0.805` / `0.720` / `0.171` / `0.64` | `0.980` / `0.254` / `0.101` |

### All 710 codas (frozen primary run)

| Model | Features | Eq-date AUC | Forced BA | Log loss (bits) | Brier | ECE (10-bin) | Abst. BA (`0.2-0.8`) | Abst. rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0_prior` | training prevalence | 0.5000 | 0.5000 | 1.0209 | 0.2572 | 0.1169 | n/a | 1.000 |
| `M1_raw` | `peak_dbfs`, `snr_db` | 0.9601 | 0.8261 | 0.5044 | 0.1107 | 0.1204 | 0.8819 | 0.222 |
| `M1_rel` | `rel_level_db`, `snr_db` | 0.9687 | 0.8971 | 0.3080 | 0.0630 | 0.0443 | 0.9528 | 0.149 |
| `M1_clip` | `rel_level_db`, `snr_db`, `clipped_frac` | 0.9705 | 0.8986 | 0.3029 | 0.0625 | 0.0552 | 0.9533 | 0.183 |
| **`M2_phys6`** | **6 level-invariant physics features only** | **0.8605** | **0.8088** | **0.6994** | **0.1509** | **0.1364** | **0.8683** | **0.423** |
| `M3_rel+phys6` | `M1_rel` + 6 physics features | 0.9732 | 0.9138 | 0.2978 | 0.0620 | 0.0551 | 0.9642 | 0.146 |

Per-date breakdown (all 710 codas):

| Held-out date (n, wearers, rec) | `M1_rel` AUC / LL / ECE | `M2_phys6` AUC / BA / LL / ECE / abst. | `M3` AUC / LL / ECE |
| --- | --- | --- | --- |
| `2015-03-02` (`209`, `108`, `9`) | `0.977` / `0.278` / `0.042` | `0.884` / `0.871` / `0.529` / `0.088` / `0.33` | `0.987` / `0.217` / `0.040` |
| `2018-05-20` (`330`, `153`, `10`) | `0.971` / `0.336` / `0.034` | `0.860` / `0.769` / `0.785` / `0.146` / `0.35` | `0.964` / `0.383` / `0.062` |
| `2018-05-23` (`171`, `117`, `9`) | `0.958` / `0.311` / `0.057` | `0.838` / `0.786` / `0.783` / `0.176` / `0.59` | `0.969` / `0.294` / `0.064` |

### Per-tag results and univariate AUCs

| Tag | Clean 595 (`n`, `w`): `M1` / `M2` / `M3` AUC (`M1` -> `M3` LL) | All 710 (`n`, `w`): `M1` / `M2` / `M3` AUC (`M1` -> `M3` LL) |
| --- | --- | --- |
| `sw061b` | `209`, `108`: `0.977` / `0.844` / `0.984` (`0.278` -> `0.241`) | `209`, `108`: `0.977` / `0.884` / `0.987` (`0.278` -> `0.217`) |
| `sw140a` | `86`, `38`: `0.992` / `0.799` / `0.984` (`0.253` -> `0.351`) | `86`, `38`: `0.991` / `0.802` / `0.988` (`0.241` -> `0.318`) |
| `sw140b` | `161`, `89`: `0.960` / `0.855` / `0.943` (`0.441` -> `0.518`) | `244`, `115`: `0.963` / `0.875` / `0.957` (`0.369` -> `0.405`) |
| `sw143a` | `139`, `97`: `0.960` / `0.857` / `0.980` (`0.264` -> `0.254`) | `171`, `117`: `0.958` / `0.838` / `0.969` (`0.311` -> `0.294`) |

Univariate feature AUCs (equal-date mean, clean 595 / all 710): `rel_level_db` `0.972` / `0.970`; `snr_db` `0.900` / `0.896`; `wav_coh` `0.881` / `0.883`; `env_coh` `0.866` / `0.866`; `acf_peak` `0.728` / `0.712`; `ipi_mad_ms` `0.339` / `0.333` (inverted `0.661` / `0.667`); `d2m_db` `0.531` / `0.510` (null); `p0_share` `0.494` / `0.509` (flips sign across 2015 vs 2018). In a post-hoc exploratory ablation dropping the two null features (`d2m_db`, `p0_share`), `M2_coh4` reached `0.8768` AUC / `0.1572` ECE on clean 595 (`0.8778` / `0.1577` on all 710); this does not alter the frozen verdict.

## Unclipped evaluations, recording-grouped intervals, and permutation nulls

Bootstrap 95% confidence intervals resample recordings (`file_stem` clusters: `9, 9, 8` on clean 595; `9, 10, 9` on all 710) with replacement within each date (`B = 2,000` draws). Every interval for the `M3 - M1_rel` log-loss gain straddles zero broadly:

| Evaluation | Panel (`n`) | `M1_rel` LL / AUC | `M3` LL / AUC | `M3 - M1` `dLL` [rec-grouped 95% CI] | `M2` AUC [rec-grouped 95% CI] |
| --- | --- | ---: | ---: | --- | --- |
| Unclipped LODO refit | Clean 595 (`424`) | `0.3404` / `0.9701` | `0.3812` / `0.9648` | `-0.0408` `[-0.1378, +0.0632]` | `0.8880` `[0.8438, 0.9441]` |
| All-row models on unclipped | Clean 595 (`424`) | `0.3338` / `0.9715` | `0.3466` / `0.9701` | `-0.0127` `[-0.0738, +0.0650]` | `0.8574` `[0.8049, 0.9141]` |
| All-row LODO | Clean 595 (`595`) | `0.3056` / `0.9705` | `0.3182` / `0.9740` | `-0.0127` `[-0.0542, +0.0302]` | `0.8469` `[0.7968, 0.9016]` |
| Unclipped LODO refit | All 710 (`510`) | `0.3615` / `0.9534` | `0.3524` / `0.9583` | `+0.0091` `[-0.0920, +0.0876]` | `0.8921` `[0.8491, 0.9363]` |
| All-row models on unclipped | All 710 (`510`) | `0.3548` / `0.9542` | `0.3337` / `0.9640` | `+0.0212` `[-0.0401, +0.0804]` | `0.8714` `[0.8232, 0.9153]` |
| All-row LODO | All 710 (`710`) | `0.3080` / `0.9687` | `0.2978` / `0.9732` | `+0.0102` `[-0.0312, +0.0525]` | `0.8605` `[0.8210, 0.9020]` |

On the all-710 unclipped refit, the nominal `p = 0.0410` sits beside a recording-grouped 95% CI of **`[-0.0920, +0.0876]` bits** (full-refit cluster bootstrap `[-0.1232, +0.1078]`), showing the `+0.0091`-bit point gain is not separated from zero at the recording level even before removing the two disputed sheets.

Stratified within-`(tag, lvl_q)` permutation tests (`1,000` perms, both feature-shuffle and label-shuffle):

| Panel & subset | `M3 dLL` obs | Feature-shuffle null med (`p`) | Label-shuffle null med (`p`) | `M2` AUC obs | Feature-shuffle `M2` med (`p`) | Label-shuffle `M2` med (`p`) |
| --- | ---: | --- | --- | ---: | --- | --- |
| Clean 595 · unclipped (`424`) | `-0.0408` | `-0.0103` (`p = 0.9710`) | `-0.0158` (`p = 0.9081`) | `0.8880` | `0.7898` (`p = 0.0010`) | `0.7920` (`p = 0.0010`) |
| Clean 595 · all (`595`) | `-0.0127` | `-0.0087` (`p = 0.6364`) | `-0.0133` (`p = 0.4705`) | `0.8469` | `0.7980` (`p = 0.0010`) | `0.7977` (`p = 0.0010`) |
| All 710 · unclipped (`510`) | `+0.0091` | `-0.0103` (`p = 0.0410`) | `-0.0154` (`p = 0.0190`) | `0.8921` | `0.7852` (`p = 0.0010`) | `0.7853` (`p = 0.0010`) |
| All 710 · all (`710`) | `+0.0102` | `-0.0079` (`p = 0.0080`) | `-0.0083` (`p = 0.0140`) | `0.8605` | `0.8060` (`p = 0.0010`) | `0.8070` (`p = 0.0010`) |

Notice why `M2` AUC clears `p = 0.0010` under quartile shuffling even on the clean 595 panel while `M3` loses to `M1_rel`: shuffling inside broad loudness quartiles leaves null `M2` AUC around `0.79-0.81` (from residual within-quartile loudness structure), and while coherence carries genuine extra ranking signal beyond coarse quartiles, adding all six uncalibrated features to continuous `rel_level_db + snr_db` hurts held-out probability calibration on clean sheets.

## Controls, placebos, and stranger rejection

- **Disjoint `+-3.0 dB` peak-level-matched pairs (`G3`, FAIL on both panels):**
  - Clean 595: all `n = 38` (3 dates) `M2_phys6 = 22/38` (`57.9%`, rec-grouped 95% CI `[0.382, 0.778]`) vs `M1_rel = 26/38` (`68.4%`); unclipped `n = 33` `M2 = 22/33` (`66.7%`) vs `M1_rel = 23/33` (`69.7%`).
  - All 710: all `n = 53` (3 dates) `M2_phys6 = 34/53` (`64.2%`, rec-grouped 95% CI `[0.433, 0.816]`) vs `M1_rel = 43/53` (`81.1%`); unclipped `n = 42` `M2 = 31/42` (`73.8%`) vs `M1_rel = 33/42` (`78.6%`). Even inside `+-3.0 dB`, `rel_level_db` alone wins `43/53` (`81.1%`) on all 710 while `snr_db` alone falls to `24/53` (`45.3%`).
- **SNR-equalization control (`G4`, PASS):** Degrading unclipped wearer codas with real quiet ambient noise from the same recording (`0` synthetic fallbacks) down to each tag's median non-wearer SNR left `M2_phys6` at `0.8709` on all 710 (`0.881`, `0.851`, `0.880`) and `0.8707` on clean 595 (`0.881`, `0.831`, `0.900`, evaluated with stored 710-model `m2_eq_p`).
- **Pre-click shift (`-30 ms`) placebo:** `M2_phys6` collapses to chance on all three dates (`0.533`, `0.517`, `0.562` on all 710; `0.533`, `0.512`, `0.562` on clean 595).
- **Time-reversed click control:** Reversing `[-10, +25] ms` flips wearer `d2m_db` from `+22.21` to `-14.66 dB` and `p0_share` from `0.779` to `0.006` (`n = 378`). `M2_phys6` still scores `0.743-0.803` (`0.721-0.803` clean) because cross-click coherence (`wav_coh`, `env_coh`), `acf_peak`, and `ipi_mad_ms` are invariant to reversing every click identically.
- **Same-tag stranger-whale rejection (`G6`, PASS):**
  - Clean 595 far-IPI (`n = 103`): `M2 >= 0.5` `16/103` (`15.5%`), `>= 0.8` `10/103` (`9.7%`, `M1_rel`: `12/103`); high-IPI (`n = 7`): `1/7` at `0.5`, `0/7` at `0.8`.
  - All 710 far-IPI (`n = 137`): `M2 >= 0.5` `24/137` (`17.5%`), `>= 0.8` `8/137` (`5.8%`, `M1_rel`: `15/137`); high-IPI (`n = 19`): `3/19` at `0.5`, `0/19` at `0.8`.
- **12-date `S07` boat-hydrophone stranger test (`n = 344`, zero wearers; full 3-date AND per-fold 2-date LODO models):**
  - Reporting only the 3-date full model (`0/344` at `P >= 0.8` on all 710) understated boat false alarms because the individual two-date LODO folds still trigger at `P >= 0.8`:

| Boat `S07` model (`n = 344`, 12 dates in 2005) | Clean 595: `M2 >= 0.5` / `>= 0.8` (`M1_rel >= 0.5`) | All 710: `M2 >= 0.5` / `>= 0.8` (`M1_rel >= 0.5`) |
| --- | --- | --- |
| Full 3-date model | `47/344` (`13.7%`, eq-date `10.3%`) / `1/344` (`146/344`) | `39/344` (`11.3%`, eq-date `8.7%`) / `0/344` (`147/344`) |
| 2-date fold (excl. `2015-03-02`) | `58/344` (`16.9%`) / `12/344` (`144/344`) | `42/344` (`12.2%`) / `5/344` (`146/344`) |
| 2-date fold (excl. `2018-05-20`) | `65/344` (`18.9%`) / `18/344` (`189/344`) | `64/344` (`18.6%`) / `15/344` (`150/344`) |
| 2-date fold (excl. `2018-05-23`) | `35/344` (`10.2%`) / `0/344` (`98/344`) | `29/344` (`8.4%`) / `0/344` (`131/344`) |

  Boat hardware (44.1 kHz towed hydrophone) differs from DTAG-3, so this OOD check does not substitute for same-tag stranger rejection.

## Multi-receiver diagnostics (descriptive)

- **`S04` dual-tag overlap (`sw140a_15/b_19`, `sw140a_16/b_21`, `22` matched codas):**
  - Single-credit links (`11` codas): `M2_phys6` ranked the credited tag above the other tag in **`11/11`** (`100%`, under both the 710-coda and 595-coda full models), **but the credited tag was also the louder tag in `11/11` pairs** (`peak_dbfs` louder by `+4.26` to `+22.64 dB` in `11/11`, `rel_level_db` higher in `11/11`, and `snr_db` higher in `11/11`). Because loudness and credit completely coincide on all 11 pairs, this diagnostic cannot separate waveform physics from received loudness.
  - Neither-credit links (`2` codas, `4` views): `M2_phys6 >= 0.5` fired on **`4/4`** under both models (`0.812-0.927` on all 710; `env_coh = 0.981-0.996`, `wav_coh = 0.937-0.977`, `ipi_mad = 0.001-0.003 ms`, `snr = 41.2-49.1 dB`). A nearby third whale holding steady aspect produces rigid cross-click coherence on both tags just like a wearer.
  - Double-credit links (`9` codas): `M2_phys6` separated `3` sharply (`0.907 vs 0.139`, `0.004 vs 0.845`, `0.857 vs 0.346`), leaned moderately on `4`, and tied high on `2` (`0.832 vs 0.831`, `0.893 vs 0.851`).
- **`S07` stereo `sw061b` TDOA diagnostic (corrected post-hoc script [wearer_physics_stereo_diag.py](../../experiments/wearer_physics_stereo_diag.py)):**
  - Across `56` overlapping opposite-`Focal` pairs, `50` had `|dTDOA| > 4 us` (two distinct sources, consistent with [T-914](../current/stereo-caller-label.md)). `M2_phys6` (`ch0` mono only) ranked wearer above other in `47/50` (`94.0%`; `M1_rel`: `49/50`), and `5/5` within `6 dB`.
  - For near-IPI non-wearer codas (`|table_ipi - wearer_med| <= 0.10 ms`) vs the local `+-60 s` wearer TDOA median (`<= 3 us`), only `1/6` on-track codas (matching [T-1232](../current/wrong-labels.md)'s `n = 6` count) scored `M2_phys6 >= 0.5` (`med_M2 = 0.253`), vs `9/37` off-track codas (`med_M2 = 0.210`).

## Frozen gates and verdict

| Gate | Requirement | Clean 595 codas (excl. `b27`, `a8`) | All 710 codas (frozen primary) |
| --- | --- | --- | --- |
| `G1` | `M2` eq-date AUC `>= 0.75`, min `>= 0.65`, BA `>= 0.65` | `0.8469`, min `0.8390`, BA `0.7961` (**PASS**) | `0.8605`, min `0.8376`, BA `0.8088` (**PASS**) |
| `G2` | `M3 > M1_rel` (`>= 2/3` dates, all & uncl. improved, perm `p <= 0.05`) | `1/3` dates, all `dLL = -0.0127`, uncl `dLL = -0.0408` (`[-0.138, +0.063]`), `dAUC = -0.0052`, `p = 0.971` (**FAIL**) | `1/3` dates, all `dLL = +0.0102`, uncl `dLL = +0.0091` (`[-0.092, +0.088]`), `dAUC = +0.0049`, `p = 0.041` (**FAIL**) |
| `G3` | `+-3 dB` level-matched `M2 > 60%` and `> M1_rel` (`>= 20` pairs, `>= 2` dates) | `22/38` (`57.9%`) vs `26/38` (`68.4%`), 3 dates (**FAIL**) | `34/53` (`64.2%`) vs `43/53` (`81.1%`), 3 dates (**FAIL**) |
| `G4` | SNR-equalized `M2` eq-date AUC `>= 0.65` | `0.8707` (stored 710-model `m2_eq_p`) (**PASS**) | `0.8709` (`0.881`, `0.851`, `0.880`) (**PASS**) |
| `G5` | `M2` ECE `<= 0.12` OR abstaining BA `>= 0.85` at `<= 0.40` abstention | ECE `0.1438`, BA `0.8392` at `0.390` (**FAIL**) | ECE `0.1364`, BA `0.8683` at `0.423` (**FAIL**) |
| `G6` | Same-tag far-IPI stranger FP `<= 0.25` (`>= 0.5`) & `<= 0.10` (`>= 0.8`) | `16/103` (`15.5%`), `10/103` (`9.7%`) (**PASS**) | `24/137` (`17.5%`), `8/137` (`5.8%`) (**PASS**) |
| **Fail rule (line 89)** | Uncl. `M3` fails to beat `M1_rel` AND `M2` `<= 0.55` or `<= M1_rel` on `+-3 dB` pairs | **TRIGGERED (`0.3812 >= 0.3404` and `22/38 <= 26/38`) -> FAILED** | Not triggered -> **INCONCLUSIVE** |

**Final verdict: `FAILED / RETIRED` on the clean 595-coda panel (all-710 frozen primary: `INCONCLUSIVE`).**

## Independent verification

- [wearer_physics_check.py](../../experiments/wearer_physics_check.py) shares zero code with `wearer_physics.py` or `wearer_physics_replay_table.py`: pure-NumPy Newton-Raphson L2 logistic regression, exact pairwise Mann-Whitney U AUC, independent pairing, per-fold boat scoring, recording-grouped bootstrap, and a 12-clip raw `S07` FFT-bandpass vs Butterworth SOS re-extraction check (median `|d_env_coh| = 0.0003`, `|d_d2m_db| = 0.032 dB`, `|d_p0_share| = 0.0002`, `|d_snr_db| = 0.068 dB`).
- Newton-Raphson matches stored `L-BFGS` OOF probabilities to max `|diff| = 8.45e-05` on all 710 codas and reproduces every clean-595 metric (`M3` vs `M1_rel` unclipped `0.381197` vs `0.340358` bits, AUC `0.964842` vs `0.970079`, `+-3 dB` `22/38` vs `26/38`, `FAILED` rule triggered).
- Maintainer independently rebuilt coherence and SNR features for all 710 scored codas from original audio and confirmed exact reproduction.

## What to preserve and next decisive test

1. **What failed:** The frozen six-feature model (`M2_phys6`) fails to improve on `M1_rel` on clean unclipped codas (`0.3812` vs `0.3404` bits), loses peak-level-matched pairs (`22/38` vs `26/38`), fails calibration (`ECE = 0.1438`), and falsely flags steady-aspect nearby companions (`4/4` on `S04` neither-credit codas; up to `15-18/344` at `P >= 0.8` on 2-date LODO folds of 2005 boat clips). `d2m_db` and `p0_share` carry no consistent cross-date signal (`AUC ~ 0.50`).
2. **What to preserve:** Cross-click coherence (`wav_coh`, `env_coh`) and pulse-train crispness (`acf_peak`, `ipi_mad_ms`) retain `~0.85-0.89` LODO AUC even after real-noise SNR equalization (`0.8707`), so they reflect real waveform steadiness rather than pure SNR — though a steady close companion shares the same coherence.
3. **Next decisive test:** Do not retest against loudness-linked `Focal` labels on these same tags. Settling wearer identity requires **unclipped, synchronized multi-tag or tag+array audio** with `>= 10 m` wearer separation (so arrival order separates wearers independently of loudness; [T-749](../current/two-tag-labels.md)) paired with **high-rate (`>= 200 Hz`) raw DTAG accelerometer streams**, testing a freshly frozen calibrated 4-feature coherence model (`M2_coh4`) without `d2m_db` or `p0_share`.
