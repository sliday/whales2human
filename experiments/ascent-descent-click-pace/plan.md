# Plan: At the same depth, does a hunting sperm whale click at a different pace on ascent vs. descent? (Seven ocean basins, S429C)

**Status:** Frozen before computing any ascent-vs-descent ICI contrast in `S429C`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/ascent-descent-click-pace`
**Related tracks:** [T-1420](../../theories/failed/caller-ascent.md) (regular-click deceleration before ascent onset), [T-1827](../../theories/failed/descent-beat.md) (descent beat vs. max depth), [T-1926](../../theories/failed/click-budget.md) (click budget), [T-2011](https://github.com/DenisSergeevitch/whales2human/pull/2011) (pitch vs. click pace)

## Question and competing explanations

On deep foraging dives, sperm whales produce regular echolocation clicks while descending to the prey layer and often continue clicking while ascending back through the **exact same depths**. Matching descent and ascent clicks **within the same dive and the same 50-m depth band** holds individual whale size, hydrostatic pressure, dive, and ocean basin constant. We test three competing explanations across all 118 clean unexposed baseline tags in `S429C` spanning seven ocean populations (`Azores`, `Delaware`, `Dominica`, `GoM`, `Kaikoura`, `Mediterranean`, `Norway`):

1. **Depth-only / symmetric sonar (`Δ ≈ 0`):** Click interval at depth `z` is governed solely by ambient depth / hydrostatic pressure or fixed distance to the scattering layer, predicting no systematic difference between ascent and descent at the same depth (`Δ = median(ln ICI_asc) - median(ln ICI_desc) ≈ 0`).
2. **Slower clicking on ascent (`Δ > 0`, longer ICIs going up):** Descending whales scan downward toward approaching prey/seafloor and click faster (shorter ICIs) as range closes or while actively searching; ascending whales leaving the foraging layer relax click rate / lengthen ICIs (consistent with pre-ascent slowing).
3. **Faster clicking on ascent (`Δ < 0`, shorter ICIs going up):** Descending whales scan long-range ahead into the deep abyss (long two-way travel time -> slower clicks), whereas ascending whales scan shorter range or face surface/prey echoes at shorter ranges.

## Pinned inputs and versions

Both files stay outside Git and are SHA-256 verified before scoring (no raw click times, depths, or source rows committed):
- **`S429C/clall.txt`** (Marques et al. 2024 supplement `f35af43`): SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- **`S429C/ListOfTagsUsed.txt`** (`f35af43`, 118 clean unexposed baseline tags with `location`, `year`, `sex`; strictly excludes all sonar-exposed tags): SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`.

## Eligibility and metrics

1. Retain only tags listed in `ListOfTagsUsed.txt` (118 clean unexposed tags). Sort clicks by elapsed time `sss` within each tag and drop exact/non-increasing duplicate timestamps (`t_i <= t_{i-1}`).
2. Segment each tag into dives using silence gaps `>= 480 s` (8 min, per `T-2438`). Retain dives with `>= 100` clicks and `max(z) >= 250 m`.
3. For each regular click `i` with `0.20 <= ICI_i <= 2.50 s` (`ICI_i = t_i - t_{i-1}`), compute local vertical velocity `vz_i = (z_{min(n-1, i+5)} - z_{max(0, i-5)}) / (t_{min(n-1, i+5)} - t_{max(0, i-5)})` (requiring `dt >= 1.0 s`), and assign 50-m depth band `band = 50 * floor(z_i / 50)` for `band >= 150 m`.
4. Let `i_max` be the first click index reaching `max(z)` in the dive:
   - **Descent click:** `i < i_max` and `vz_i > +0.30 m/s`.
   - **Ascent click:** `i > i_max` and `vz_i < −0.30 m/s`.
5. Within each `(dive, band)` containing `>= 10` descent clicks and `>= 10` ascent clicks (blinded coverage: **117 tags, 848 dives, 5,320 matched dive-bands** across all 7 populations), compute:
   - `Δ_band = median(ln ICI_asc) − median(ln ICI_desc)` (positive = slower clicking / longer ICI on ascent; negative = faster clicking on ascent).
   - Also compute `Δ_vz = median(|vz_asc|) − median(|vz_desc|)` for speed-matching.
6. Aggregate `Δ_band` equally across matched bands within each dive -> dive mean -> equally across dives within each **tag** (primary independent unit = tag; secondary cluster unit = `(location, year, tag_day)` to guard against same-day paired tags).

## Uncertainty, guards, and verdict criteria

- **Primary statistic:** Equal-tag mean `Δ` across all eligible clean tags, with 10,000-flip two-sided tag sign-flip `p` (seed `20261224`) and 10,000-resample tag-cluster bootstrap 95% CI (seed `20261224`).
- **Pre-specified guards:**
  1. **Cross-population replication:** Compute equal-tag mean `Δ` and sign-flip `p` separately for each of the **7 ocean populations** (`Azores`, `Delaware`, `Dominica`, `GoM`, `Kaikoura`, `Mediterranean`, `Norway`).
  2. **Vertical-speed-matched guard (`|Δ_vz| <= 0.30 m/s`):** Restrict to dive-bands where descent and ascent vertical speeds match within `0.30 m/s`.
  3. **Strict transit-phase guard (`z <= 0.75 * z_max`):** Restrict to bands strictly above 75% of dive maximum depth (excluding bottom-phase vertical excursions).
  4. **Same-day cluster guard:** Average tags sharing the same `(location, year, julian_day)` prefix before running the sign-flip test.
- **Frozen verdict criteria:**
  - **Cross-ocean directional asymmetry (`SUPPORTED_EXPLORATORY`):** Equal-tag `|Δ| >= 0.03` (at least ~3% ICI shift) with two-sided `p <= 0.01`, **same sign in at least 5 of 7 ocean populations**, AND persists in both the speed-matched (`|Δ_vz| <= 0.30 m/s`) and strict transit (`z <= 0.75 * z_max`) guards.
  - **Depth-symmetric null (`FAILED_NULL`):** `|Δ| < 0.03` with 95% CI inside `[−0.05, +0.05]`, OR `p > 0.05`, OR fails speed-matched / transit guard.
  - **Inconclusive:** Mixed across populations or guards.

## Verification

Write a primary scorer (`experiments/ascent-descent-click-pace/score.py`) with `--self-test` (proving `Δ ≈ 0` on symmetric synthetic dives and `Δ = +0.10` on synthetic 10% slower ascent) and an independent pure-Python stdlib checker (`experiments/ascent-descent-click-pace/check.py`, zero shared code, no NumPy/pandas) verifying both SHA-256 digests, eligible tag/dive/band counts, and equal-tag mean `Δ` across all 7 populations and guards to `< 1e-9`.
