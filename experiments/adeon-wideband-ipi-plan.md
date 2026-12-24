# Pre-registered plan: Who hunts together at ADEON? Demography and within-encounter size coherence from the untouched `375–512 kHz` channel (`2017–2020`)

- **Owner:** @rskvazh
- **Date frozen:** 2026-12-23 (before reading any blind-split `375 kHz` or `512 kHz` audio bytes or computing any blind-split `IPI`-vs-behavior score)
- **Track / Stage:** `T-2222` ([#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222)); demographic and acoustic characterization building on [T-1254](../discoveries/shared-course.md), [T-1256](../discoveries/side-by-side.md), [T-1257](../discoveries/shared-depth.md), [T-1522](../discoveries/group-keeps-course.md), and [T-1671](../theories/current/cold-head.md). **Not a listener-response claim**; does not move the translation progress bar.
- **Closest prior studies and exact overlap:** Reuses the published 3D track tables from [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (`experiments/adeon/season-minutes.csv`, `season-recordings.csv`, `first-minutes.csv`, `vertical-minutes.csv`, `heading-days.csv`, `formation-days.csv`, `vertical-recordings.csv`, `neighbours-days.csv`; `2017–2020`), which were derived exclusively from the `8–16 kHz` 4-channel tetrahedral arrays (`Nyquist 4–8 kHz`). Adds a **completely unused sensor stream** from the same archive (`0` prior mentions or PRs in `whales2human`): the single-channel `375 kHz` (`2017–2018`, `*.9`) and `512 kHz` (`2018–2020`, `*.1.512`) AMAR channels bracketing the 4-channel recordings, providing `1.95–2.67 µs` raw resolution (`15.625 µs` at the frozen `64 kHz` analysis rate) for sperm-whale inter-pulse interval (`IPI`, `p0–p1–p2` head-size proxy; Gordon 1991, Growcott et al. 2011). Distinct from `#2164` (Gulf of Mexico `S397G` hand-labelled day-order test) and `#2150`/`#2158` (`8–16 kHz` 3D track distance/direction tests).

---

## 1. Scientific question and competing explanations

Every prior `ADEON` study in `whales2human` tracked clicking sperm whales at `8–16 kHz` as demographically anonymous points, leaving open **who** forms the coordinated hunting ranks (`shared-course`, `side-by-side`, `shared-depth`) at Blake Escarpment (`BLE`) and neighbouring shelf-break sites (`SAV`, `WIL`, `CHB`). Two plausible explanations predict different relationships between body size (`IPI`, where `< 4.0 ms` corresponds to `~8.0–10.6 m` females/immatures and `>= 4.2 ms` to `>= 10.9 m` subadult/adult males via Growcott et al. 2011 / Gordon 1991) and 3D multi-whale behaviour:

1. **Social-unit demography hypothesis:** Multi-whale foraging ranks (`n_whales >= 3`, `shared-course`, `side-by-side`) at `ADEON` are predominantly matrilineal social units of smaller females and immatures (`IPI < 4.0 ms`) that stay tightly size-coherent within an encounter, whereas larger subadult/adult males (`IPI >= 4.2 ms`) forage solitarily or in tiny pairs (`n_whales <= 2`) and rarely join large multi-whale groups.
2. **Size-agnostic prey-patch / habitat aggregation rival:** Multi-whale encounters and `shared-course`/`side-by-side`/`shared-depth` patterns arise when independent whales of any demographic class converge on a shared prey layer, bathymetric contour, or current. Under this rival, large groups (`n_whales >= 3`) draw from the same `IPI` distribution as solitary/pair days (`n_whales <= 2`), large whales (`IPI >= 4.2 ms`) occur in `n_whales >= 3` groups at the same rate as small whales, and within-encounter multi-whale `IPI` is no more coherent across 10 minutes than random cross-day pairings.

---

## 2. Quarantine, split, and prior-inspection log (`whale-data-audit`)

All `249` station-days appearing in the published `ADEON` 3D minutes tables (`season-minutes.csv`, `first-minutes.csv`, `vertical-minutes.csv`) are partitioned before scoring as follows:

- **Quarantined DEV set (`20` station-days, permanently excluded from all blind scores):** `BLE AMAR384` (`2018–2019`), `2018-11-01` through `2019-01-31` (`20` station-days: `ble20181107`..`ble20190130`). Used exclusively to design and calibrate the `64 kHz` cepstral+envelope `IPI` estimator, peak-height threshold `Z_joint_h >= 4.5` against the quiet noise null (`max = 5.33`, `1/23 >= 4.5`, `0/23 >= 5.5`), synthetic 6-whale chorus (`4.516 -> 4.516 ms`, `Z = 14.0`, `0.000 ms` shift) and mixed-size chorus (`4.531 ms` retained at `0.25x` relative weight) negative controls, and the `IPI` size-class boundary (`< 4.0 ms` vs `>= 4.2 ms`).
  - *Observed DEV behaviour (exploratory only):* `6/6` pairs passing `Z_joint_h >= 4.5` on both `before` and `after` matched within `0.22 ms` (`median |ΔIPI| = 0.070 ms`, `Spearman r = +0.943`); `7/7` large groups (`n_whales >= 5`) had `IPI` in `2.62–3.17 ms`, whereas `4/4` whales with `IPI >= 4.2 ms` had `n_whales in {1, 2}` (`3` solitary, `1` pair), while overall `Spearman(IPI, n_whales)` was near zero (`-0.066`) because `n_whales = 1` days include both lone small females and large males.
- **Blind Primary Cohort (`229` station-days across 3 seasons and 4 sites):**
  1. **Season 1 (`2017–2018`, `375 kHz` `*.9`, `62` station-days: `42 BLE`, `20 WIL`):** `100%` byte-untouched (`0` bytes read from any date in `season-minutes.csv` or `season-recordings.csv`). *(Only `AMAR508.9.20180610T160834Z.flac`, an excluded deployment-change date outside `START["ble/adeon_ble_amar508"] = "20180611"`, was decoded to verify `375 kHz -> 64 kHz` format.)*
  2. **Season 2 Blind (`2018–2019`, `512 kHz` `*.1.512`, `86` station-days: `42 BLE` `>= 2019-02-01`, `20 SAV`, `24 WIL`):** `100%` byte-untouched (`0` bytes ever read).
  3. **Season 3 (`2019–2020`, `512 kHz` `*.1.512`, `81` station-days: `44 BLE`, `14 SAV`, `14 WIL`, `9 CHB`):** Joined with `heading-days.csv` (`31` days), `formation-days.csv` (`27` days), `vertical-recordings.csv` (`30` days), and `neighbours-days.csv` (`36` matched days).
     - **Prior-peek disclosure (`PRIOR_PEEK_S3_DAYS`):** During an earlier species-purity check (`AEON WIL` audit), `17` `2019–2020` `512 kHz` files on `18` listed dates (`ble20200113`, `ble20200626`, `ble20200706`, `sav20200402`, `sav20200412`, `sav20200817`, `wil20191026`, `wil20191110`, `wil20191122`, `wil20191125`, `wil20191127`, `wil20191201`, `wil20200511`, `chb20200224`, `chb20200513`, `chb20200531`, `chb20200603`, `chb20200808`; `10` of which appear in `vertical-minutes.csv`) had broadband band-energy ratios checked (`3` of those — `sav20200412`, `wil20200511`, `chb20200513` — had rough interior IPI printed; `0` IPI-vs-behavior outcomes were ever computed). Every Season 3 and pooled test is therefore scored **BOTH** on all `229` blind station-days **AND** on the strictly `100%` byte-untouched `219`-day core (`S1_UNTOUCHED`, dropping all `10` present `PRIOR_PEEK_S3_DAYS`). Metadata-only dry-run confirmed `before=249/249` and `after=249/249` (`498` unique HF FLACs) with `0` blind audio bytes downloaded.

All recorder-overlap periods between deployments are already removed by the published `START`/`LAST` cutoffs in `experiments/adeon/neighbours.py`, which define `season-minutes.csv`, `first-minutes.csv`, and `vertical-minutes.csv`.

---

## 3. Exact deterministic measurement protocol (frozen constants)

### 3.1 Recording and HF file selection (100% blind to HF audio)
For every station-day `d` in `{season-minutes.csv, first-minutes.csv, vertical-minutes.csv}`:
1. Group rows by `recording`. Compute `n_whales` = number of distinct `whale` IDs in that recording; `n_whale_minutes` = number of rows in that recording; `med_depth` = median `depth` (m); `med_range` = median `range` (m); `D_rec = 60 * int(minutes)` (s). Also record `day_max_whales` = maximum `n_whales` across all recordings of station-day `d`.
2. Select the single primary 4-ch recording `rec_primary(d)` minimizing `(-n_whales, -n_whale_minutes, recording)` (deterministic: highest simultaneous whale count, breaking ties by most tracked whale-minutes, then earliest lexicographical filename).
3. For single-whale recordings (`n_whales == 1`), compute `single_dz = depth_last_min - depth_first_min` when at least `3` tracked minutes exist (`depth` sorted by `minute`).
4. Map `(site, AMAR)` to its exact GCS HF audio directory:
   - `2017–2018` (`375 kHz`): `adeon/audio/{site}/adeon_{site}_{amar_lower}.9/audio/` (`BLE AMAR501`, `BLE AMAR508`, `WIL AMAR511`, `WIL AMAR379`).
   - `2018–2020` (`512 kHz`): `adeon/audio/{site}/adeon_{site}_{amar_lower}.1.512/audio/` (`BLE AMAR384/705`, `SAV AMAR509/679`, `WIL AMAR504/532`, `CHB AMAR706`).
5. List HF FLACs for `rec_primary`'s UTC date (and adjacent UTC date when `t_rec` is within `1800 s` of midnight). Select:
   - **`before` HF file:** latest HF file with `-600 s <= (t_hf - t_rec) <= -10 s`.
   - **`after` HF file:** earliest HF file with `(D_rec - 30 s) <= (t_hf - t_rec) <= (D_rec + 900 s)`.

### 3.2 Frozen `64 kHz` signal processing and `IPI` extraction
For each selected HF FLAC (`before` and `after`):
1. Stream exact byte range `0..20,971,519` (`20 MiB` prefix, or full file if smaller) from `https://storage.googleapis.com/noaa-passive-bioacoustic/`. Record `bytes_read`, `full_size`, and `sha256_prefix` in `experiments/adeon-wideband-ipi.sha256`.
2. Decode and anti-alias resample via `ffmpeg -v error -f flac -i pipe:0 -t 50 -ar 64000 -f f32le -acodec pcm_f32le pipe:1` (`sr = 64,000 Hz`, up to `50.0 s`, requiring `>= 5.0 s`).
3. Apply 4th-order zero-phase Butterworth filters (`scipy.signal.butter` + `sosfiltfilt`):
   - `ylo`: bandpass `[2000, 15000] Hz` (sperm-whale detection band);
   - `yhi`: bandpass `[20000, 30000] Hz` (delphinid/beaked-whale rejection band);
   - `yhp`: high-pass `1800 Hz` (full alive `1.8–32 kHz` cepstral band);
   - `ywb`: bandpass `[2000, 26000] Hz` (Hilbert envelope band).
4. Compute `0.25 ms` (`ds = 16` samples) mean-square energies `elo`, `ehi`. Detect local maxima (`elo[i] >= elo[i-1]` and `elo[i] > elo[i+1]`) with `elo[i] > 40.0 * median(elo)`, refractory separation `> 80 ms` (`320` bins), and sperm-whale spectral dominance `elo[i] > 3.0 * ehi[i]`. Record `snr_db = 10 * log10(elo[i] / (median(elo) + 1e-30))`.
5. Click selection: require `n_det >= 8`. Rank detected clicks by `snr_db` descending; select up to `150` clicks with `snr_db >= 18.0 dB` (if fewer than `8` reach `18.0 dB`, take the top `min(n_det, 40)` clicks).
6. Per selected click (`[-2.0 ms, +18.0 ms]` = `1,280` samples at `64 kHz`, `nfft = 2048`, lag grid `[2.0, 8.5] ms` = indices `128..543`, `15.625 µs` step):
   - **Real power cepstrum:** `cep = irfft(log(|rfft(seg_hp * hanning(1280), 2048)|^2 + 1e-12))[128:544]`.
   - **Hilbert envelope autocorrelation:** `env = |hilbert(seg_wb)| - mean`, `ac = irfft(|rfft(env, 2048)|^2)`, normalized by `ac[0] + 1e-30`, sliced `[128:544]`.
7. Ensemble-average `cep` and `ac` across selected clicks. Fit and subtract a degree-2 polynomial in `t_ms` across `[2.0, 8.5] ms` (`md = m - poly2(t_ms)`). Standardize by `1.4826 * median(|md - median(md)|) + 1e-12` to obtain `z_cep(t)` and `z_eac(t)`, and combine:
   $$z_{\text{joint}}(t) = \frac{z_{\text{cep}}(t) + 0.5\, z_{\text{eac}}(t)}{\sqrt{1.25}}.$$
8. Find strictly interior local maxima (`scipy.signal.find_peaks(z_joint, distance=25)` where `25` samples = `0.39 ms`, automatically excluding boundary points `2.000 ms` and `8.484 ms`). Primary file estimate: `(ipi_ms, z_joint_h)` = lag and height of the highest interior local maximum in `z_joint` (also recording `cep_ipi_ms, z_cep_h` from `z_cep` alone).
9. **File quality gate:** A file qualifies iff `n_sel >= 8` and **`z_joint_h >= 4.5`** (strict sensitivity `S3`: `z_joint_h >= 5.5`).
10. **Built-in file-level controls:**
    - **Quiet noise-floor null (`quiet_z_joint_h`):** Take `50` evenly spaced windows from the lowest-energy bins (`argsort(elo)[::max(1, len(elo)//200)][:50]`) and run steps 6–8 identically.
    - **Secondary non-harmonic large-whale peak (`lg_nonharm_ms`, `lg_nonharm_z`):** Highest interior local peak of `z_joint` in `[4.2, 8.2] ms` excluding `2 * ipi_ms ± 0.30 ms` (checking whether large whales hide inside small-whale choruses).
11. **Station-day aggregation:**
    - If both `before` and `after` qualify (`z_joint_h >= 4.5`) and `|ipi_aft - ipi_bef| <= 0.50 ms`, set `day_ipi = 0.5 * (ipi_bef + ipi_aft)` and `day_z = max(z_bef, z_aft)`.
    - Otherwise, if at least one qualifies, set `day_ipi` and `day_z` from the higher-`z_joint_h` qualifying file.
    - If neither qualifies, the station-day abstains (`day_ipi = NaN`, counted and reported).
    - Size-class labels (frozen from DEV / literature): **`SMALL` = `day_ipi < 4.0 ms`** (`L < 10.6 m`, females/immatures), **`MID` = `4.0 <= day_ipi < 4.2 ms`** (boundary buffer), **`LARGE` = `day_ipi >= 4.2 ms`** (`L >= 10.9 m`, subadult/adult males), with sensitivity cutoffs at `4.0`, `4.5`, and `5.0 ms` (`S5`).

---

## 4. Pre-registered hypotheses, primary tests, and decision rules

All statistical inference is computed strictly offline in pure Python 3.12 stdlib (`experiments/adeon_wideband_ipi_score.py`, independently verified by `experiments/adeon_wideband_ipi_check.py`) on the **Blind Primary Cohort** (`229` station-days, excluding all `20` DEV days), with `10,000` deterministic permutations (`seed = 20261223`) and `2,000` station-day bootstrap resamples (`alpha = 0.05`, two-sided unless explicitly stated).

| Hypothesis | Exact prediction & primary statistic | Pass rule | Fail rule | Underpowered / Abstain |
| --- | --- | --- | --- | --- |
| **`H1` (Primary): Body size (`IPI`) vs group size (`n_whales`)** | **`H1a`:** `LARGE` days (`IPI >= 4.2 ms`) form `n_whales >= 3` groups less often (two-sided Fisher exact `p`) and have lower `n_whales` (Mann-Whitney `U`, permutation `p`) than `SMALL` days (`IPI < 4.0 ms`). **`H1b`:** Large-group days (`n_whales >= 3`) have lower `IPI` than solitary/pair days (`n_whales <= 2`, Mann-Whitney permutation `p`) and negative partial Spearman `r(IPI, n_whales \| site, season, log_range, depth, snr)`. | `H1a` (`p < 0.05` on `P(nw>=3)` or `n_whales`, `LARGE < SMALL`) OR `H1b` (`IPI(nw>=3) < IPI(nw<=2)`, `p < 0.05` and partial `r < 0`), AND sign holds on both `S1_UNTOUCHED` and `S2_ENCOUNTER` (`>= 3`-day merged encounters) and within `BLE` alone. | Effect is `0` or reversed (`LARGE >= SMALL` or `IPI(nw>=3) >= IPI(nw<=2)`), or `p >= 0.05` with `n_large >= 15` and 95% CI excluding `>= 0.25` group-rate drop. | `< 15` qualifying `LARGE` days or `< 40` qualifying `SMALL` days (`UNDERPOWERED`). |
| **`H2a` (Primary): Demographic identity & coordination (`shared-course`, `side-by-side`, `shared-depth`)** | Across blind multi-whale coordination days (`Season 1` `season-recordings.csv` + `Season 3` `heading-days` / `formation-days` / `vertical-recordings` / `neighbours-days`): quantify the exact `SMALL (< 4.0 ms)` vs `LARGE (>= 4.2 ms)` share of station-days and weight, and test Spearman `r` between `day_ipi` and `common_velocity`, `formation_score`, `shared_depth_corr`, and `pace_ab`. | **Demographic dominance** if `>= 75%` of qualifying `shared-course` / `side-by-side` weight comes from `SMALL (< 4.0 ms)` days (binomial exact `p < 0.01` vs 50%); **coordination gradient** if Spearman `r(day_ipi, coord)` has `p < 0.05` in predicted direction (smaller `IPI` -> stronger coordination). Reported separately; no post-hoc combination. | Neither demographic dominance nor coordination gradient meets its threshold (`p >= 0.05`). | `< 15` qualifying coordination station-days. |
| **`H2b` (Primary): Within-encounter 10-min size coherence (`n_whales >= 2` and `n_whales == 1`)** | On blind station-days where both `before` and `after` pass `Z_joint_h >= 4.5`: compare observed median `\|IPI_aft - IPI_bef\|` against `10,000` random cross-day pairings drawn strictly within the same `(site, season)` stratum, separately for `n_whales == 1` (repeatability) and `n_whales >= 2` (multi-whale size coherence), plus `Spearman(IPI_bef, IPI_aft)`. | For `n_whales >= 2`: observed median `\|ΔIPI\| <` within-stratum stranger null (`p < 0.01`) AND `Spearman(IPI_bef, IPI_aft) > 0.50` (`p < 0.01`), holding on `S1_UNTOUCHED` and `S3` (`Z >= 5.5`). | Observed median `\|ΔIPI\|` is not smaller than stranger null (`p >= 0.05`) or `Spearman <= 0.25`. | `< 15` qualifying multi-whale before-after pairs. |
| **`H3` (Secondary): Site & foraging-depth demography** | **`H3a`:** Kruskal-Wallis across `BLE`, `SAV`, `WIL`, `CHB` + pairwise Mann-Whitney (`BLE` vs `SAV`, `BLE` vs `WIL`). **`H3b`:** Within-site pooled Spearman `r(day_ipi, med_depth)` and partial `r(day_ipi, med_depth \| site, season, log_range)`. | `p < 0.05` and consistent sign on `S1_UNTOUCHED` and `S2_ENCOUNTER`. | `p >= 0.05`. | `< 10` qualifying days in compared sites. |
| **`H4` (Secondary): Single-whale `T-1671` depth-cooling control** | On blind `n_whales == 1` days with both `before` & `after` `Z_joint_h >= 4.5`, `\|IPI_aft - IPI_bef\| <= 0.50 ms`, and `\|single_dz\| >= 50 m` (sensitivity `>= 100 m`): Spearman `r(dIPI_pct, single_dz)` and linear slope (`% per 100 m`, 95% bootstrap CI). | Reports effect size & 95% CI directly against `T-1671`'s `±0.5%` cold-head bound (`p < 0.05` for depth shift; CI inside `±0.5% / 100 m` for null exclusion). | Null or undecided if CI spans `±0.5% / 100 m`. | `< 15` qualifying single-whale dives (`UNDERPOWERED`). |

---

## 5. Mandatory sensitivity checks (`S1–S7`)

Every blind run automatically computes and reports:
- **`S1_UNTOUCHED`:** Strict `100%` byte-untouched blind cohort (dropping all `18` `PRIOR_PEEK_S3_DAYS` from Season 3).
- **`S2_ENCOUNTER`:** Encounter-clustered independence (`>= 3` calendar days gap at the same site defines a separate encounter; consecutive station-days separated by `<= 2` days at the same site are merged into one unit using median `IPI`, max `n_whales`, and weighted mean coordination).
- **`S3_STRICT_Z_AND_CEP`:** Strict threshold `Z_joint_h >= 5.5` (0/23 DEV quiet false positives) AND pure `CEP`-only estimator (`Z_cep_h >= 4.5`, removing Hilbert envelope).
- **`S4_SITE_AND_SEASON`:** Separate breakdowns for `BLE`-only, `SAV`-only, `WIL`-only, and each season (`2017–2018` `375 kHz`, `2018–2019` `512 kHz`, `2019–2020` `512 kHz`).
- **`S5_THRESHOLDS`:** Sensitivity across `LARGE` cutoffs (`4.0`, `4.2`, `4.5`, `5.0 ms`) and group-size cutoffs (`n_whales >= 2, 3, 4, 5`).
- **`S6_CONFOUNDERS`:** Partial Spearman correlations controlling for `site`, `season`, `log(med_range)`, `med_depth`, `med_snr`, and `n_sel` clicks.
- **`S7_NULL_AND_HIDDEN_LARGE`:** Empirical blind quiet noise-floor false-positive rate (`quiet_z_joint_h >= 4.5` and `>= 5.5`) across all downloaded files, plus rate of non-harmonic secondary large-whale peaks (`lg_nonharm_z >= 4.5` in `[4.2, 8.2] ms`) inside `SMALL` multi-whale choruses.

---

## 6. Limits known in advance

- `375–512 kHz` recordings are 1-channel and alternate with the `4-ch 8–16 kHz` tracks (`dt ≈ -60 s` and `+301/+541/+1140 s`), so an encounter's `IPI` describes the dominant whale(s) heard at the brackets rather than per-track `IPI` of every simultaneous whale.
- `IPI` measures spermaceti-organ length (body length proxy), not genetic sex directly; subadult males and large adult females overlap around `3.8–4.3 ms`, which is why the primary contrast buffers `[4.0, 4.2)` ms and tests sensitivity up to `>= 5.0 ms` (unambiguous adult males).
- Results describe Western North Atlantic shelf-break sites (chiefly `BLE`, `SAV`, `WIL`) and do not establish acoustic listening between whales.

---

## 7. Dated engineering and review-audit notes after plan freeze (`2026-12-23`)

1. **Pre-score empty-string guard (`formation-days.csv`):** On first offline invocation of `adeon_wideband_ipi_score.py` after blind extraction completed, `float(r["score"])` raised `ValueError` on the two rows in `experiments/adeon/formation-days.csv` with empty `score` (`weight == 0`, no usable course; both dates abstained on HF `IPI`). Both `adeon_wideband_ipi_score.py` and `adeon_wideband_ipi_check.py` were updated with `if r["score"] == "": continue` before any blind score was produced.
2. **Companion verifier hardening and `2017–2018` CI zero-crossing:** On the first full parity check between `adeon_wideband_ipi_score.py` (`seed = 20261223`) and `adeon_wideband_ipi_check.py` (`seed = 987654321`), all `456/456` deterministic floats matched with `max_diff = 0.0` and all `241/241` exact fields matched identically, while the two bootstrap CI endpoints of `H1_S4_by_season.2017-2018.H1a_n_whales_large_vs_small.diff_mean_ci95` (`n = 15, 16`, heavy-tailed integer `n_whales` up to `19`, CI width `~5.4`) differed by `0.317` and `0.133` across seeds (`[-5.5502, -0.1082]` vs `[-5.2334, +0.0250]` — note that the upper endpoint crosses zero between seeds, so that subgroup CI is borderline). After review, `adeon_wideband_ipi_check.py` was hardened to: (a) reconstruct per-day summary columns (`day_ipi_ms`, `day_z_joint_h`, `day_med_snr_db`, `day_n_sel`, `pair_both_qual`, `pair_dipi_ms`, `day_cep_ipi_ms`) from per-file columns and fail closed if `adeon-wideband-ipi.sha256` is missing or disagrees on any of the `498` object paths, 64-hex formats, or byte sizes, (b) enforce strict `int` vs `float` type checks and `[0, 1]` bounds on `p`-values, (c) scale MC `p`-value tolerance by binomial SE `max(0.004, 5 * sqrt(p*(1-p)/10000))` and MC CI tolerance by `max(0.12, 0.10 * width)`, and (d) test `14/14` negative mutations plus exact MGS-QR / Fisher / binomial identities.
3. **Plan-text vs frozen-code discrepancies audited after scoring (reproducible in `experiments/adeon_wideband_ipi_posthoc.py`; frozen primary output in `adeon_wideband_ipi_score.py` kept unchanged):**
   - **Pilot vs final `DEV` numbers (`§2`):** The exploratory `DEV` figures written in `§2` came from an earlier 12-day prototype probe prior to freezing `adeon_wideband_ipi_extract.py`; running the frozen extractor on all `20` quarantined `DEV` days yields `16/20` (`80.0%`) qualifying, `4` abstained, `11` both-qual (`10/11` within `0.22 ms`), `5/40` quiet-null `>= 4.5` (`0/40 >= 5.5`), and `4/7` `nw >= 5` days strictly inside `[2.62, 3.17] ms` (`5/7` after rounding `2.6172 -> 2.62`; `7/7 < 4.0 ms`).
   - **Prior-peek IPI count (`§2`):** Of the `3` dates whose rough interior IPI was printed during the earlier `AEON` purity check (`sav20200412`, `wil20200511`, `chb20200513`), only **`2`** (`sav20200412`, `wil20200511`) appear in `vertical-minutes.csv` (`10` total `BLIND_PEEKED` days). Also, `S1_UNTOUCHED` excluded the `10` `BLIND_PEEKED` days individually rather than whole `<= 2`-day encounters (`4` remaining `S1` days share an encounter with a peeked day; encounter-clean `S1` has `126` days).
   - **Track count definition (`§3.1`):** `n_whales` counts unique track IDs across the entire `4–18 min` primary recording, not simultaneously clicking whales in one minute (`84/138` qualifying days differ from `max_sim_1min`). Both are reported.
   - **Covariate sets (`§4` vs `§5` `S6`):** Frozen `build_confounder_matrix()` included `log(n_sel)` in `H1` and both `snr` and `log(n_sel)` in `H3b`, rather than reserving `n_sel` strictly for `S6`. Both frozen and exact plan-text covariate specifications are reported.
   - **Encounter clustering (`S2`):** Frozen `merge_encounters()` clustered after dropping abstentions (`103` encounters), splitting `3` encounters bridged by an abstaining day (`100` pre-abstention encounters), and did not run `H2a`/`H2b` on merged encounters. Both `103` and `100` encounter counts are reported.
   - **Strict `S3` aggregation:** Frozen `S3_strict_Z5p5` filtered on `day_z_joint_h >= 5.5` without per-file re-aggregation (`11` days retained a `< 5.5` partner file, changing `day_ipi_ms` on `9` of them while `ble20181004` and `ble20200626` had `ΔIPI = 0`), and `S3_cep_only` retained joint-detector `snr`/`n_sel` covariates (`8` zero-covariate rows). Clean per-file re-aggregated `S3` is reported alongside the frozen output.
   - **Site breakdowns (`S4`), `click-pace` (`H2a`), `H2b` permutation, and `S7`:** Frozen `adeon_wideband_ipi_score.py` omitted separate `SAV`/`WIL` `H1` blocks, used raw unnormalized `pace_ab` (with `10/30` zero-denominator days) rather than `pace_ab / sqrt(pace_aa * pace_bb)`, allowed same-day self-matches inside `H2b`'s within-stratum shuffle, and restricted `S7`'s hidden-large check to `n_whales >= 3` (`0/47`) rather than `>= 2` (`2/64`). All of these are computed cleanly in `experiments/adeon_wideband_ipi_posthoc.py` and reported transparently in `theories/current/adeon-wideband-ipi.md`.
   - **Overlapping open PR:** Open [PR #1857](https://github.com/DenisSergeevitch/whales2human/pull/1857) (`@yesetsissenov`, not merged on `main`) independently derives `4-ch 16 kHz` click-train tables and pulse spacing overlapping `21` of our `249` primary recordings (`18` with spacing); our `375–512 kHz` stream was not used there and provides an independent wideband cross-check.
   - **CSV newline cleanup:** `adeon-wideband-ipi-days.csv` line endings were normalized from CRLF to LF (zero data changes) and `lineterminator="\n"` was added to `adeon_wideband_ipi_extract.py`.
