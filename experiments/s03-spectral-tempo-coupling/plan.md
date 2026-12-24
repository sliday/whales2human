# Plan: Are spectral peak frequency and spectral stability independent of coda tempo in 2023 Galápagos codas (S03)?

**Status:** Frozen before computing any spectral-vs-tempo correlation in `S03`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/s03-spectral-tempo-coupling`
**Related tracks:** [T-1747](../../theories/current/vowel-length.md) (discrete Dominica coda vowel vs. call length, inconclusive), [T-1783](../../theories/current/two-kinds.md) (coda vowels and depth), [T-2462](https://github.com/DenisSergeevitch/whales2human/pull/2462) (`S03` tempo-rhythm transfer)

## Question and competing explanations

If sperm whale coda spectral resonance ("vowels", quantified continuously by first spectral peak `mean_pk1` and within-coda spectral mismatch `mismatchpct` in Beguš 2026 `S03`) and coda tempo (`mean(ln ICI)`) are **combinatorially independent** production channels, then within the same `(date, nClicks)` cell they should be uncorrelated (`rho ≈ 0`). Conversely, if faster click repetition rates alter nasal air-sac pressure/volume or reduce inter-click recovery time, faster codas (shorter `tempo`) should systematically shift `mean_pk1` or raise within-coda spectral instability (`mismatchpct`).

We test both endpoints on `S03` (2023 Galápagos codas, 687 rows across 23 dates):
1. **Endpoint 1 (`mean_pk1` vs. `tempo`):** Within-`(date, nClicks)` Spearman `rho(mean(ln ICI), mean_pk1)`.
2. **Endpoint 2 (`mismatchpct` vs. `tempo`):** Within-`(date, nClicks)` Spearman `rho(mean(ln ICI), mismatchpct)`.

## Pinned input and version

File stays outside Git and is SHA-256 verified before scoring:
- **`S03` Galápagos 2023** (`s03_galapagos_2023.csv`, Beguš 2026, `https://osf.io/download/tgn2u/`): SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.

## Eligibility and metrics

1. Keep codas with `3 <= nClicks <= 40` (`nClicks = 1 + count(valid ICI_k)`), valid `date`, every `ICI_k > 0.005 s`, and finite `mean_pk1` and `mismatchpct`.
2. Compute `tempo = round(mean(ln(ICI_1..m)), 12)`, `pk1 = round(mean_pk1, 12)`, and `mism = round(mismatchpct, 12)`.
3. **Primary cells:** Group by `(date, nClicks)` and retain every cell with `>= 8` codas and non-zero variance in both variables (blinded coverage: 30 cells across 19 dates). Compute Spearman `rho` per cell and take the **equal-date mean `rho`** for each of the two endpoints.
4. **Pre-specified guards:**
   - **Cell-size sensitivity (`>= 5` codas):** 52 cells across 22 dates.
   - **Second spectral peak (`mean_pk2` vs. `tempo`, `>= 5` codas):** Check whether any shift appears in the second formant-like peak.
   - **Within-vowel guard (`autovbycoda == 'a'` and `'i'` separately, `>= 5` codas):** Distinguish continuous within-vowel frequency shift from discrete `a`/`i` vowel-class switching.
   - **Click-count vs. `mean_pk1` within each date (`date >= 10` codas, 22 dates):** Test whether longer codas (more clicks) have different spectral peaks on the same day.

## Uncertainty and frozen verdict criteria

- **Significance & uncertainty:** Two-sided date sign-flip permutation test (10,000 flips, seed `20261224`, Bonferroni `α = 0.025` for two primary endpoints) and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`).
- **Spectral-tempo coupling supported (`COUPLING_SUPPORTED`):** Either primary endpoint achieves `|mean_rho| >= 0.15` with two-sided `p <= 0.025`, agrees in sign at `>= 5` codas, and (for `mean_pk1`) persists in sign inside at least one discrete vowel class (`a` or `i`).
- **Independence / bounded null (`INDEPENDENCE_NULL`):** Both primary endpoints have `p > 0.05` and 95% CIs including zero (ruling out strong biomechanical coupling `|rho| > ~0.20`).
- **Inconclusive:** `0.025 < p <= 0.05` or conflicting signs across guards.

## Verification

Write a primary scorer (`experiments/s03-spectral-tempo-coupling/score.py`) with `--self-test` (proving `rho ≈ 0` under independent spectral/temporal draws and `rho > 0.5` under linear coupling) and an independent pure-Python stdlib checker (`experiments/s03-spectral-tempo-coupling/check.py`, zero shared code, no NumPy/pandas/SciPy) verifying the SHA-256 digest, eligible count, cell/date counts, and equal-date mean `rho` for both primary endpoints and guards to `< 1e-9`.
