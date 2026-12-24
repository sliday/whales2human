# Plan: Does a sperm whale coda's relative rhythm stay invariant when made faster? (Three oceans + single callers)

**Status:** Frozen before computing any tempo-vs-rhythm correlation in `S02`, `S01`, `S782M`, or `S19A`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/tempo-rhythm-invariance`
**Parent track:** [T-1644](../../theories/failed/ratios.md) ("Does the ratio of gaps hold still when one whale makes the same type faster?")

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-1644](../../theories/failed/ratios.md) (codas do not favor simple musical ratios; explicitly listed as next step: whether gap ratios hold still when the same type is made faster), [T-1130](https://github.com/DenisSergeevitch/whales2human/pull/1130) (proportional timing spread), and [T-719](../../theories/failed/tempo-scale.md) (partial tempo adjustment on Pacific five-click pairs). All four datasets (`S02` Pacific, `S01` Caribbean, `S782M` Mediterranean, and `S19A` Dominica single wearers) are reused catalogues, so this is an **exploratory cross-ocean structural test** (Stage 2 pattern, not a Stage 4 listener claim). The distinguishing observation is the within-`(date, coda_type)` Spearman correlation between geometric-mean tempo `mean(ln ICI)` and scale-free log-rhythm spread `SD(ln ICI)` across **three independent oceans** plus **single tagged wearers** (`S19A` `Focal == 1`), split by even vs. uneven coda types.

## Competing explanations

1. **Exact proportional (isometric) scaling (`rho = 0`):** Scaling a coda faster multiplies every interval by a constant `c` (`ICI_k -> c * ICI_k`). Because `ln(c * ICI_k) = ln(c) + ln(ICI_k)`, `SD(ln ICI)` is mathematically invariant to `c`, predicting `rho = 0` for both even and uneven types.
2. **Biomechanical floor / rhythmic flattening (`rho > 0` in uneven types):** If short gaps in uneven codas (e.g., `1+1+3`, `3+1`) hit a minimum biomechanical floor, faster codas must compress their long gaps disproportionately, lowering `SD(ln ICI)` at shorter `mean(ln ICI)` (`rho > 0`).
3. **Fixed additive motor or annotation jitter (`rho < 0` in even types):** If timing noise has constant absolute variance `sigma_t^2` (in seconds), relative log-spread scales as `sigma_t / ICI`, raising `SD(ln ICI)` at faster tempos (`rho < 0`).

## Pinned inputs and versions

All files stay outside Git and are SHA-256 verified before scoring:
- **S02 Pacific** (`pacific_coda_data.csv`, Hersh et al. 2022): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
- **S01 Caribbean** (`DominicaCodas.csv`, Sharma et al. 2024): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
- **S782M Mediterranean** (`med.csv`, Hersh et al. 2026): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- **S19A Dominica single wearers** (`dswp-2014-2016-retagged-maor-2025.csv`, Assayag et al. 2026): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (`Focal == 1` only, excluding `sw133b`).

## Eligibility and metrics

1. Keep codas with `4 <= nClicks <= 40`, valid non-empty/non-`NA`/non-`NOISE` `coda_type` (and `S782M` `clean` rows if a quality column exists; otherwise all valid typed rows), valid `date`, and every `ICI_k > 0.005` s (`k = 1 .. nClicks - 1`).
2. For each coda, compute `tempo = mean(ln(ICI_1..m))` and `spread = sample SD(ln(ICI_1..m))` (`ddof = 1`).
3. Within each dataset, classify each `coda_type` using its dataset-wide median `spread`:
   - **Even type:** `median(spread) < 0.25`.
   - **Uneven type:** `median(spread) >= 0.25`.
4. Group by `(date, coda_type)` (for `S19A`, group by `(tag, guy_coda_type)` to enforce strictly single-whale cells, then aggregate by date). Retain every cell with `>= 10` codas and non-zero variance in both `tempo` and `spread`.
5. Compute the Spearman rank correlation `rho` between `tempo` and `spread` inside each cell.
6. **Primary statistic:** Equal-date mean of cell `rho` values, reported separately for **all types**, **even types**, and **uneven types** in each of the four cohorts (`S02`, `S01`, `S782M`, `S19A`).

## Uncertainty, guards, and verdict criteria

- **Significance & uncertainty:** Two-sided date sign-flip permutation test (10,000 flips, seed `20261224`, Bonferroni `α = 0.0125` per cohort) and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`).
- **Pre-specified guards:**
  1. **Single-whale verification (`S19A` `Focal == 1`):** Confirm whether any ocean-level pattern persists inside single tagged callers on a single day (ruling out two whales of different tempos/variants being mixed in one day).
  2. **Per-clan breakdown in `S02`:** Check consistency across Pacific vocal clans.
  3. **Alternative spread metric (`IQR(ln ICI)`):** Confirm robustness against single-gap outliers.
- **Frozen verdict criteria:**
  - **Cross-ocean departure from isometric scaling (`SUPPORTED_EXPLORATORY`):** In **either** even or uneven types, the equal-date mean `rho` has the **same sign** and two-sided `p <= 0.0125` in **at least two of the three oceans** (`S02`, `S01`, `S782M`) AND the same sign in single-wearer `S19A`.
  - **Isometric scaling holds (bounded null):** Mean `rho` lies within `[-0.10, +0.10]` across all three oceans with 95% CIs including zero (or opposite signs across oceans).
  - **Inconclusive:** Mixed or underpowered across oceans.

## Verification

Write a primary scorer (`experiments/tempo-rhythm-invariance/score.py`, NumPy/pandas/SciPy) with `--self-test` (proving `rho ≈ 0` under synthetic exact proportional scaling and `rho > 0` under a biomechanical floor) and an independent pure-Python stdlib checker (`experiments/tempo-rhythm-invariance/check.py`, zero shared code, pure-Python Spearman rank correlation) verifying all four SHA-256 digests, cell counts, date counts, and equal-date mean `rho` to `< 1e-9`.
