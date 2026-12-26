# Frozen Plan · Separating Slow Clicks (`SC`) from Codas (`CODA`) During Mid-Water Ascent vs. Descent (`S2648R` + `S429C`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-midwater-sc-vs-coda`
**Stage:** Stage 3 (within-whale vocal-timing asymmetry across depth bands; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** In our sibling branch [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) (`d0ea43e86`, follow-up to [T-2960](../../theories/current/s429c-ascent-descent-pause-asymmetry.md) `#2960`), combined `SC_CODA` pause-gap overlap flipped from **`−0.45 pp` (`p = 0.6299`)** across all transit depths (`0..0.75 z_max`) to **`+3.14 pp` (`16/36` tags pos, `p = 0.0018`, CI `[+0.0102, +0.0625]`)** in mid-water (`200..0.75 z_max`). Related context: [T-2619](../../theories/current/slow-click-answers.md) and Oliveira et al. [S378O](../../SOURCES.md#s378o-male-slow-clicks) (3 males in 2005).
- **Shared encounters:** Reuses the `38` clock-aligned Norwegian male tags (`S429C` `clall.txt` + `S2648R` `experiment_clean.RData` v1, CC BY 4.0; `sw19_243a` duplicate and `sw05_199a` `+19,436.8 s` shifted tag excluded identically to `research/transit-pause-buzz-decomp`).
- **What this distinguishes:**
  1. **`SC_MIDWATER_ASCENT`:** `SC` alone (slow clicks) drives the mid-water ascent excess (`+3.14 pp` from `SC_CODA`), survives pre-first-`SON`, `sw19_241b`-excluded, and `sw09_141a`-excluded guards, and persists on exposure-normalized `SC` **event rate** (marks per hour of mid-water transit).
  2. **`CODA_MIDWATER_ASCENT`:** `CODA` alone drives the mid-water ascent excess while `SC` is null.
  3. **`SHALLOW_DEPTH_OFFSET` / `INCONCLUSIVE`:** neither `SC` nor `CODA` alone robustly passes across event-rate and pre-sonar guards, OR the shallow (`< 200 m`) band actually explains the flip via opposite-sign descent `SC`/`CODA`.

## Blinded inventory (counts only; zero ascent-vs-descent outcomes)

- `S2648R` `experiment_clean.RData` v1 (`320,502,077` bytes, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`, primitive XDR vectors only — no R code run).
- `S429C` `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- Excluding `sw19_243a` (duplicate of `sw19_241a` per `T-2964`) and `sw05_199a` (`+19,436.8 s` clock shift):
  - `SC`: `3,197` marks across `40` tags (`803` with `dur > 0`, median `0.18 s`, p90 `22.89 s`; largest tag `sw09_141a` = `639` marks).
  - `CODA`: `323` marks across `19` tags (`322` with `dur > 0`, median `1.17 s`, p90 `2.20 s`; largest tag `sw09_141a` = `139` marks).
  - Known possible cross-tag leakage (`issue #1062` comment `#80`): `sw19_241b` shares `16/17` codas and `29/140` slow clicks with `sw19_241a` at a common delay — explicitly tested in guard `G3`.

## Whole method (fixed before scoring)

### 1. Dive segmentation and depth bands (exact corrected `T-2960` rule)

1. For each tag in `clall.txt` (among the `38` aligned `S2648R` tags), keep finite `(sss, z)` sorted by ascending `sss` (`mergesort`), split into dives at raw-click gaps `> 600.0 s`.
2. **Mid-water band (`MID`, primary):** require `max_dive_z >= 350.0 m`, `200.0 <= z <= 0.75 * max_dive_z`, `>= 15` clicks and valid consecutive-click span `>= 40.0 s` on both descent (`0..i_max`) and ascent (`i_max..n-1`), matching `G3` of `research/transit-pause-buzz-decomp` verbatim.
3. **Shallow band (`SHALLOW`, diagnostic contrast):** require `max_dive_z >= 200.0 m`, `z < 200.0 m`, `>= 10` clicks and valid consecutive-click span `>= 20.0 s` on both legs.
4. **Full transit band (`FULL`, reference):** `max_dive_z >= 200.0 m`, `z <= 0.75 * max_dive_z`, `>= 20` clicks and span `>= 60.0 s` per leg.

### 2. Separate `SC` and `CODA` metrics

For each tag's `S2648R` rows with finite `start = sfromtot`, define `[start, start + dur]` (`dur = duration` if finite and `> 0`, else `0.0`). Merge overlapping intervals separately for `BUZZ`/`BUZZ?`, `SC`, and `CODA`.

- **Pause-gap fraction (`d_sc_gap`, `d_coda_gap`):** On valid consecutive-click intervals with `dt > 2.50 s` (excluding any gap overlapping `BUZZ`/`BUZZ?` expanded by `±1.0 s`), compute the fraction of leg span in gaps overlapping:
  - `SC` expanded by `±1.0 s` (`pf_sc`, evaluated independently of `CODA`), and
  - `CODA` expanded by `±1.0 s` (`pf_coda`, evaluated independently of `SC`).
  - Also report mutually exclusive `SC_only` / `CODA_only` / `BOTH` so `SC` + `CODA` overlaps are visible.
- **Direct exposure-normalized event rate (`r_sc`, `r_coda`, marks per hour):** Count `SC` and `CODA` **mark onsets** whose `start` lies inside any valid consecutive-click transit span `[t_k, t_{k+1}]` of the band (regardless of whether `dt > 2.50 s`), divided by total valid span in **hours** (`3600 * count / span_s`). Compute `d_rate = r_asc - r_desc` within each dive, averaged per tag.
- **Direct covered-time fraction (`occ_sc`, `occ_coda`):** Merged union overlap time of `SC` (or `CODA`) intervals inside valid consecutive-click spans `[t_k, t_{k+1}]`, divided by `span_s`. Compute `d_occ = occ_asc - occ_desc`.

### 3. Inference and guards (seed `20261226`)

- Equal-tag mean across qualifying dives within each tag; two-sided sign-flip `p_tag` (exact `2^N` if `N <= 16`, else `10,000` MC flips), 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
- **Date-clustered sensitivity:** average per `swYY_DDD` deployment date prefix.
- **Guards (evaluated on `MID` `SC` and `CODA`):**
  - `G1`: **Pre-first-`SON` dives only** (`dive_end < min(SON start)`, or all dives when `n_son == 0`).
  - `G2`: **Strict overlap `tol = 0.0 s`** for `d_sc_gap` / `d_coda_gap`.
  - `G3`: **Exclude `sw19_241b`** (possible cross-tag `SC`/`CODA` leakage from `sw19_241a`).
  - `G4`: **Exclude `sw09_141a`** (dominant tag: `639` `SC`, `139` `CODA`).
  - `G5`: **Active-tag subset** (restrict `p_tag` for `SC` or `CODA` to tags that have `>= 1` non-zero dive difference, documenting how many tags actually move!).

## Frozen decision rules (primary: `MID` `200..0.75 z_max`, `36` aligned tags)

- **`SC_MIDWATER_ASCENT`:** `d_sc_gap >= +0.015` (`p_tag <= 0.01`), `d_rate_sc > 0` (`p_tag <= 0.05`), AND `d_sc_gap > 0` with `p_tag <= 0.05` in `G1` (pre-`SON`), `G3` (no `sw19_241b`), and `G4` (no `sw09_141a`).
- **`CODA_MIDWATER_ASCENT`:** `d_coda_gap >= +0.015` (`p_tag <= 0.01`), `d_rate_coda > 0` (`p_tag <= 0.05`), AND `d_coda_gap > 0` with `p_tag <= 0.05` in `G1`, `G3`, and `G4`.
- **`BOTH_MIDWATER_ASCENT`:** both `SC` and `CODA` meet the above criteria.
- **`SHALLOW_DEPTH_OFFSET`:** `d_sc_gap` (or `d_coda_gap`) is `> 0` in `MID` (`p <= 0.05`) and `<= 0` in `SHALLOW` (`< 200 m`), while failing one of the pre-`SON`/rate/leave-one-out guards.
- **`NOT_SUPPORTED` / `INCONCLUSIVE`:** otherwise (report exact active tag counts, `SC` vs `CODA` split, and shallow vs mid-water reversal).

## Verification and limits

- Unit tests (`test_score.py`): interval merge & covered-time fraction, `SC`-only vs `CODA`-only gap separation, mark-onset rate counting inside valid spans only (ignoring boundary-crossing excursions), double boundary-crossing zero false events.
- Independent pure-Python stdlib checker (`check.py`, zero imports from `score.py`, `numpy`, or `scipy`): verifies `MID` and `SHALLOW` `n_tags`, `n_dives`, `d_sc_gap`, `d_coda_gap`, `d_rate_sc`, and `d_rate_coda` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 vocal timing on reused Norwegian male tags; zero listener claim).
