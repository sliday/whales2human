# Frozen Plan · Does a Short-Lived Acute Sonar Spike Decay Over Post-Exposure Dives (`S2648R` × `S429C`)?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-sonar-acute-decay`
**Stage:** Stage 3 (within-whale acute disturbance vs decay control; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - [T-2960 follow-up · `transit-dive-boundaries`](../../theories/current/transit-dive-boundaries.md) (`#3146`) established depth- and UTC-verified `S2648R` archive `dtab` dive boundaries (`32` tags passing `screen()`, `437` dives, `+20.64 pp`) and withdrew the `"pure silence"` label for unmarked detection gaps.
  - Our sibling branch [`research/norway-sonar-time-placebo`](https://github.com/sliday/whales2human/tree/research/norway-sonar-time-placebo) (`369f85bad`, `NO_ARCHIVE_SONAR_EFFECT`) showed the pooled `post-SON − pre-SON` shift vanished on `#3146`-screened archive dives (`−0.07 pp [−7.89, +7.61]`, `p_tag = 0.9851`, `p_date = 0.9864`), and unexposed placebos showed no positive drift (`Arm A` `74`t: `−2.06 pp`; `Arm B` `no-SON` `8`t: `−2.39 pp`). **One loophole remained:** in tag-FE OLS, `β_step = +10.62 pp [−5.63, +26.22]` offset a borderline negative `post-only` decay slope (`G2`: `−1.89 pp/hr [−3.90, +0.05]`, `boot p = 0.060`, vs `pre-only +0.11 pp/hr`, `p = 0.849`).
- **Shared encounters:** Reuses **`S2648R` v1** (`experiment_clean.RData`, OSF `g698z`, CC BY 4.0; primitive XDR vectors only, no R code run) and **`S429C`** `clall.txt` (SHA-256 verified below). Uses `#3146` `screen()` verbatim. Zero listener claim; unmarked gaps are never called `"pure silence."`
- **Distinguishing predictions (acute spike-and-decay vs flat null):**
  - **`ACUTE_SONAR_SPIKE_DECAYS`:** the first qualifying post-`SON` dive jumps sharply above pre-`SON` baseline (`delta_first_post >= +5 pp`, `p_tag <= 0.01`, `p_date <= 0.05`), **AND** exceeds both later post-`SON` dives (`first_post − later_post >= +5 pp`, `p_tag <= 0.05`) and the matched `no-SON` pseudo-exposure jump (`Arm B_pseudo`).
  - **`NO_ACUTE_SONAR_SPIKE`:** `delta_first_post < +5 pp` OR `p_tag > 0.05` — closing the `G2` transient-spike loophole.
  - **`ACUTE_SPIKE_NOT_DECAYING` / `MIXED_OR_INCONCLUSIVE`:** otherwise (e.g., positive `delta_first_post` without decay below later dives, or `0.01 < p_tag <= 0.05`, or positive `pseudo-SON` jump on `no-SON` tags).

## Blinded inventory and SHA-256 checksums (zero gap outcomes seen)

- `S429C` `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- `S2648R` v1 `experiment_clean.RData`: SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
- **Exact `#3146`-screened `S2648R` paired tags:** `20` tags (`20` `tg[:8]` dates, `123` pre / `175` post dives, `11` straddling dives on `11` tags).
- **Blinded timing facts:**
  - Median `first_son` relative position `(first_son − t_mid[0]) / (t_mid[-1] − t_mid[0])`: **`0.394`** (range `0.062..0.850`). This exact constant `0.394` is frozen as the pseudo-exposure fraction on unexposed tags.
  - `SON` events per paired tag: median `248.0` (min `82`, max `441`).
  - Tags with `>= 2` post dives: `19 / 20`.
  - Post-`SON` midpoint bins (`post_hr = (t_mid − first_son) / 3600`): `[0, 2) h = 23 dives / 15 tags`, `[2, 6) h = 67 dives / 18 tags`, `>= 6 h = 85 dives / 14 tags`.
- **Unexposed placebo cohorts:** `8` `#3146`-screened Norwegian `no-SON` tags (`85` archive dives, `8` dates); `74` non-`S2648R` `S429C` tags (`422` `600 s` dives, `54` dates).

## Whole method (fixed before scoring)

### 1. Dive metric & `#3146` screen (identical to `norway-sonar-time-placebo`)

- Sort finite `(sss, z)` stably by `sss`. For archive `dtab` dive `[d_start, d_end]`, require `max_z >= 200.0 m`, `hi_z = 0.75 * max_z`, both descent (`0..i_max`) and ascent (`i_max..n-1`) having `>= 20` clicks and valid interval span `>= 60.0 s`.
- `pf = sum(dt[v & (dt > 2.50)]) / sum(dt[v])`; `d_total = pf_asc − pf_desc`.
- Neutral 4-way gap-label decomposition (`tol = 1.0 s`, priority `buzz > sc_coda > rc_omit > unmarked`, `rc_omit` requires `>= 50%` overlap): `d_buzz + d_sc_coda + d_rc_omit + d_unmarked == d_total`. **"unmarked" means no overlapping archive label — not verified acoustic silence.**

### 2. Primary contrast (acute first post-`SON` dive)

For each of the `20` `#3146`-screened paired tags:
- `pre`: all qualifying dives with `t1 < first_son`.
- `post`: all qualifying dives with `t0 >= first_son`, ordered chronologically (`post[0]` = **first post-`SON` dive**, `post[1:]` = **later post-`SON` dives**).
- `strad`: qualifying dives with `t0 < first_son <= t1` (`11` dives on `11` tags).
- **Primary metrics (equal-tag means, `2,000` bootstrap resamples, exact `2^N` flips for `N <= 16` else `10,000` MC flips, seed `20261226`):**
  - **`delta_first_post = d_total(post[0]) − mean(pre d_total)`** (`20` tags, `20` `tg[:8]` dates)
  - **`delta_first_minus_later = d_total(post[0]) − mean(post[1:] d_total)`** (`19` tags)
  - Plus leg (`pf_asc`, `pf_desc`) and neutral 4-way gap decomposition of `delta_first_post`.

### 3. Guards and matched controls (no primary vote unless specified)

- **`G1` (straddling dives, `11` tags):** `delta_strad = mean(strad d_total) − mean(pre d_total)`.
- **`G2` (binned `post_hr` decay profile):** paired `mean(bin d_total) − mean(pre d_total)` within each tag having dives in `[0, 2) h` (`15`t), `[2, 6) h` (`18`t), and `>= 6 h` (`14`t).
- **`G3` (matched pseudo-`SON` placebo on `no-SON` Norway `8`t & global `S429C` `74`t):** set `pseudo_t = t_mid[0] + 0.394 * (t_mid[-1] − t_mid[0])` and measure `delta_pseudo_first = d_total(first dive starting >= pseudo_t) − mean(dives ending < pseudo_t)` (plus `first − later`). Checks whether picking the single first dive after a mid-deployment cutoff produces any spurious bump or regression-to-mean!
- **`G4` (cumulative `SON` exposure dose inside `post` dives):** tag-FE OLS of `d_total` on `log1p(n_son_before)` and `post_hr` (and `log1p(son_dur_before_s)`) across the `19` tags with `>= 2` post dives (`174` dives).
- **`G5` (leave-one-date-out & `tag-FE` indicator model):** `d_total ~ α_i + β_first * I(post[0]) + β_later * I(post[1:]) + β_time * t_hours` (`20`t / `298`d), plus LODO range on `delta_first_post` and `delta_first_minus_later`.
- **`G6` (unscreened archive sensitivity, `24` paired tags, excl. duplicate `sw19_243a`):** rerun `delta_first_post` and `delta_first_minus_later`.

## Frozen decision rules

- **`ACUTE_SONAR_SPIKE_DECAYS`:** `delta_first_post >= +0.05` AND `p_tag <= 0.01` AND `p_date <= 0.05` AND `delta_first_minus_later >= +0.05` (`p_tag <= 0.05`) AND `Arm B_pseudo` `delta_pseudo_first < +0.05` (or `p_tag > 0.05`).
- **`NO_ACUTE_SONAR_SPIKE`:** `delta_first_post < +0.05` OR `p_tag > 0.05`.
- **`MIXED_OR_INCONCLUSIVE`:** otherwise (e.g., `delta_first_post >= +0.05` with `0.01 < p_tag <= 0.05`, or positive without decaying below later dives).

## Verification and limits

- `test_score.py`: unit tests verifying (1) `post[0]` vs `post[1:]` vs `strad` partitioning, (2) `pseudo_t` cutoff at `0.394` on unexposed tags, (3) cumulative `n_son_before` / `son_dur_before_s` dose counting, and (4) additive 4-way gap identity (`sum(d_cat) == d_total`).
- `check.py` (zero imports from `score.py`): independent recomputation of `delta_first_post`, `delta_first_minus_later`, `delta_strad`, and `Arm B_pseudo` `delta_pseudo_first` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 control only; zero listener claim; unmarked gaps ≠ verified silence).
