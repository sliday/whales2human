# Plan: Third-Collection Replication of Two-Voice Onset Joining on Within-Group Hawaii Towed-Array Codas

**Owner:** `@svetamorag` (autonomous research run, Option C) · **Branch:** `research/third-collection-onset-joining` · **PR:** TBD · **Parent tracks:** [T-493](../theories/current/may-join.md), [T-548](../theories/current/join-cycle.md), [T-737](../theories/current/wearer-join.md), [T-865](../theories/current/lead-placebo.md), [T-902](../theories/failed/arrival-order.md), [T-1068](../theories/current/remote-join.md), [T-1090](../theories/failed/distant-groups.md) · **Stage:** Stage 4 · Listener · **Status:** Frozen BEFORE extracting leg 2–5c IPIs or computing any within-group pair-lag or lead-placebo outcome.

---

## 1. Scientific Question & Competing Explanations

On Dominica DTAG recordings (`S01`/`S19A` 2014–2016 and `S04` May 2018), sperm whales appear to start codas within `0.05–1.0 s` of another voice's coda onset roughly 1.4–2.5× as often as expected from their own calling cycle (`#493`, `#548`, `#737`, `#865`, `#902`, `#1090`). However:

1. **May 2018 (`S04`) was mixed/inconclusive** (`#493`: 1.40× pooled, 23 May 0.76×; `#865`: lead-placebo ratio 1.76, CI 0.82–3.69; audio IPI cue screen in `#1068`: HR 1.08, CI 0.46–2.17).
2. **CETI 2022–2023 remote Dominica codas (`S62R`) showed no detectable joining** (`#1068`: HR 1.11, CI 0.69–1.76, inconclusive).
3. **Tag loudness / wearer-credit asymmetry is disputed** (`#748`, `#902` found no before-over-after asymmetry on `S19A`: +60 before vs +102 after; `#865` found an unheard future onset still carried HR 1.91 on `S19A`).
4. **Distant Hawaii groups (7+ km apart, `≥15°` bearing separation) showed zero joining** (`#1090`: `J = 1.01`, CI `0.80–1.28`, vs `1.42`, CI `1.24–1.64` on Dominica tags), and `#1090` explicitly named the decisive next test: **"Whales inside group A, one by one. Its callers are a few degrees and perhaps a kilometre apart, and their pulse intervals differ. Where direction and pulse interval together name the caller, joining can be tested against distance without any tag."**

We test **two competing explanations** on an independent Pacific population (`S08`, NOAA/PIFSC HICEAS 2017 Hawaiian towed array):

- **H1 (Causal within-group onset joining / reaction to a heard onset):** Individual sperm whales calling within the same social group (0–5 km lateral separation, inside the ~4 km coda active space of Jacobs et al. 2024) start codas within `0.05–1.0 s` (and `0.15–1.0 s`) of another distinct whale's coda onset significantly more often than expected from the `3–10 s` local baseline and within-leg cyclic shifts, exceeding the `≥15°` distant-group control, AND (under a directional reply) showing a pre-onset (`lag`) advantage over post-onset (`lead`) placebo on a focal whale's own calling cycle.
- **H0 (No cross-population tag-sized joining, or shared-state / symmetric co-activity / tag-artefact):** When individual whales within a Hawaiian social group are separated physically by array bearing and cross-hydrophone acoustic inter-pulse interval (IPI) — completely independently of onset synchrony and with continuous unexcerpted array coverage — either (a) no tag-sized joining excess (`J ≥ 1.42`) appears at all, or (b) any excess is symmetric across pre-onset and post-onset windows (consistent with shared vocal activity or bidirectional rhythm, not a directional listener reaction).

---

## 2. Third-Collection Data Audit (`whale-data-audit`)

Before selecting the test dataset, we audited **17 public collections** outside Dominica `S01`/`S19A`/`S04` for (i) continuous multi-whale coda annotations or multi-channel coda audio, (ii) source separation independent of onset timing, and (iii) zero date/encounter overlap with Dominica `S01`/`S19A`/`S04`:

| Source ID | Collection / Region | Verified Format & SHA-256 (where fetched) | Continuous Coda Onsets? | Independent Two-Voice Separation? | Overlap with Dominica `S01/S19A/S04`? | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| **S08** | NOAA PIFSC HICEAS 2017 Hawaii towed array (`1706`, 18–19 Jul 2017) | 6-ch 500 kHz FLACs (`hawaii-within-group-join.sha256`, 64 leg files) + `far-groups-codas.csv` (`826b24fd…`) + `far-groups-ship.csv` (`627dfbb7…`) + `DCLDE2020_DetectionData.xlsx` (`ab8d868a…`) | **Yes** (399 continuous min, 895 kept codas; 507 in Groups A/C/D across 7 legs) | **Yes** (6-channel array bearing + fresh cross-hydrophone per-coda acoustic IPI) | **None** (Pacific Ocean, Hawaii) | **SELECTED** (primary test) |
| **S62R** | Project CETI 2022–2023 remote Dominica codas | 33 WAVs + Haifa XLS | Yes | IPI only (`T-1056`) | Same population (Dominica); **already scored** for onset joining in `#1068` (HR 1.11, 0.69–1.76) | Excluded (already scored) |
| **S02** | Pacific codas (Hersh et al. 2022) | `pacific_coda_data.csv` (`96bbf264…`, 24,237 rows) | **No** (no `TsTo` / onset timestamp column) | **No** (no caller ID) | None | Excluded (no timestamps) |
| **S03** | Galapagos codas (Beguš 2026) | `codasp.galapagos.20260423.csv` (`7836c5e6…`, 687 rows) | **No** (no onset timestamp column) | **No** (no caller ID) | None | Excluded (no timestamps) |
| **S28M / S782M** | Mediterranean dialects (Hersh et al. 2026) | `data_MedSpermWhales_RawCodas.csv` (`67148f6e…`, 5,291 rows) | **No** (no onset timestamp column) | **No** (no caller ID) | None | Excluded (no timestamps) |
| **S28V** | Caribbean repertoires 1981–2020 (Vachon et al. 2022) | `rsos211737_si_002.xlsx` (`0fbb7f49…`, 18,063 rows) | **No** (no onset timestamp column) | **No** (no caller ID) | 2005–2018 overlaps `S01/S04` | Excluded (no timestamps) |
| **S05** | Dominica birth encounter (8 Jul 2023, Aluma et al. 2026) | PMC workbook (`b186685b…`, 5,731 rows, 17 segments) | Excerpts (1 encounter) | **No** (`SegmentWhale` does not track callers across non-overlaps; `#88` withdrew it) | Same population (Dominica) | Excluded |
| **S249M** | Mauritius juvenile intervals (Ferrari et al. 2024) | PDF Table S1 / Fig. 3 (click URL 404) | **No** | No raw coda timestamps | None | Excluded |
| **S506M** | Mauritius transcripts (Coch et al. 2024) | Conference PDF only; mono audio | **No** (transcripts not public) | **No** (mono prevents caller assignment) | None | Excluded |
| **S1133G / S-MAU-APP** | Mauritius slides / report (Giraudet & Besnehard 2025; Viethen 2024) | PDF figures only (25 codas / 15–18 codas on 1 day each) | **No** (no continuous table) | Visual figure only | None | Excluded |
| **S424M** | Martinique (Laurent et al. 2025, PeerJ supp-11) | XLSX click times (`c9c05d45…`) | **No** (foraging click trains, ICI 350–1,300 ms, `#424`) | Retrospective ICI/IPI | None | Excluded (not codas) |
| **S382B** | Bleik Canyon stereo (Norway, 23 Jul 2011) | Stereo WAV (`f05fe09a…`) | **No** (male slow clicks / clangs during orca harassment, `#382`) | Stereo | None | Excluded (not codas) |
| **S468T** | Taiwan ASACTER (114 WAVs, Figshare) | WAV clips (`taiwan.sha256`) | **No** (mostly foraging clicks) | **No** (identical L/R channels, `S363A`) | None | Excluded |
| **S63W** | Watkins Marine Mammal Sound Database (1972–1995) | Short historic FLAC/WAV clips | Short clips; multi-ch FLACs are foraging trains (`#456`/`#459`) | Multi-ch on subset only | Possible Caribbean overlap with `S28V` | Excluded |
| **SADEON / SAON** | ADEON 4-ch bottom landers (2018–2020, US Atlantic) | 4-ch 16 kHz FLACs | **No** (offshore foraging clicks, `#1152`) | 3D bearing | None | Excluded (not codas) |
| **S185B** | Bahamas AUTEC demo (2002) | Single-ch demo MP4/WAV | **No** (deep-diving foraging clicks) | **No** | None | Excluded |
| **S09** | WhaleSonic Norway (2023–2024) | Multi-buoy HDF5/FLAC | **No** (high-latitude male foraging clicks) | Multi-buoy | None | Excluded (not codas) |
| **S06 vertical array** | Dominica 5-ch vertical array (13 Apr 2018) | 30 5-ch 288 kHz WAVs (`vertical.sha256`) | Mostly foraging clicks (3/4 of gaps 0.4–0.8 s, `#1218`) | 3-ch delay vector (`#750`/`#1218`) | Same population (Dominica); 18-min single encounter | Excluded |
| **Beguš et al. 2026** | Figshare `10.6084/m9.figshare.c.8383586` | `sp1.zip` (3,948 Dominica DSWP codas) | Same `S01` Dominica dialogues | Same `S01` labels | **100% overlap with `S01`** | Excluded |

### Disclosure of Prior Work & Known Quantities on `S08` (18–19 July 2017)

- **Already published by `#1090` (`theories/failed/distant-groups.md`):**
  - Inter-group (`≥15°`, 7–40 km) joining ratio `J = 1.012 (0.800–1.282)` (61 near `0.15–1.0 s`, 529 local `3–10 s`) vs Dominica tags `1.425 (1.236–1.642)`.
  - Undirected pooled straight-leg side rows (reported, never scored as a test, no within-group restriction, no IPI, no lead-placebo, no cyclic shift): `1.5–4°` (`J = 0.79`, recount `0.74`, 10/111 pairs), `4–8°` (`J = 1.11`, recount `1.04`, 13/103 pairs), `8–15°` (`J = 1.51`, recount `1.41`, 12/70 pairs).
  - Group-leg median IPIs pooled across all clicks per leg (Group A ~3.9–4.1 ms, Group C ~3.9–5.1 ms, Group D ~3.5–3.9 ms).
- **Inspected during our pre-freeze audit (strictly zero cross-coda pair lags computed):**
  - Single-coda counts, bearing spans, and level distributions in `far-groups-codas.csv` (507 kept codas across Groups A [350], C [84], D [73] over 7 straight legs).
  - One single pilot minute (`1706_20170719_003746_862.flac`, Leg 1) downloaded to verify pure-stdlib `ctypes` + `libsndfile.so.1` FLAC decoding and single-coda cross-hydrophone IPI consistency (`ch3` vs `ch4` vs `ch2`; 4/6 agreed within 0.15 ms when both `z ≥ 3.0`, showing distinct individual IPIs from `3.10` to `4.42 ms`).
- **Strictly UNSEEN before this plan freeze:**
  1. Per-coda IPIs across the other 63 leg FLAC files (Legs 1–5c, all 507 Group A/C/D codas).
  2. Every within-group distinct-whale onset-joining count, including ALL `< 1.5°` IPI-separated close-neighbour pairs and ALL IPI-confirmed within-group pairs.
  3. Every pre-onset vs post-onset directional lead-placebo test (`HR_lag / HR_lead`, IPI-ordered asymmetry, loudness-ordered asymmetry).
  4. Every within-leg cyclic shift p-value, `0.05–1.0 s` joining ratio, echo/shared-click screen, and leave-one-leg-out / leave-one-group-out sensitivity.
- **Independence caveat:** `18–19 July 2017` is a single encounter/date in Hawaii containing three spatially distinct social groups (A, C, D) observed across seven ship legs (64 minutes of continuous 6-channel audio). Bearing-only `1.5–15°` pairs partially overlap `#1090`'s published side rows and are therefore treated as secondary/exploratory alongside our **strictly unseen IPI-separated and directional lead-placebo primary tests**.

---

## 3. Acoustic Validation, Clocks & Source-Separation Rules (`whale-acoustic-validation`)

1. **Input integrity:** Verify SHA-256 of `experiments/far-groups-codas.csv`, `experiments/far-groups-ship.csv`, and all 64 NOAA `1706_FLAC/*.flac` files against `experiments/hawaii-within-group-join.sha256` before reading any row or audio frame.
2. **Array clock & geometry (from `DCLDE2020_DetectionData.xlsx`, sheet `1706_Array`, row covering 19 Jul 2017):**
   - Array 1 (`Kolea`, hydrophones 1–3, 0-indexed `ch0–ch2`): `-348.33, -349.31, -350.31 m` behind GPS (`AD = 0`).
   - Array 2 (`Pueo`, hydrophones 4–6, 0-indexed `ch3–ch5`): `-386.87, -387.83, -388.83 m` behind GPS (`AD = 12`).
   - Aperture between `ch2` (hp3) and `ch3` (hp4): `36.56 m`; nominal sound speed `c = 1.538 m/ms`; sample rate `500,000 Hz` (all 6 channels synchronously sampled on one A/D clock, 2 µs per sample).
   - True bearing per coda reconstructed identically to `#1090` (`far-groups-plan.md`) from the SAMOS ship velocity/heading track (`far-groups-ship.csv`) via pure-stdlib IRLS current fit and 2 s path integration.
3. **Propagation / causal order bound (triangle inequality):**
   - At a distant array `S`, if whale `B` replies causally to whale `A` with emission latency `τ ≥ 0`, the arrival-time difference at `S` is `Δt_S = t_{B,arr} - t_{A,arr} = τ + (d_{AB} + r_B - r_A) / c`. By the triangle inequality (`r_A ≤ r_B + d_{AB}`), `d_{AB} + r_B - r_A ≥ 0`, so **a causal reply can never arrive at the array before the cue arrives** (`Δt_S ≥ τ ≥ 0`).
   - Inside Group A (range ~19 km, `#1090`), angular separation `Δθ = 0.5°–5°` corresponds to lateral separation `d_⊥ ≈ 0.17–1.66 km` (travel time `0.11–1.08 s` across the group). Therefore:
     - Tight within-group neighbours (`< 1.5°`, `d_⊥ < 0.50 km`, travel time `< 0.33 s`) can physically react and arrive within `0.05–1.0 s` at the array.
     - Distant groups (`≥ 15°`, 7–40 km) cannot react within `1.0 s` (except the two A-after-D/C geometries noted in `#1090`), serving as an internal negative control.
4. **Per-coda acoustic IPI extraction (pure stdlib + `libsndfile.so.1`, 100% timing-independent):**
   - For each of the 507 kept codas in Groups A, C, and D (`kind in ("coda", "three")`, `stray <= 8`, `|delay_ms| < max(|delay_ms|) - 0.4`, inside legs 1–5c), reconstruct all click timestamps `t_k = start + cumsum(gaps_ms)/1000`.
   - For each click, seek in the corresponding 500 kHz FLAC file to `[t_k - 12 ms, t_k + 20 ms]` (`16,000` frames), boxcar-decimate 10× to `50 kHz` (`1,600` samples), apply zero-phase 4th-order Butterworth bandpass (`2.5–12.0 kHz`), compute normalized FFT autocorrelation `|R(lag)| / R(0)` for `lag = 0..599` (`0–12 ms`), average across all clicks of the coda, and boxcar-smooth over 7 samples (`0.14 ms`).
   - Evaluate independently on `ch3` (hp4), `ch4` (hp5), and combined `ch3 + ch4` (plus `ch2` shifted by `delay_ms` as an independent front-array witness reported in diagnostics).
   - Pick peak lag in `2.0–7.0 ms` maximizing `sm[k] + 0.5 * sm[2k]` with robust prominence `z = (peak - median) / (1.4826 * MAD)`.
   - **Reliable IPI gate (frozen):** `z_34 >= 3.5` AND `z_ch3 >= 2.5` AND `z_ch4 >= 2.5` AND `|IPI_ch3 - IPI_ch4| <= 0.20 ms`. Codas failing this gate have `ipi_reliable = False` (abstain on IPI, never imputed).
5. **Echo, shared-click & duplicate-copy screens:**
   - **Shared-click screen:** Exclude any pair `(i, j)` where any click of coda `i` falls within `±2.0 ms` of any click of coda `j` at the array (sensitivity at `±5.0 ms`).
   - **Echo / duplicate-coda copy screen:** Exclude any pair `(i, j)` with equal click count (`n_i == n_j >= 3`), every corresponding ICI within `10.0 ms`, and `|t_i - t_j| <= 2.0 s`.
   - **Same-train split guard:** Exclude any pair with `|delay_i - delay_j| < 0.20 ms` AND `|t_i - t_j| < 0.05 s` (guards against `array_codas.py` splitting one click train).
6. **Three nested two-voice separation definitions (within the same group and same leg):**
   - **Primary A (`Distinct-Combined`):** Same group (`A`, `C`, or `D`), same leg, passing echo/shared-click/split screens, AND either:
     - (i) **IPI-separated:** both have reliable IPI and `|IPI_i - IPI_j| >= 0.25 ms` (any bearing difference, including `< 1.5°`), OR
     - (ii) **Bearing-separated:** `|true_bearing_i - true_bearing_j| >= 1.5°` and `|delay_i - delay_j| >= 0.40 ms`, NOT contradicted by matching reliable IPI (if both reliable, require `|IPI_i - IPI_j| >= 0.15 ms`; if either unreliable, keep by bearing).
   - **Primary B (`Distinct-IPI-Only` — 100% unseen):** Same group, same leg, passing screens, BOTH codas have reliable IPI and `|IPI_i - IPI_j| >= 0.25 ms` (at ANY bearing separation).
   - **Unseen Close-Neighbour Stratum (`Tight < 1.5° IPI-Separated`):** Subset of Primary B with `|true_bearing_i - true_bearing_j| < 1.5°` (~0–0.5 km lateral separation inside the group — never examined in `#1090`).

---

## 4. Primary Metrics, Controls & Statistical Tests (Frozen)

### Test 1: Within-Group Onset Joining Ratio (`J_05` and `J_15`)
For all unordered distinct-whale pairs `(i, j)` within the same `(group, leg)` passing screens:
$$J_{05} = \frac{N(0.05 \le |\Delta t| < 1.00) / 0.95}{N(3.00 \le |\Delta t| < 10.00) / 7.00}, \qquad J_{15} = \frac{N(0.15 \le |\Delta t| < 1.00) / 0.85}{N(3.00 \le |\Delta t| < 10.00) / 7.00}$$
- **Detection-loss correction:** Report both raw `J` and `#1090`'s planted-coda corrected `J_corr = J / 0.938` (SE `0.024` propagated in quadrature on the log scale).
- **Uncertainty 1 (2-min block jackknife):** Exactly as in `#1090` (block = `floor(min(t_i, t_j) / 120)`), 95% CI on `log(J)`.
- **Uncertainty 2 (Within-leg cyclic shift null, 2,000 seeded replicates, `seed = 20261222`):**
  - Within each `(group, leg)`, group codas into **pure spatial/acoustic caller tracks** (greedy agglomerative clustering strictly by `|Δbearing| <= 1.2°` AND, when both IPIs are reliable, `|ΔIPI| <= 0.20 ms` — zero timing used!).
  - In each shift replicate, shift every caller track's codas together by an independent uniform random offset in `[0, L_leg)` wrapped modulo the leg span `L_leg = max(t) - min(t) + 1.0` s, preserving each caller's exact calling rhythm and leg coverage while breaking fine cross-caller alignment.
  - One-sided `p_shift = (1 + #{J_null >= J_obs}) / (1 + 2000)`.
- **Internal negative control:** Recompute `J_05` and `J_15` on **between-group pairs (`≥15°`, `A–C`, `A–D`, `C–D`)** on the exact same 7 legs, and report the ratio `J_within / J_distant` with propagated 95% CI.
- **Distance / angular-separation gradient:** Report `J_05` and `J_15` across `< 1.5°` (IPI-separated), `1.5–4.0°`, `4.0–8.0°`, `8.0–15.0°`, and `≥ 15°` (between-group).
- **Sensitivity suite:** Leave-one-leg-out (all 7 legs), Group A alone vs Groups C+D, `clicks >= 4` only (excluding 3-click codas), `±5 ms` shared-click screen, and `#1090` `stray <= 4` stricter clean screen.

### Test 2: Pre-Onset vs Post-Onset Directional Lead-Placebo Asymmetry (`#865` / `#902`)
1. **Test 2A — Own-Cycle Focal-Voice Lead-Placebo (`#865` Cox-style test):**
   - For every pure spatial/acoustic caller track (as defined above) with `>= 4` codas in a `(group, leg)`, form its silence intervals `(end_prev, start_next]` (censored at `60 s` or leg end; own overlaps excluded).
   - At every focal start `t` and matched risk-set elapsed times (exact stratified Breslow partial likelihood, ridge `λ = 0` with fallback `λ = 1` if monotone, one baseline per `(group, leg, track)` stratum), jointly fit:
     - `z_lag(u) = 1` if another distinct whale in the same `(group, leg)` started a coda in `(t_u - 1.0, t_u - 0.20]` (primary `#865` window; secondary `(t_u - 1.0, t_u - 0.05]`),
     - `z_lead(u) = 1` if another distinct whale in the same `(group, leg)` started a coda in `(t_u + 0.20, t_u + 1.0]` (secondary `(t_u + 0.05, t_u + 1.0]`).
   - Report `O_lag`, `E_own_lag`, `O_lead`, `E_own_lead`, `HR_lag`, `HR_lead`, and `HR_lag / HR_lead` with leave-one-leg-out jackknife 95% CI and cyclic-shift null p-value.
2. **Test 2B — Size-Ordered (IPI) Directional Asymmetry (`Distinct-IPI-Only`):**
   - Orient every `Distinct-IPI-Only` pair as `(Large, Small)` with `IPI_Large - IPI_Small >= 0.25 ms`. Compare `Small after Large` (`t_Small - t_Large ∈ [0.05, 1.0]` s; and `[0.20, 1.0]` s) vs `Large after Small` (`[-1.0, -0.05]` s; and `[-1.0, -0.20]` s) via exact two-sided binomial p-value and cyclic-shift null.
3. **Test 2C — Loudness-Ordered (`Δlevel >= 3.0 dB`) Directional Asymmetry (`#748`/`#1033` wearer-proxy check):**
   - Orient every `Distinct-Combined` pair with `|level_i - level_j| >= 3.0 dB` as `(Loud, Quiet)`. Compare `Loud after Quiet` (`t_Loud - t_Quiet ∈ [0.05, 1.0]` s, analogous to `#737` tag-wearer joining!) vs `Quiet after Loud` (`[-1.0, -0.05]` s, analogous to `#548` non-wearer joining!) via exact two-sided binomial p-value and cyclic-shift null.

---

## 5. Frozen Verdict Thresholds

- **REPLICATED (Within-Group Joining Confirmed):**
  1. `Distinct-Combined` within-group `J_05_corr > 1.25` with 2-min block jackknife 95% CI lower bound `> 1.00` AND within-leg cyclic shift `p_shift <= 0.05`;
  2. `Distinct-IPI-Only` (100% unseen) has `J_05_corr > 1.00`;
  3. Survives all 7 leave-one-leg-out deletions (`min LOLO J_05_corr > 1.00`) AND echo/shared-click screens;
  4. Exceeds the distant-group (`≥15°`) negative control (`J_within / J_distant` 95% CI lower bound `> 1.00`).
  - *Directional sub-verdict:* **Directional heard-onset joining** only if Test 2A `HR_lag / HR_lead` 95% CI lower bound `> 1.00` AND `p_shift <= 0.05`; otherwise **symmetric within-group co-onset**.
- **FAILED / NOT REPLICATED (Tag-Sized Joining Excluded):**
  - `Distinct-Combined` within-group `J_05_corr` has 2-min block jackknife 95% CI upper bound `< 1.42` (excluding the Dominica tag benchmark `1.42` from `#1090`) AND `p_shift > 0.05`, AND `Distinct-IPI-Only` does not pass (`p_shift > 0.05` or CI includes 1.00).
- **INCONCLUSIVE:**
  - Any intermediate outcome (e.g., wide CI straddling `1.00` and `1.42`, insufficient reliable IPI pairs `< 20` local pairs in `Distinct-IPI-Only`, or sign reversal under leave-one-leg-out).

---

## 6. Verification & Reproducibility Plan

1. Commit this frozen plan and `experiments/hawaii-within-group-join.sha256` FIRST, before downloading the remaining 63 FLAC files or computing any outcome.
2. Download the 64 FLAC files strictly outside the repository in `/tmp/whales2human-data/option-c/S08_FLAC/`, verify every SHA-256 against `experiments/hawaii-within-group-join.sha256`, and extract the timing-independent per-coda IPI summary table (507 rows, derived summary of our own acoustic measurements — no raw audio or external annotation rows redistributed).
3. Build a **pure-stdlib scorer** (`experiments/hawaii_within_group_join.py`) with `--selftest` (synthetic planted joining, planted avoidance, planted directional lead/lag, echo/shared-click rejection, and exact null calibration) AND an **independent zero-shared-code verifier** (`experiments/hawaii_within_group_join_check.py`) written from scratch from this plan alone.
4. Keep negative results, misses, and counterexamples fully visible; never relax a frozen threshold after viewing outcomes.
