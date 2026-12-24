# Exploratory plan & audit record: PhaseHunter-Coda arrival-picking benchmark, OBS-vs-hydrophone physics check, and contributor how-to

**Status:** Exploratory methodology & benchmark tool (does not claim a biological translation or recipient response; provides a millisecond click/coda arrival picker and public broadband hydrophone hunting guide for future recipient studies).

**Exploratory timing & prior examination disclosure:** The initial `v3` summary was generated at `2026-12-20T19:49:12Z` (before the `19:53:47Z` plan commit and after `v1`/`v2` training runs), so this benchmark is explicitly **exploratory** rather than a pre-registered confirmation. Before running `v3`, we audited `S04` May Dominica (`60 kHz` FLAC + XLS), `S07` WhAM (`orrp/DSWP`), `S09` WhaleSonic (`100 kHz` tetrahedral HDF5), MBARI MARS (`256 kHz` `pacific-sound-256khz`), and OOI Regional Cabled Array (`64 kHz` `HYDBBA` + `200 Hz` OBS), catching three code bugs (global std normalization under `+56 dB` ship rumble, `len(times) > 0` coverage masking, and local-slice `Calibrator` scaling) plus two field-archive confounders (OOI `1.2235 s` narrowband pings and MBARI `data_off=344` vs `314` WAV header shift).

## 1. Encounter/date-disjoint benchmark & pass/fail rules
- **Training/val/test separation (full SHA-256 manifest in [split_manifest_sha256.json](phasehunter-coda/split_manifest_sha256.json)):**
  - `S04` May Dominica (`60 kHz` FLAC + human XLS):
    - **Train/Val (20 May 2018):** `sw140b` (`12` train files / `464` codas; `2` val files `sw140b_Coda_7`, `sw140b_Coda_8` / `34` codas; `sw140b_Coda_19/21/26` excluded as overlapping stems).
    - **Held-out Encounter/Date-Disjoint Test (23 May 2018):** `sw143a` (`9` files `sw143a_Coda_1..9`, `172` codas — completely separate recording date and encounter, 3 days after `sw140b`).
    - **Same-Encounter Diagnostic (20 May 2018, reported separately, excluded from primary test):** `sw140a` (`4` files `sw140a_Coda_2/3/15/16`, `88` codas — shares the 20 May 2018 encounter with `sw140b`, cross-correlating at `r = 0.89–0.99` at `1.19 s` offset).
  - `S07` WhAM DSWP: SHA-256 deduplicated real test clips (`46` windows from `s07_test_env.npy` embedded in real MBARI `yn_audit=0` noise; DSP peak proxies, not human analyst picks).
  - Real ocean-noise & instrument-ping negatives: MBARI MARS `256 kHz` `yn_audit=0` absent days (`2022-05-24` & `2022-07-20`, `80` real held-out windows) + OOI Axial Base `64 kHz` `1.2235 s` pings (`2026-10-01 00:00Z` train; `00:05Z` held-out test, `60` windows) + synthetic echolocation negatives (`60` windows).
  - `S09` WhaleSonic Dec 29 (`100 kHz`, `Tetra-A` vs `Tetra-Top` across `Rec-A..D`): zero-analyst physical timing check (never trained on `S09`).
- **Matching tolerances & evaluation code (`experiments/phasehunter_eval.py`):**
  - `click_tol_ms = 15.0`, `coda_tol_ms = 45.0`, `click_min_sep_ms = 15`, `coda_min_sep_ms = 120`, `phasehunter_click_thr = 0.45`, `phasehunter_coda_thr = 0.50`, `phasehunter_coda_presence_thr = 0.50`, `s09_tetra_tol_ms = 2.5`.
- **Competitors evaluated on identical windows:** `PhaseHunter-Coda` (`v3`, 3 seeds: `42, 137, 2026`, loaded from `safetensors`), `Bermant-CNN` (`2,400` steps, same `sw140b` train split), `TKEO-DSP` (`3–20 kHz` bandpass + Teager-Kaiser + adaptive MAD + ICI grouper), and `PAMGuard-Energy` (broadband SNR + ICI grouper), plus published `S04` literature reference from Gubnitsky et al. (*Sci Rep* 2025, CETI `Coda-detector`).
- **Exploratory evaluation gates (`experiments/phasehunter_verdict.py`):**
  - Strict win requires worst-of-3-seeds to beat best competitor by more than the 3-seed spread.
  - Four gates: (1) beat competitors on encounter-disjoint `S04` (`sw143a`) Click F1 and Coda-Start F1, (2) `≥95%` rejection on unseen `REAL_NOISE_AND_PING`, (3) positional bias spread `< 5 ms` across early/mid/late thirds of the `3.0 s` window, (4) `S09` zero-analyst tetrahedral median `|dt| ≤ 0.50 ms`.

## 2. Empirical OBS vs broadband hydrophone physics check *(not reported in this PR)*
- Originally planned to test co-located OOI `64 kHz` broadband hydrophones (`HYDBBA102/302`) against `200 Hz` OBS (`OO.HYSB1`, `OO.AXBA1`) on simultaneous `2026-10-01` windows; omitted from this PR because the raw OBS/hydrophone coupling scripts and outputs are not committed here.
