# Plan: Do sperm whale codas decelerate gradually across interior gaps, or only on the final gap? (Four catalogues + single callers)

**Status:** Frozen before computing any interior-gap slope in `S02`, `S03`, `S782M`, `S01`, or `S19A`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/interior-coda-deceleration`
**Parent track:** [T-1762](../../theories/current/rhythm-universals.md) ("Rhythms of three oceans": final gap is longest 1.7–4.5× chance in Pacific, Mediterranean, and EC2, not EC1)

## Question and competing explanations

[T-1762](../../theories/current/rhythm-universals.md) showed that sperm whale codas frequently end with their longest inter-click interval (`ICI_m`) in the Pacific, Mediterranean, and EC2, though not EC1. A natural structural question remains untested across oceans: **is coda deceleration a gradual motor ramp across the entire body of the call (`ICI_1 < ICI_2 < ... < ICI_{m-1}`), or is it purely a sharp terminal step restricted to the final gap (`ICI_m`)?**

To avoid confounding structural uneven templates (such as `1+1+3`, whose opening gaps are long by definition), our **primary test** focuses on **even codas** (`5 <= nClicks <= 40`, so at least `m = 4` gaps and `m - 1 >= 3` interior gaps after dropping `ICI_m`) across **five cohorts**:
- **S02 Pacific** (1978–2014)
- **S03 Galápagos 2023** (out-of-decade Pacific, zero date overlap with `S02`)
- **S782M Mediterranean** (`clean` rows)
- **S01 Caribbean** (`DominicaCodas.csv`)
- **S19A Dominica single wearers** (`Focal == 1`, excluding `sw133b`)

Competing predictions on **even codas**:
1. **Gradual phrase-final deceleration (`s_int > 0`):** Even after removing the final gap `ICI_m`, the OLS slope `s_int` of `ln(ICI_1 .. ICI_{m-1})` over normalized position `[0, 1]` is significantly positive across oceans.
2. **Sharp terminal boundary step (`s_int <= 0` while `d_term > 0`):** Deceleration occurs exclusively at the final boundary (`d_term = ln(ICI_m) - mean(ln(ICI_1..m-1)) > 0`), while the interior body is flat (`s_int ≈ 0`) or slightly accelerating (`s_int < 0`).
3. **Population-specific interior contour:** Even codas show opposite interior slopes across ocean basins (e.g., positive in Pacific/Mediterranean vs. negative/flat in Caribbean).

## Pinned inputs and versions

All five files stay outside Git and are SHA-256 verified before scoring:
- **`S02` Pacific** (`pacific_coda_data.csv`): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
- **`S03` Galápagos 2023** (`s03_galapagos_2023.csv`): SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
- **`S782M` Mediterranean** (`med.csv`): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- **`S01` Caribbean** (`DominicaCodas.csv`): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
- **`S19A` Dominica single wearers** (`S19A.csv`): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

## Eligibility and metrics

1. Keep codas with `5 <= nClicks <= 40`, valid `date`, valid `coda_type` (for `S02`, `S782M`, `S01`, `S19A`; `S782M` `codacontam == 'clean'`; `S19A` `Focal == 1` excluding `sw133b`), and every `ICI_k > 0.005 s` (`k = 1 .. nClicks - 1`).
2. **Even-coda definition:**
   - In `S02`, `S782M`, `S01`, `S19A`: coda types with dataset-wide median `SD(ln ICI) < 0.25`.
   - In `S03` (which has no `coda_type` column): individual codas with `SD(ln ICI) < 0.25`.
3. For each coda (`m = nClicks - 1 >= 4` gaps), let `y_k = ln(ICI_k)`:
   - **Interior slope `s_int` (primary metric):** OLS slope of `y_1 .. y_{m-1}` against `x_k = (k - 1) / (m - 2)` (`k = 1 .. m - 1`, strictly excluding `ICI_m`).
   - **Terminal step `d_term`:** `y_m - mean(y_1 .. y_{m-1})`.
   - **Full slope `s_full`:** OLS slope of `y_1 .. y_m` against `x_k = (k - 1) / (m - 1)`.
   - **Interior fraction positive `f_int_pos`:** `1` if `s_int > 0`, `0` if `s_int < 0`, `0.5` if tied.
4. Aggregate equally across codas within each `(date, coda_type)` cell (for `S03`: `(date, nClicks)`; for `S19A`: `(tag, guy_coda_type)`), then equally across cells within each **date** -> **equal-date mean** for each cohort. (All-type results are also reported as a secondary reference.)

## Uncertainty and frozen verdict criteria

- **Significance & uncertainty:** Two-sided date sign-flip permutation test (10,000 flips, seed `20261224`, Bonferroni `α = 0.01` across 5 cohorts) and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`).
- **Universal gradual interior deceleration (`GRADUAL_UNIVERSAL`):** Even-coda equal-date `s_int > +0.02` with `p <= 0.01` in **at least 3 of the 4 ocean catalogues** (`S02`, `S03`, `S782M`, `S01`) **AND** positive in single-wearer `S19A`.
- **Terminal-step-only / no universal interior ramp (`TERMINAL_ONLY_OR_MIXED`):** Even-coda `s_int` fails to be significantly positive (`<= +0.02` or `p > 0.01` or opposite sign) in at least 2 of the 4 ocean catalogues, or flips sign in `S19A`.

## Verification

Write a primary scorer (`experiments/interior-coda-deceleration/score.py`) with `--self-test` (proving `s_int > 0` on a gradual ramp and `s_int = 0, d_term > 0` on a sharp terminal step) and an independent pure-Python stdlib checker (`experiments/interior-coda-deceleration/check.py`, zero shared code, no NumPy/pandas) verifying all five SHA-256 digests, eligible counts, date counts, and equal-date mean `s_int` and `d_term` across all 5 cohorts to `< 1e-9`.
