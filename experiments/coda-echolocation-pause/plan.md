# Plan: Does another whale's coda pause or slow a tagged sperm whale's active echolocation?

**Status:** Frozen before scoring any post-coda clicks (`t > TsTo`).
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/coda-echolocation-pause`

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-1623](../../theories/failed/sonar-wait.md) (whether another whale's coda delays the *start* of sonar from silence on these same Dominica tags: +15 s, p = .24) and [T-2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) (whether another whale's coda increases pauses in steady clicking on the Hawaii towed array, without tag-wearer identity or depth). All seven qualifying Dominica dates (`2014-04-16`, `2015-03-02`, `2015-03-19`, `2015-03-31`, `2015-04-01`, `2015-04-07`, `2016-05-12`) are reused from S01, S19A, and S429C, so this test is **exploratory** (not an independent biological replication). The observation that distinguishes a listener response from natural descent/foraging drift is whether another whale's coda arriving at an actively echolocating tagged whale increases pauses or lengthens inter-click intervals in `[t0, t0 + 10]` s beyond depth-, vertical-speed-, and pace-matched control moments on the same tag, beyond a 5-second pre-cue placebo (`[t0 - 5, t0]` vs `[t0 - 10, t0 - 5]`), and after screening for wearer codas and cross-tag shared clicks.

## Competing explanations

1. **Listener interruption / acoustic yielding:** Regular echolocation clicks (~220–236 dB re 1 μPa) could mask incoming social codas, or hearing a companion's coda during descent/foraging could trigger an orienting pause or slowdown. Prediction: after another whale's coda arrives at `t0`, the tagged whale pauses more often (`Δ_pause > 0`) or lengthens its inter-click interval (`Δ_pace > 0`) over `[t0, t0 + 10]` s relative to matched control moments, with no comparable jump in the 5 s before `t0`.
2. **Shared descent phase and natural ICI drift (strongest rival):** Blinded pre-cue screening shows most qualifying codas occur during descent (74–287 m depth, vertical speed ~1.1–1.4 m/s), where search-click ICIs naturally lengthen with depth and whales naturally transition or pause. Matching controls on the same tag by depth, vertical speed, and prior ICI, plus checking the pre-cue placebo, separates dive-phase drift from a post-coda response.

## Pinned inputs and versions

All source files stay outside the repository and are SHA-256 verified before scoring:

- **S19A** (`dswp-2014-2016-retagged-maor-2025.csv`, Assayag, Gero, Paradise & Diamant 2026 / DSWP): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Used for `Tag`, `TsTo`, `Focal`, and `codaNUM2018`.
- **S429C** (`clall.txt`, Marques et al. 2024 supplement `f35af43` / DSWP): SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Used for `tag`, `sss` (elapsed click time in seconds), and `z` (depth in meters).
- **S01** (`DominicaCodas.csv`, Sharma et al. 2024 / Project CETI / DSWP): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Used only to map `codaNUM2018` to recording `Date` (normalized to ISO `YYYY-MM-DD`).

## Tag inclusion and clock alignment

- Keep Dominica 2014–2016 tags present in both S19A and S429C (mapping S429C `swYY_XXX` to S19A `swXXX`).
- Exclude `sw133b` (no `Focal` labels in S19A).
- Exclude `sw115b` and `sw134a` a priori due to known S429C vs S06/S19A clock/depth mismatches documented in [T-1623](../../theories/failed/sonar-wait.md) (8.3 m and 200.5 m discrepancies).
- Apply the verified [T-429](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off) / T-1623 clock correction to `sw091a`: subtract `11.23` s from S429C `sss` whenever `sss > 6432.0` s. Report sensitivity without `sw091a`.
- Sort S429C clicks per tag by corrected `sss` ascending.

## Eligibility rules (strictly pre-cue, `t <= t0`)

- Candidate cue: every S19A row with `Focal == 0` (non-wearer coda) and finite `TsTo`; set `t0 = TsTo`.
- Collect all S429C clicks `w_pre` on the same tag satisfying `t0 - 10.0 <= sss <= t0`.
- A coda qualifies if and only if:
  1. `len(w_pre) >= 4`,
  2. every consecutive interval `g` in `diff(w_pre)` satisfies `0.25 <= g <= 2.50` s,
  3. `0.0 <= t0 - w_pre[-1] <= 2.0` s.
- Pre-cue covariates (from `w_pre` and corresponding `z_pre`):
  - `pre_ici = median(diff(w_pre))`
  - `z0 = z_pre[-1]`
  - `dz0 = (z_pre[-1] - z_pre[0]) / (w_pre[-1] - w_pre[0])` (m/s, positive = descending).
- Pre-cue flags (not primary exclusions; used for sensitivity):
  - `has_f1_pre = 1` if any S19A row on the same tag with `Focal == 1` has `t0 - 10.0 <= TsTo <= t0`.
  - `bout_id`: within each tag sorted by `t0`, increment when `t0 - prev_eligible_t0 >= 60.0` s.

Blinded pre-cue screening (inspecting only `t <= t0`) yields **36 eligible codas** across **8 tags**, **7 dates**, and **11 bouts** (35 without a wearer coda in `[t0 - 10, t0]`).

## Primary endpoints (scored on `[t0, t0 + 10.0]` s)

Let `w_post` be all S429C clicks on the same tag with `t0 < sss <= t0 + 10.0`.

1. **P1 · Pause indicator (`pause` in `{0, 1}`):** Form `seq = [w_pre[-1]] + w_post + [t0 + 10.0]`. Let `max_gap = max(diff(seq))`. Set `pause = 1` if `max_gap > max(2.5, 3.0 * pre_ici)`, else `0`.
2. **P2 · Log-ICI pace shift (`pace_shift`):** Form `icis_post = diff([w_pre[-1]] + w_post)`. Keep regular intervals `valid = [g for g in icis_post if 0.20 <= g <= 3.00]`. If `len(valid) >= 2`, set `pace_shift = ln(median(valid) / pre_ici)`; else `NaN` (abstain on P2, count reported).

## Matched control comparison

On each qualifying tag, build a control grid `tc` every `10.0` s from `min(sss) + 15.0` to `max(sss) - 15.0`. Retain `tc` if:
- `|tc - t_coda| >= 60.0` s for **every** S19A row (`Focal` 0, 1, or NaN) on that tag, and
- `tc` satisfies the exact same pre-cue eligibility rules as a coda.

For each eligible coda `(tag, t0, pre_ici, z0, dz0)`, match all eligible control moments on the **same tag** using tiered tolerances:
- **Tier 1:** `|z_c - z0| <= 50.0` m, `|dz_c - dz0| <= 0.40` m/s, `|ln(ici_c / pre_ici)| <= 0.25`.
- **Tier 2** (only if `< 5` Tier 1 matches): `|z_c - z0| <= 100.0` m, `|dz_c - dz0| <= 0.80` m/s, `|ln(ici_c / pre_ici)| <= 0.40`.
- **Tier 3** (only if `< 5` Tier 2 matches): `|ln(ici_c / pre_ici)| <= 0.40` (or all controls on that tag if still `< 5`, flagged in output).

Define `ctrl_pause = mean(pause_c)` over matched controls and `ctrl_pace = mean(pace_shift_c)` over matched controls with finite `pace_shift_c`. Excesses:
- `ex_pause_i = pause_i - ctrl_pause_i`
- `ex_pace_i = pace_shift_i - ctrl_pace_i`

## Aggregation, uncertainty, and decision rules

- **Primary unit:** recording date, equal weight per date (`sw091a` and `sw091b` share `2015-04-01` and are pooled into one date mean).
- Primary statistics: `Δ_pause = mean_d(mean_{i in d}(ex_pause_i))` and `Δ_pace = mean_d(mean_{i in d}(ex_pace_i))`.
- **Significance:** Exact one-sided sign-flip permutation test across the `D` contributing dates (`2^D` exact flips; for `D = 7`, `128` flips, minimum `p = 0.0078125`). Bonferroni threshold `α = 0.025` per endpoint.
- **Uncertainty:** 10,000-resample date-cluster bootstrap 95% CI (fixed seed `20261224`).
- Also report bout-level means, pooled coda-level means, leave-one-date-out sensitivity, and a full per-event table including misses and abstentions.

## Pre-specified rival checks and guards

1. **Pre-cue placebo (`t0 - 5.0` s):** Score `[t0 - 5.0, t0]` against `[t0 - 10.0, t0 - 5.0]` (`>= 3` clicks in `[t0 - 10, t0 - 5]`, all ICIs in `[0.25, 2.50]` s, last click `<= 2.0` s before `t0 - 5.0`), matched against identically structured 5 s control windows on the same tag.
2. **Short post-window (`[t0, t0 + 5.0]` s):** Check whether an immediate brief pause or slowdown is diluted over 10 s.
3. **No wearer coda (`has_f1_pre == 0`):** Exclude any event where the wearer itself made a coda in `[t0 - 10, t0]`.
4. **Cross-tag shared-click screen:** For dates with a paired tag in S429C (`106a/b`, `061b/c`, `078a/b/c`, `090a/b`, `091a/b`), check whether `>= 50%` of the pre-cue clicks in `[t0 - 10, t0]` match a click on the paired tag within `±0.15` s after applying the verified T-429 / T-1623 inter-tag clock offsets (`061c - 061b`, `090b - 090a`, `091b - 091a`, `078a/b/c`, `106a/b` estimated from shared clicks / published offsets). Report primary metrics with and without flagged events.
5. **Dominant-date deletion:** Recompute `Δ_pause` and `Δ_pace` dropping each date in turn (highlighting `2015-04-01`, the largest date with 14 codas, and `2015-03-02`, 9 codas).

## Frozen verdict criteria

- **Supported (exploratory lead):** Either P1 (`Δ_pause >= +0.10`) or P2 (`Δ_pace >= +0.05`) has exact one-sided date sign-flip `p <= 0.025`, stays positive without the dominant date, exceeds the pre-cue placebo, and survives both `no_f1_pre` and the cross-tag shared-click screen.
- **Not supported (failed prediction):** Neither P1 nor P2 passes the primary gate, AND the 95% date-bootstrap upper bound is `< +0.25` for P1 and `< +0.12` for P2 (or the point estimate is `<= 0` for both).
- **Inconclusive:** Neither supported nor bounded below those limits, or fewer than 5 dates contribute.

## Verification

Write two independent Python implementations (a primary scorer `experiments/coda-echolocation-pause/score.py` and an independent checker `experiments/coda-echolocation-pause/check.py` built from this plan without importing the scorer) and verify exact agreement on all event counts, exclusions, matched control counts, primary metrics, and p-values.
