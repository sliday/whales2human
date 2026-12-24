# Plan: Out-of-sample replication of transit-column faster clicking on ascent (`S299R` Norway + `S744A` Azores 2017)

**Status:** Frozen before computing any ascent-vs-descent ICI contrast in `S299R` or `S744A`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/transit-click-pace-replication`
**Parent track:** [T-2463](https://github.com/DenisSergeevitch/whales2human/pull/2463) (7-ocean `S429C` depth-matched ascent vs. descent click pace)

## Frozen prediction from T-2463

In [T-2463](https://github.com/DenisSergeevitch/whales2human/pull/2463), pooling all depths across 117 clean `S429C` tags missed the primary gate (`−2.39%`, `p = .0129`), whereas the pre-specified **strict transit-column guard** (`z <= 0.75 * z_max`) revealed a strong **7-of-7-ocean** asymmetry: sperm whales clicked **~10% faster on ascent than on descent at the exact same depth and vertical speed** (`Δ = −0.1000`, `−9.51%`, `p = .0001`, 86/107 tags; speed-matched `−9.73%`, 81/101 tags; Azores `−13.1%`, Norway `−9.8%`).

Here we test that exact frozen transit-column prediction on **two completely unseen, zero-overlap archives** from two ocean basins:
1. **`S299R` (Norway 2016–2017, 13 unseen baseline `BP` tags):** Strictly excludes `sw16_131a` and `sw16_134a` (which appeared in `S429C` `ListOfTagsUsed.txt`) and strictly excludes all sonar-exposure periods (`ExposureType != 'BP'`).
2. **`S744A` (Azores 2017 `sw17_196a`, CC0, 20 unseen strict-transit dives):** Disjoint in year and deployment from all `S429C` Azores tags, carrying regular click times (`CLreg`), click depths (`CLreg_depth`), seafloor distance (`bottom_dist`), and prey-echo range (`echo_per_click`).

## Pinned inputs and versions

Both archives stay outside Git and are SHA-256 verified before scoring:
- **`S299R`** (`Supplement_data.csv`, Isojunno et al. 2021): SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`.
- **`S744A`** (`sw17_196a_data.mat`, Tønnesen et al. 2020, Zenodo `3981161`, CC0): SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`.

## Eligibility and metrics

### Cohort 1: `S299R` (13 unseen baseline Norway tags)
1. Exclude `sw16_131a` and `sw16_134a`; retain only baseline (`ExposureType == 'BP'`) regular search trains with `ClickN >= 5`, valid `depth_first`, `depth_last`, `vspeed_mean`, `sfromtot`, and `0.20 <= ICI_med <= 2.50 s`.
2. Compute train midpoint depth `z_m = 0.5 * (depth_first + depth_last)` and segment each tag into dives using `>= 480 s` gaps in `sfromtot`. Retain dives with `z_max >= 250 m`.
3. Assign 50-m depth band `band = 50 * floor(z_m / 50)` for `band >= 150 m`. Label trains with `vspeed_mean > +0.30 m/s` as **descent** and `vspeed_mean < −0.30 m/s` as **ascent**.
4. Within each `(dive, band)` having `>= 1` descent and `>= 1` ascent train and satisfying the **strict transit rule** `(band + 50) <= 0.75 * z_max`, compute `Δ_band = median(ln ICI_med_asc) − median(ln ICI_med_desc)` and `Δ_vz = median(|vspeed_asc|) − median(|vspeed_desc|)`.
5. Aggregate equally across bands -> dive -> **tag** (primary unit = 13 unseen tags; secondary unit = 11 distinct tag-days merging `sw17_182a/b` and `sw17_186a/b`). Also report all-band, bottom (`z > 0.75 * z_max`), and speed-matched (`abs(Δ_vz) <= 0.30 m/s`) guards.

### Cohort 2: `S744A` (Azores 2017 `sw17_196a`, 27 dives)
1. Apply the exact `T-2463` click-level rule to each dive's `CLreg` and `CLreg_depth` (`>= 100` clicks, `z_max >= 250 m`, `0.20 <= ICI <= 2.50 s`, 10-click local `vz` with `dt >= 1.0 s`, `i < i_max` and `vz > +0.30 m/s` vs `i > i_max` and `vz < −0.30 m/s`, `>= 10` clicks each way per 50-m band `>= 150 m`).
2. Compute **strict transit** `(band + 50) <= 0.75 * z_max` equal-dive mean `Δ` (blinded coverage: 20 dives), plus speed-matched (`abs(Δ_vz) <= 0.30 m/s`), all-band (25 dives), and bottom (`z > 0.75 * z_max`) comparisons.

## Uncertainty and frozen verdict criteria

- **Significance & uncertainty:** Two-sided sign-flip permutation test (10,000 flips, seed `20261224`; by tag in `S299R` and by dive in `S744A`) and 10,000-resample bootstrap 95% CI (seed `20261224`).
- **Replication supported (`REPLICATION_SUPPORTED`):** Strict-transit `Δ <= −0.05` (`p <= 0.025`) in **BOTH** `S299R` (unseen Norway tags) **AND** `S744A` (unseen Azores 2017 dives), with both remaining negative under speed-matching (`abs(Δ_vz) <= 0.30 m/s`).
- **Partial replication (`PARTIAL_REPLICATION`):** Exactly one cohort meets `Δ <= −0.05` (`p <= 0.025`).
- **Replication failed (`REPLICATION_FAILED`):** Neither cohort meets `Δ <= −0.05` (`p <= 0.025`).

## Verification

Write a primary scorer (`experiments/transit-click-pace-replication/score.py`) with `--self-test` and an independent pure-Python stdlib checker (`experiments/transit-click-pace-replication/check.py`, zero shared code; pure-Python CSV parser for `S299R` and independent verification of `S744A` via `scipy.io.loadmat` with pure-Python median/stats) verifying both SHA-256 digests, tag/dive/band counts, and strict-transit `mean_delta` to `< 1e-9`.
