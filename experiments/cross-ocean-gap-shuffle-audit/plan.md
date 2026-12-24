# Plan: Does cross-ocean coda tempo-rhythm coupling exceed the within-cell gap-position shuffle null?

**Status:** Frozen before computing any within-cell gap-position shuffle null on `S02`, `S782M`, `S01`, or `S19A`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/cross-ocean-gap-shuffle-audit`

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459) (within-`(date, coda_type)` Spearman `rho(tempo, SD(ln ICI))` tested against zero across `S02`, `S782M`, `S01`, and `S19A`) and [T-2462](https://github.com/DenisSergeevitch/whales2human/pull/2462) (where `@DenisSergeevitch` showed that `S03`'s `rho = −0.4088` did not exceed a within-cell gap-position shuffle null of `−0.3975`, `p = .40`, while `min_ICI > 0.05 s` showed an exploratory excess `−0.3876` vs `−0.2603`, `p = .001`). All four catalogues (`S02`, `S782M`, `S01`, `S19A`) are reused from `T-2459`, so this test is an **exploratory methodological audit** (not new biological encounters). The distinguishing observation is whether the observed equal-date `mean_rho(tempo, SD(ln ICI))` inside each `(date, coda_type)` cell in `S02`, `S782M`, `S01`, and `S19A` **significantly exceeds the within-cell gap-position shuffle null** (independently permuting each gap column across codas within each qualifying cell, preserving marginal gap distributions while breaking all cross-gap coupling), both on all eligible codas (`min_ICI > 0.005 s`) and after removing short gaps (`min_ICI > 0.050 s`).

## Competing explanations

1. **Genuine cross-gap non-isometric scaling (coupling hypothesis):** Within a `(date, coda_type)` cell, sperm whales co-vary different gap positions with distinct elasticities when changing tempo. Even after preserving each gap position's marginal distribution (including skew and short-gap outliers), the observed `mean_rho` departs strongly from the within-cell gap-position shuffle null (`|obs − shuffle_mean|` exceeds 98.75% of shuffles, two-sided `p_shuf <= 0.0125`) across both `all eligible` and `min_ICI > 0.050 s`, and in `IQR(ln ICI)`.
2. **Same-gap mathematical / marginal-skew artifact (strongest rival, exposed in T-2462):** Because `tempo = mean(ln ICI)` and `spread = SD(ln ICI)` are computed from the same log-gaps, skewed marginal gap distributions at individual positions automatically induce a large non-zero `rho` even when gap positions are statistically independent across codas. Under this rival, observed `mean_rho` sits inside the within-cell gap-position shuffle distribution (`p_shuf > 0.05`), explaining away the zero-null correlations reported in `T-2459`.

## Pinned inputs and versions

All four pinned CSVs are verified by SHA-256 outside Git before scoring:
- **S02 Pacific** (`pacific_coda_data.csv`): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Columns: `date`, `coda_type`, `nclicks`, `ICI1`..`ICI40`.
- **S782M Mediterranean** (`med.csv`): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Filter `codacontam == "clean"` (case-insensitive, stripped). Columns: `date`, `codatype`, `nclicks`, `ICI1`..`ICI40`.
- **S01 Caribbean** (`DominicaCodas.csv`): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Columns: `Date` (normalized `/` -> `-` to merge split-separator dates), `CodaType`, `nClicks`, `ICI1`..`ICI40`.
- **S19A Dominica single wearers** (`S19A.csv` / `dswp-2014-2016-retagged-maor-2025.csv`): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Filter `Focal == 1`, exclude `Tag == "sw133b"`, `date = Tag[:-1]`, `group_key = Tag`, `coda_type = guy_coda_type`, `nClicks`, `ICI1`..`ICI40`. Deduplicate cross-tag shared `Focal == 1` codas within each `(date, nClicks)` (alphabetical tag order; drop any coda whose `m` ICIs all match a previously kept tag's coda within `<= 0.002 s`). Note `S19A` overlaps `S01` 2014–2016.

## Eligibility, cell definition, and metrics

1. **Row eligibility:** Integer `nClicks` in `[4, 40]`, `m = nClicks - 1` finite `ICI1..ICIm` all strictly `> 0.005 s`, non-empty `date` and `coda_type`, excluding `{"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}` AND any `coda_type` containing `"NOISE"` (case-insensitive).
2. **Rhythm class:** Within each cohort, compute each `coda_type`'s median `SD(ln ICI)` across all eligible codas; `even` if `< 0.25`, `uneven` if `>= 0.25`.
3. **Qualifying cells:** Group by `(date, group_key, coda_type)` (where `group_key == date` for `S02`, `S782M`, `S01`, and `Tag` for `S19A`). Keep cells with `>= 10` eligible codas and non-zero variance in both `tempo = mean(ln ICI)` and `spread = SD(ln ICI)` (rounded to 12 decimals for tie consistency, matching `T-2459`).
4. **Equal-date aggregation:** Compute Spearman `rho(tempo, spread)` inside each qualifying cell, average cells within each `date`, and average across dates (`obs_mean_rho`).

## Within-cell gap-position shuffle null (primary test)

For each cohort and subset (`all`, `even`, `uneven`):
- Fix the exact set of qualifying cells from the observed data. (Every coda inside a `(date, group_key, coda_type)` cell has the same click count `nClicks` and gap count `m`; if a `coda_type` label ever spans multiple `nClicks` within one cell, stratify the shuffle by `(date, group_key, coda_type, nClicks)` so only matching gap positions are permuted.)
- Run `N_SHUF = 1,000` iterations (`seed = 20261224`, `numpy.random.default_rng`). In each iteration, inside each cell, independently permute each gap column `j = 0..m-1` across the `n` codas of that cell, recompute `tempo` and `spread` (`SD` or `IQR`), cell Spearman `rho`, and equal-date mean `shuf_mean_rho`.
- Compute:
  - `shuffle_mean`, `shuffle_sd`, and **excess** `delta_rho = obs_mean_rho - shuffle_mean`.
  - **Two-sided empirical `p_shuf`:** `(1 + sum(|shuf - shuffle_mean| >= |obs - shuffle_mean| - 1e-12)) / (N_SHUF + 1)`.
  - **Directional one-sided `p_shuf_dir`:** fraction of shuffles at least as extreme as `obs` in the observed sign of `delta_rho`.
- **Pre-specified guards:**
  1. **`min_ICI > 0.050 s` filter** (directly testing `@DenisSergeevitch`'s `S03` exploratory lead across all 4 cohorts).
  2. **`IQR(ln ICI)`** spread metric (in place of `SD(ln ICI)`).
  3. **`S01` uneven excluding `1+1+3`** (checking whether non-`1+1+3` Dominica uneven codas exceed their gap-shuffle null).

## Frozen verdict criteria

Bonferroni-adjusted two-sided threshold across 4 cohorts: `α = 0.0125`.
- **Coupling exceeds shuffle null (`EXCEEDS_SHUFFLE_NULL`):** On uneven codas (all eligible `min_ICI > 0.005 s`), two-sided `p_shuf <= 0.0125` AND `|obs_mean_rho - shuffle_mean| >= 0.05` in at least two of the three ocean catalogues (`S02`, `S782M`, `S01`), AND survives `min_ICI > 0.050 s` (`p_shuf <= 0.025`, same sign of `delta_rho`).
- **Shuffle-null artifact (`EXPLAINED_BY_SHUFFLE_NULL`):** None of the three ocean catalogues achieves `p_shuf <= 0.0125` and `|delta_rho| >= 0.05` on all-eligible uneven codas (meaning the zero-null correlations of `T-2459` are explained by independent marginal gap distributions).
- **Mixed / Partial (`MIXED_OR_PARTIAL`):** Exactly one ocean catalogue passes, or coupling exceeds the shuffle null only after `min_ICI > 0.050 s` or only in one subset (`even` vs `uneven`).

## Verification

Write a primary scorer (`experiments/cross-ocean-gap-shuffle-audit/score.py`, NumPy/pandas/SciPy) with `--self-test` (verifying that synthetic independent skewed log-gaps yield `delta_rho ≈ 0` and `p_shuf > 0.10` despite `obs_mean_rho < −0.25`, while planted cross-gap elasticity yields `p_shuf < 0.01`) and a completely independent pure-Python stdlib checker (`experiments/cross-ocean-gap-shuffle-audit/check.py`, zero shared code, no NumPy/pandas/SciPy) verifying all four SHA-256 digests, eligible coda/cell/date counts, observed `mean_rho` to `< 1e-9`, and an independent stdlib gap-shuffle null (`200` shuffles) confirming the direction and magnitude of `shuffle_mean` within `±0.02`.
