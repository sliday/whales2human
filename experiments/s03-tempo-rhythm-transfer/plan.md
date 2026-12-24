# Plan: Does Pacific negative tempo-rhythm coupling transfer out-of-decade to 2023 Galápagos codas (S03)?

**Status:** Frozen before computing any tempo-vs-rhythm correlation in `S03`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/s03-tempo-rhythm-transfer`
**Parent track:** [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459) (three-ocean tempo-vs-rhythm invariance) and [T-1644](../../theories/failed/ratios.md)

## Closest result, shared encounters, and distinguishing observation

In [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459), `S02` Pacific codas (1978–2014) showed a strong negative within-`(date, coda_type)` Spearman correlation between geometric-mean tempo `mean(ln ICI)` and scale-free rhythm spread `SD(ln ICI)` (`mean rho = −0.2554`, `p = .0001`, 120/146 dates negative; uneven `−0.3195`, even `−0.1532`), matching `S782M` Mediterranean (`−0.1674`, `p = .0041`), whereas Dominica (`S01` uneven `+0.1653`, `S19A` single wearers `+0.1860`) had the opposite sign.

**Distinguishing test:** `S03` (Beguš 2026 Galápagos 2023 codas, `2023-02-15` to `2023-05-04`, 23 dates) has **zero date overlap** with `S02` (1978–2014) and was independently annotated without `S02`'s automated clustering labels. Testing `S03` out-of-decade separates:
1. **Real Pacific biological coupling (`rho < 0` in `S03`):** Faster Pacific codas genuinely exhibit larger relative rhythm spread `SD(ln ICI)` nine years later on independently annotated Galápagos recordings.
2. **Catalogue / clustering artifact (`rho ≈ 0` or `> 0` in `S03`):** `S02`'s negative correlation was driven by `S02`'s automated `coda_type` clustering boundaries or legacy recording/annotation properties rather than a general Pacific production law.

## Pinned inputs and versions

Both files stay outside Git and are SHA-256 verified before scoring:
- **S03 Galápagos 2023** (`s03_galapagos_2023.csv`, Beguš 2026, `https://osf.io/download/tgn2u/`): SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
- **S02 Pacific** (`pacific_coda_data.csv`, Hersh et al. 2022, used strictly to build frozen scale-invariant Galápagos `loc == 'GAL'` coda-type templates for Secondary Test 2 and matched-method reference): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.

## Eligibility and metrics

1. Keep `S03` codas with `4 <= nClicks <= 40` (where `nClicks = 1 + count(non-empty valid ICI_k)`), valid `date`, and every `ICI_k > 0.005` s (`k = 1 .. nClicks - 1`).
2. For each coda, compute `tempo = round(mean(ln(ICI_1..m)), 12)`, `spread = round(sample SD(ln(ICI_1..m), ddof=1), 12)`, and `iqr = round(IQR(ln(ICI_1..m)), 12)`.
3. **Primary test (clustering-free `(date, nClicks)` cells):** Group `S03` by `(date, nClicks)`, retain every cell with `>= 8` codas and non-zero variance in `tempo` and `spread` (blinded count: 25 cells across 17 dates), compute Spearman `rho(tempo, spread)` per cell, and take the **equal-date mean `rho`**.
4. **Secondary test (frozen `S02`-GAL scale-invariant template assignment):** From `S02` (`loc == 'GAL'`), compute the mean centered log-ICI vector `z_k = ln(ICI_k) - mean(ln ICI)` for every `(nClicks, coda_type)` with `>= 10` codas. Because `z_k` is mathematically invariant to multiplicative tempo scaling, assign each `S03` coda to its nearest `S02`-GAL template of the same `nClicks` (Euclidean distance in `z`-space). Group by `(date, assigned_type)` with `>= 8` codas (and sensitivity `>= 5` codas) and compute equal-date mean `rho`.
5. **Pre-specified guards:**
   - **Matched `(date, nClicks)` reference on `S02` GAL (`loc == 'GAL'`):** Confirm that `S02` GAL itself shows strongly negative `rho` under the exact same clustering-free `(date, nClicks)` grouping.
   - **Within-vowel guard (`autovbycoda == 'a'` vs `'i'`):** Recompute `(date, nClicks, vowel)` (`>= 5` codas) to rule out a mixture of `a`-vowel and `i`-vowel codas creating or masking the slope.
   - **Alternative spread metric (`IQR(ln ICI)`):** Confirm robustness against single-gap outliers.
   - **Sensitivity threshold (`>= 5` and `>= 10` codas per cell):** Verify stability across cell-size cutoffs.

## Uncertainty and frozen verdict criteria

- **Significance & uncertainty:** Two-sided date sign-flip permutation test (10,000 flips, seed `20261224`) and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`).
- **Transfer supported (`TRANSFER_SUPPORTED`):** Primary `(date, nClicks)` equal-date mean `rho <= −0.10` with two-sided sign-flip `p <= 0.025`, **AND** Secondary `S02`-template equal-date mean `rho < 0` with `IQR` agreeing in sign.
- **Transfer failed (`TRANSFER_FAILED`):** Primary `(date, nClicks)` equal-date mean `rho > −0.10` or two-sided `p > 0.05` (or wrong sign `>= 0`).
- **Inconclusive:** Primary `rho <= −0.10` with `0.025 < p <= 0.05` or secondary template/IQR guard flips sign.

## Verification

Write a primary scorer (`experiments/s03-tempo-rhythm-transfer/score.py`) with `--self-test` (proving `S02`-template assignment in centered `z`-space is invariant to tempo scaling and yields `rho ≈ 0` on synthetic isometric data) and an independent pure-Python stdlib checker (`experiments/s03-tempo-rhythm-transfer/check.py`, zero shared code, no NumPy/pandas/SciPy) verifying both SHA-256 digests, eligible counts, cell/date counts, and equal-date mean `rho` for both Primary and Secondary tests to `< 1e-9`.
