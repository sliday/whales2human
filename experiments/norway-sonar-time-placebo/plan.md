# Frozen Plan · Does Deployment-Time Drift Explain Norway's Post-Sonar Ascent Click-Gap Shift?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-sonar-time-placebo`
**Stage:** Stage 3 (within-whale disturbance vs deployment-time control; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - [T-2960](../../theories/current/s429c-ascent-descent-pause-asymmetry.md) (`#2960`) and [T-2960 follow-up · `transit-dive-boundaries`](../../theories/current/transit-dive-boundaries.md) (`#3146`, merged on `origin/main`) showed Norway's ascent-minus-descent click-gap excess (`> 2.50 s`) is `+20.64 pp` on `437` archive dives (`32` depth-verified tags, `23` date groups) and withdrew the "pure acoustic silence" label for unmarked detection gaps.
  - Our sibling branch [`research/norway-sonar-pause-asymmetry`](https://github.com/sliday/whales2human/tree/research/norway-sonar-pause-asymmetry) (`2dea41055`, `MIXED_OR_INCONCLUSIVE`) found on `18` paired Norwegian tags (`600 s` segments, `60` pre / `112` post non-straddling dives) that `d_total` rose from `+19.11 pp` pre-`SON` to `+29.28 pp` post-`SON` (**`delta_d_total = +10.17 pp [+2.28, +19.36]`, `13/18`, `p_tag = 0.0284`, date `p = 0.0215`**), and **late `> 6 h` post-`SON` stayed `+9.80 pp (p = 0.0361)`** — nearly identical to acute `0–6 h` (`+12.42 pp`).
- **Shared encounters:** Reuses **`S2648R` v1** (`experiment_clean.RData`, OSF `g698z`, CC BY 4.0; primitive XDR vectors only, no R code run) and **`S429C`** `clall.txt` (both SHA-256 verified below). Uses exact `#3146` depth/UTC verification (`screen()`). Zero listener claim; unmarked gaps are never called "pure silence."
- **Critical rival explanation:** Post-`SON` dives always occur *later in a deployment* than pre-`SON` dives. A sustained late `> 6 h` increase (`+9.80 pp`) could be **deployment-time, fatigue, bout-stage, or diel drift** rather than sonar exposure.
- **Distinguishing predictions:**
  - **Deployment-time drift rival (`TIME_DRIFT_EXPLAINS`):** Unexposed deployments (non-`S2648R` `S429C` tags globally and/or never-exposed Norwegian `no-SON` tags) show positive `late − early` asymmetry (`>= +5 pp, p_tag <= 0.05`), and controlling for elapsed deployment time `t_hours` collapses Arm C's `β_step` below `+5 pp` (or its 95% tag-bootstrap CI includes `0` while `β_time` CI `> 0`).
  - **Persistent post-sonar shift (`SONAR_SHIFT_BEYOND_TIME`):** Arm C archive dives show `delta_d_total >= +5 pp (p_tag <= 0.01, date p <= 0.05)` AND tag-FE `β_step >= +5 pp` (95% tag-bootstrap CI `> 0`), while neither unexposed placebo (Arm A or Arm B) shows `>= +5 pp` at `p_tag <= 0.05`.
  - **Segmentation artifact (`NO_ARCHIVE_SONAR_EFFECT`):** Moving from `600 s` segments to `#3146`-screened archive `dtab` dive boundaries collapses Arm C `delta_d_total` below `+5 pp` or `p_tag > 0.05`.

## Blinded inventory and SHA-256 checksums (zero gap outcomes seen)

- `S429C` `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- `S2648R` v1 `experiment_clean.RData`: SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
- **Exact `#3146` `screen()` on `S2648R`:** `32` tags pass; `13` rejected (`sw05_196a`, `sw05_199a`, `sw05_199c`, `sw17_179a`, `sw17_182a`, `sw17_184a`, `sw19_241b`, `sw19_243a`, `sw19_244a`, `sw19_248a`, `sw19_250a`, `sw19_250b`, `sw19_255d`).
- **Arm A (non-`S2648R` `S429C` tags, `600 s` segments, `>= 2` qualifying dives):** **`74` tags, `422` dives, `54` `tg[:8]` dates** (median span `7.95 h`).
- **Arm B (Norwegian `no-SON` tags passing `#3146` `screen()`, archive `dtab` dives, `>= 2` qualifying dives):** **`8` tags, `85` dives, `8` `tg[:8]` dates**.
- **Arm C (Norwegian sonar-exposed paired non-straddling tags passing `#3146` `screen()`, archive `dtab` dives):** **`20` tags, `123` pre / `175` post dives (`11` straddling excluded), `20` `tg[:8]` dates**.
- *(Unscreened `G4` sensitivity: `10` `no-SON` tags / `100` dives; `24` paired tags / `141` pre / `229` post / `14` straddling dives.)*

## Whole method (fixed before scoring)

### 1. Click-gap asymmetry metric (`T-2960` / `#3146` rule)

- Load finite `(sss, z)` click rows sorted stably by ascending `sss`.
- For a dive `(td, zd)`: require `max_z = max(zd) >= 200.0 m`, `i_max = argmax(zd)`, `hi_z = 0.75 * max_z`. On both descent (`0..i_max`) and ascent (`i_max..n-1`): `m = (z <= hi_z)`, `v = m[:-1] & m[1:]`, require `sum(m) >= 20` clicks and `sum(dt[v]) >= 60.0 s`.
- Leg long-gap fraction: `pf = sum(dt[v & (dt > 2.50)]) / sum(dt[v])`.
- Asymmetry: **`d_total = pf_asc - pf_desc`**.
- **Neutral 4-way gap-label decomposition** (for `S2648R` archive dives; `tol = 1.0 s`, priority `buzz > sc_coda > rc_omit > unmarked`, `rc_omit` requires `>= 50%` overlap): `d_buzz + d_sc_coda + d_rc_omit + d_unmarked == d_total`. **"unmarked" means no overlapping archive sound label — not verified acoustic silence.**

### 2. Dive boundaries and elapsed time

- **Arm A (`S429C` outside `S2648R` `dtab`):** split at raw click gaps `> 600.0 s`. For each tag with `n >= 2` qualifying dives, set `half = n // 2`, `early = dives[:half]`, `late = dives[n - half:]` (middle dive omitted when `n` is odd so halves are equal and strictly chronological). Compute `delta_late_minus_early = mean(late d_total) - mean(early d_total)`.
- **Arm B (`#3146`-screened `S2648R` `no-SON`, `first_son == +inf`):** archive `dtab` boundaries `[d_start, d_end]` (`np.searchsorted(t, [s, e])`). Same balanced `early` vs `late` contrast `delta_late_minus_early`.
- **Arm C (`#3146`-screened `S2648R` paired `SON` tags):** archive `dtab` boundaries `[d_start, d_end]`. Non-straddling partition: `pre` if `td[-1] < first_son`, `post` if `td[0] >= first_son`, else `strad` (excluded from primary paired contrast and reported). Compute `delta_d_total = mean_post(d_total) - mean_pre(d_total)`, `delta_pf_asc`, `delta_pf_desc`, and the 4-way additive `delta_d_*`.
- **Elapsed time `t_hours`:** midpoint of each qualifying dive `(td[0] + td[-1]) / 2.0` minus the tag's **first qualifying dive midpoint**, divided by `3600.0`.

### 3. Tag-fixed-effects time-adjusted models

- Demean every regressor and `d_total` within each tag (exact Frisch-Waugh-Lovell fixed effects):
  - **Arm A & B:** `d_total_{i,d} = α_i + β_time * t_hours_{i,d} + ε_{i,d}`. Also report equal-tag mean of per-tag OLS slopes (for tags with `t_hours` span `>= 0.5 h`).
  - **Arm C (joint model):** `d_total_{i,d} = α_i + β_step * I(post_{i,d}) + β_time * t_hours_{i,d} + ε_{i,d}`.
  - Uncertainty for FE coefficients: **tag-cluster bootstrap** (`2,000` resamples of whole tags with replacement, linear 2.5/97.5% quantiles, seed `20261226`).
- Equal-tag contrasts (`delta_late_minus_early`, `delta_d_total`, etc.): two-sided sign-flip `p` (`10,000` MC flips, exact `2^N` when `N <= 16`) and 95% bootstrap CI (`2,000` resamples). Date-clustered check averages tags sharing `tg[:8]`.

### 4. Guards (no primary vote)

- **`G1` (diel / UTC time-of-day):** add `cos(2π * hour_utc / 24)` and `sin(2π * hour_utc / 24)` from `S2648R` `mtab_all` UTC offset (`median(utc - tm)`) to Arm C's tag-FE model (and fit separately on Arm B `no-SON`).
- **`G2` (within-period slopes in Arm C):** fit tag-FE `β_time_pre` on `pre-SON` dives only (`>= 2` dives per tag) and `β_time_post` on `post-SON` dives only (`>= 2` dives per tag).
- **`G3` (`600 s` segment-rule continuity):** rerun Arm C with `600 s` segments (exact Iteration 41 rule) and fit `β_step + β_time`.
- **`G4` (unscreened `S2648R` archive sensitivity):** rerun Arm B (`10` tags) and Arm C (`24` tags) without `#3146`'s depth-agreement filter (still excluding `sw19_243a` duplicate).
- **`G5` (leave-one-date-out):** recompute Arm C `delta_d_total` and `β_step` dropping each `tg[:8]` date in turn. Also report UTC-day cluster check (`dtab` UTC start day).
- **`G6` (Arm A by regional/year prefix):** split Arm A into `pm*`, `sw01-sw03`, `sw14-sw17`, `sw18-sw21` to check consistency across non-`S2648R` deployments.

## Frozen decision rules

- **`TIME_DRIFT_EXPLAINS`:** (`Arm A` OR `Arm B` has `delta_late_minus_early >= +0.05` AND `p_tag <= 0.05`) AND (`Arm C` `β_step < +0.05` OR `β_step` 95% tag-CI includes `0` while `β_time` 95% tag-CI `> 0`).
- **`SONAR_SHIFT_BEYOND_TIME`:** `Arm C` `delta_d_total >= +0.05` AND `p_tag <= 0.01` AND `date p <= 0.05` AND `β_step >= +0.05` (95% tag-CI `> 0`) AND neither `Arm A` nor `Arm B` has `delta_late_minus_early >= +0.05` at `p_tag <= 0.05`.
- **`NO_ARCHIVE_SONAR_EFFECT`:** `Arm C` `delta_d_total < +0.05` OR `p_tag > 0.05`.
- **`MIXED_OR_INCONCLUSIVE`:** otherwise.

## Verification and limits

- `test_score.py`: synthetic unit tests verifying (1) exact balanced `early`/`late` split for odd and even `n`, (2) exact additive gap-label identity `sum(d_cat) == d_total`, (3) exact tag-FE OLS recovery on planted pure-drift vs pure-step synthetic data, and (4) strict `#3146`-screened `pre`/`post`/`strad` partition.
- `check.py` (zero imports from `score.py`): independent recomputation of Arm A `delta_late_minus_early`, Arm B `delta_late_minus_early`, Arm C `delta_d_total`, and Arm C tag-FE `(β_step, β_time)` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 control only; zero listener claim; unmarked gaps never interpreted as silence).
