# Frozen Plan · Out-of-Sample Global Replication & Acoustic-Content Check of Short vs. Long Transit Click Pauses (`S429C` + `S2648R`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/global-pause-duration-regimes`
**Stage:** Stage 3 (within-whale diving kinematics & acoustic content; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:** Our sibling branch [`research/pause-phase-and-duration`](https://github.com/sliday/whales2human/tree/research/pause-phase-and-duration) (`833997fd2`) discovered **`LONG_LESS_GLIDE`** on `23` Dominica `S06` tags (`13` dates, `370` short `(5.0, 8.0] s` vs `375` long `> 8.0 s` transit pauses): short pauses plunged `−54%` in `ODBA` (`−0.7765`), whereas long pauses dropped only `−18%` (`−0.2013`, `long − short = +0.5752, p = 0.0001`), replicated on unexposed `sw16_134ad` (`+0.4494`) and Azores `sw17_196a` (`dpitch +0.3352`). In `S06` (`B = [−15, −6] s`), long pauses also occurred **shallower (`−31.1 m, p = 0.0401`)** and **faster vertically (`+0.103 m/s, p = 0.0075`)**. Two decisive questions remain:
  1. Do the **shallower-depth (`z_long < z_short`)** and **faster-vertical-speed (`v_long > v_short`)** signatures replicate out-of-sample across the **`111` completely unexposed non-`S06` `S429C` tags** (`90` dates, `11,645` pauses)?
  2. In `38` aligned Norwegian tags with human acoustic annotations (`S2648R` × `S429C`), are `> 8.0 s` long pauses **less pure-silent** (e.g., packed with active feeding **`BUZZ`es** or **`SC`/`CODA`s**), OR are they still predominantly **`PURE_SILENT`** (pointing to a genuine biomechanical difference between short rest-glides and longer fast/steep silent transits)?
- **Shared encounters:** Zero overlap with the `23` Dominica `S06` tags (`+ sw16_134ad`, `sw15_078b`, `sw16_134a`) for the primary global replication (`111` non-`S06` `S429C` tags, excl. duplicate `sw19_243a` per `T-2964` and clock-shifted `sw05_199a`). Part B reuses `S2648R` v1 (`38` aligned Norwegian tags, `30` dates) with primitive XDR reading only (no R code executed). Zero listener claim.
- **Distinguishing predictions:**
  - **Kinematics replication:** **`GLOBAL_REGIME_REPLICATED`** (`d_depth <= −15.0 m`, `p_tag <= 0.01` AND `d_v_pre >= +0.03 m/s`, `p_tag <= 0.01` on the `111` non-`S06` tags, date-clustered `p <= 0.01`) vs **`S06_LOCAL_OR_NULL`** (null or reversed on non-`S06` tags).
  - **Acoustic-content mechanism (`S2648R`, `38` Norwegian tags):** **`BUZZ_CONTAMINATED`** (`d_buzz = buzz_long - buzz_short >= +0.10, p_tag <= 0.01`, or `pure_silent_long < 0.50`) vs **`PURE_SILENT_REGIME`** (`pure_silent_long >= 0.70` AND `|d_buzz| < 0.05` or `pure_silent` alone still replicates `d_v_pre > 0, p <= 0.05`).

## Blinded inventory and checksums (zero kinematic or acoustic-label outcomes seen)

- `S429C` `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  - Excluded all `28` `S06` IDs (`sw14_106a/b`, `114a/b`, `119a/b`, `sw15_061a/b/c`, `078a/b/c`, `085a`, `090a/b/c`, `091a/b`, `097a`, `100a/b`, `sw16_103a`, `115a/b`, `133a/b`, `134a`, `134ad`) plus `sw19_243a` (duplicate) and `sw05_199a` (`+19,436.768 s` clock shift).
  - **Primary non-`S06` cohort:** **`111` paired tags**, **`90` dates** (`swYY_DDD` / `pmYY_DDD`), **`3,739` short `(5.0, 8.0] s`** and **`7,906` long `> 8.0 s`** onset pauses (`11,645` total).
- `S2648R` v1 `experiment_clean.RData` (OSF `g698z`, CC BY 4.0): SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
  - **`38` aligned Norwegian tags**, **`30` dates**, **`2,090` short `(5.0, 8.0] s`** and **`6,544` long `> 8.0 s`** onset pauses (`8,634` total).

## Whole method (fixed before scoring)

### 1. Dive segmentation and event selection

Exact `T-2960` / `833997fd2` rule: sort finite `(sss, z)` (`mergesort`), split at raw-click gaps `> 600.0 s`, retain `max_dive_z >= 200.0 m`, `i_max = argmax(z)`, `hi_z = 0.75 * max_dive_z`, transit mask `z <= hi_z`, require `>= 20` clicks and valid span `>= 60.0 s` per leg. An **onset event** is a valid transit interval `[t_k, t_{k+1}]` with `dt > 5.00 s` and `15.0 s` contiguous active clicking (`dt <= 2.50 s`) immediately preceding `t_k` inside the same transit leg. Partition into **`short`: `5.00 < dt <= 8.00 s`** and **`long`: `dt > 8.00 s`**.

### 2. Primary click-table kinematic metrics (available on all `111` non-`S06` tags)

For each onset event `[t_k, t_{k+1}]`:
- **`z_pre` (m):** mean click depth `z` over clicks inside `[t_k - 15.0, t_k - 6.0]` (fallback skipped if empty).
- **`v_pre` (m/s):** mean `|z_{j+1} - z_j| / (t_{j+1} - t_j)` over consecutive click intervals strictly inside `[t_k - 15.0, t_k - 6.0]` (requiring `>= 2` intervals with `dt > 0.05 s`).
- **`v_in` (m/s, diagnostic inside pause):** `|z_{k+1} - z_k| / (t_{k+1} - t_k)`.

Paired tag contrasts (**`long − short`**, averaged within each tag, then equal-tag mean across paired tags):
- **`d_depth = mean_tag(z_pre_long) - mean_tag(z_pre_short)`** (m; **predicted `< 0`**)
- **`d_v_pre = mean_tag(v_pre_long) - mean_tag(v_pre_short)`** (m/s; **predicted `> 0`**)
- **`d_v_in = mean_tag(v_in_long) - mean_tag(v_in_short)`** (m/s; inside-pause check)

### 3. Guards (Part A)

- **`G1` (leg split):** ascent-only and descent-only separately.
- **`G2` (depth-matched `v_pre` and `v_in`, `100 m` strata):** within each tag, bin events by `floor(z_pre / 100.0)`, keep strata holding `>= 2` short AND `>= 2` long events, compute `mean_long - mean_short` weighted by `min(n_short, n_long)` per stratum — eliminates pure depth confounding!
- **`G3` (exclude Norwegian `S2648R` tags):** check the **`73` non-`S06`, non-`S2648R` tags** (`pm` + non-Norway `sw`!) as a third completely separate sub-cohort.
- **`G4` (date-clustered):** average paired `long − short` across tags sharing `tg[:8]` (`90` dates).

### 4. Acoustic-content check (Part B: `S2648R`, `38` Norwegian tags, `tol = 1.0 s`)

Exact `d0ea43e86` gap classifier (priority order: `buzz` > `sc_coda` > `rc_omit` ≥ 50% > `pure_silent`; zero R code executed, primitive XDR vectors only):
- For each tag, compute category fractions `f_cat_short` and `f_cat_long`, and paired `d_cat = f_cat_long - f_cat_short`.
- Also restrict `S2648R` to **pre-`SON`** dives (before `first_son`) as a sonar-free sensitivity!
- Also recompute **`d_depth`, `d_v_pre`, `d_v_in` strictly on `PURE_SILENT` short vs `PURE_SILENT` long pauses** (removing every `BUZZ`, `SC_CODA`, and `RC_OMISSION`!).

### 5. Inference (seed `20261226`)

Equal-tag means, two-sided sign-flip `p_tag` (`10,000` MC flips, exact `2^N` if `N <= 16`), 95% tag-bootstrap CI (`2,000` resamples).

## Frozen decision rules

### Kinematics verdict (`111` non-`S06` tags)
- **`GLOBAL_REGIME_REPLICATED`:** `d_depth <= -15.0` (`p_tag <= 0.01`, `date p <= 0.01`) AND `d_v_pre >= +0.03` (`p_tag <= 0.01`, `date p <= 0.01`).
- **`PARTIAL_REPLICATION`:** both in predicted direction (`d_depth < 0`, `d_v_pre > 0`) with at least one passing `p_tag <= 0.01` and `date p <= 0.05`.
- **`S06_LOCAL_OR_NULL`:** otherwise.

### Acoustic-content verdict (`S2648R`, `38` Norwegian tags)
- **`BUZZ_CONTAMINATED`:** `d_buzz >= +0.10` (`p_tag <= 0.01`) OR `mean(f_pure_silent_long) < 0.50`.
- **`PURE_SILENT_REGIME`:** `mean(f_pure_silent_long) >= 0.70` AND (`|d_buzz| < 0.05` OR (`pure_silent` `d_v_pre > 0`, `p_tag <= 0.05`)).
- **`MIXED_ACOUSTIC`:** otherwise.

## Verification and limits

- `test_score.py`: verifies (1) `z_pre` / `v_pre` / `v_in` exact formulas, (2) depth-matched `G2` removes pure depth confounding, (3) `S2648R` gap classifier priority (`buzz > sc_coda > rc_omit > pure_silent`), and (4) complete exclusion of all `28` `S06` IDs + `sw19_243a` + `sw05_199a`.
- `check.py` (zero imports from `score.py`): independent recomputation of non-`S06` `d_depth`, `d_v_pre`, `d_v_in`, and `S2648R` `d_buzz` / `d_pure_silent` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 kinematics & acoustic content; zero listener claim).
