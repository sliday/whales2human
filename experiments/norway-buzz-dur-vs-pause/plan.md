# Frozen Plan · Out-of-Ocean Norwegian Test of Opposing Buzz-Duration vs. Post-Buzz-Pause Vertical-Speed Effects (`S2648R` × `S429C`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-buzz-dur-vs-pause`
**Stage:** Stage 3 (within-whale foraging kinematics; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - Sibling branch [`research/s590z-buzz-braking-regimes`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-braking-regimes) (`5c73f5760`) discovered two opposing `p = 0.0001` swimming-speed effects on `S590Z` Dominica `2014–2018` (`20` individuals, `3,453` buzzes): `buzz_duration_s > 5.0 s` faster (`+0.0924 m/s`, `19/19`) and `post_buzz_pause_s > 3.0 s` slower (`−0.0644 m/s`, `18/20` neg).
  - Sibling branch [`research/buzz-dur-vs-pause-transfer`](https://github.com/sliday/whales2human/tree/research/buzz-dur-vs-pause-transfer) (`a48f439f3`) confirmed both **out-of-time on `Project CETI 2024`** (`9` paired units, `227` buzzes: `+0.2630 m/s, 8/9, p = 0.0391` and `−0.2213 m/s, 8/9 neg, p = 0.0195`; joint OLS `+0.2124 / −0.1559`), while single-whale Azores `sw17_196a` matched every sign but was underpowered.
  - Related background: [T-590](../../theories/current/tempo-pause.md) (`#590`) predicted `post_buzz_pause_s` from `median_click_rate_hz`, not vertical speed across buzz duration and post-buzz pause.
- **Independent ocean & archive:** Reuses **`S2648R` v1** (OSF `g698z`, CC BY 4.0, human-annotated Norwegian `BUZZ`/`BUZZ?` intervals; primitive XDR vectors only, no R code run) paired with **`S429C`** `clall.txt` regular clicks (zero overlap with Dominica `S590Z`/`S06` or Azores `sw17_196a`). Excluded `sw19_243a` (duplicate per `T-2964`) and `sw05_199a` (`+19,436.768 s` clock shift). Zero listener claim.
- **Chord-attenuation safeguard:** Across-buzz chord speed `v_span = |z_post - z_pre| / (t_post - t_pre)` mechanically shrinks as the denominator grows whenever a trajectory bends. Therefore our **primary** outcome is **`v_pre`** (mean `|dz/dt|` over consecutive regular clicks strictly *before* buzz onset `[a - 15.0, a]`), completely independent of buzz duration and pause duration! `v_span` is reported solely as a diagnostic.
- **Distinguishing predictions:**
  - **`NORWAY_OPPOSING_CONFIRMED`:** fixed Dominica cutoffs hold on Norwegian `v_pre` (`buzz_dur > 5.0 s`: `> 0, p <= 0.05`; `post_pause > 3.0 s`: `< 0, p <= 0.05`) **AND** cutoff-free continuous `G1` per-tag OLS confirms `beta_b > 0` (`p <= 0.05`) and `beta_p < 0` (`p <= 0.05`).
  - **`PARTIAL_OR_CONTINUOUS_ONLY`:** either (a) one primary cutoff passes `p <= 0.05` while the other matches sign, OR (b) continuous `G1` confirms opposing signs (`beta_b > 0, beta_p < 0`, both `p <= 0.05`, at least one `p <= 0.01`).
  - **`NOT_CONFIRMED`:** otherwise.

## Blinded inventory and SHA-256 checksums (zero speed outcomes seen)

- `S429C` `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- `S2648R` v1 `experiment_clean.RData`: SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
- Blinded qualifying buzz events (`0 <= a - t[i_pre] <= 15.0 s`, `0 <= t[i_post] - b <= 60.0 s`, excl. `sw19_243a`, `sw05_199a`): **`25` paired tags (`20` dates)** hold all four cells: **`buzz_dur <= 5.0 s`: `595`**, **`> 5.0 s`: `7,321`**; **`post_pause <= 3.0 s`: `5,406`**, **`> 3.0 s`: `2,510`** (`7,916` total before requiring `>= 2` intervals inside `[a - 15.0, a]`).

## Whole method (fixed before scoring)

### 1. Event extraction and zero-leakage speed metrics

For each `BUZZ` or `BUZZ?` interval `[a, b]` (`dur = b - a > 0`) on aligned Norwegian tags (excl. `sw19_243a`, `sw05_199a`):
1. Find last regular click `i_pre` with `t[i_pre] <= a`, and first regular click `i_post` with `t[i_post] > b`. Require `0.0 <= a - t[i_pre] <= 15.0` and `0.0 <= t[i_post] - b <= 60.0`. Set **`post_pause = t[i_post] - b`** and **`buzz_dur = b - a`**.
2. **`v_pre` (primary, m/s):** mean `|z[j+1] - z[j]| / (t[j+1] - t[j])` over consecutive clicks strictly inside `[a - 15.0, a]` (require `>= 2` intervals with `dt > 0.05 s`).
3. **`z_pre` (secondary, m):** mean `z` over clicks inside `[a - 15.0, a]`.
4. **`v_post` (secondary, m/s):** mean `|z[j+1] - z[j]| / (t[j+1] - t[j])` over consecutive clicks strictly inside `[t[i_post], t[i_post] + 15.0]` (require `>= 2` intervals with `dt > 0.05 s`).
5. **`braking = v_post - v_pre` (secondary, m/s):** negative = vertical braking across the buzz.
6. **`v_span` (diagnostic only, m/s):** `|z[i_post] - z[i_pre]| / (t[i_post] - t[i_pre])` (affected by chord attenuation).

### 2. Primary splits (exact Dominica cutoffs, equal-tag paired `high − low`)

- **Split A (`buzz_dur`):** `> 5.0 s` vs `<= 5.0 s` (predicted `d_v_pre > 0`).
- **Split B (`post_pause`):** `> 3.0 s` vs `<= 3.0 s` (predicted `d_v_pre < 0`).

### 3. Guards

- **`G1` (cutoff-free continuous & within-tag median split):**
  - Within-tag median split for `buzz_dur` and `post_pause` on `v_pre`.
  - Continuous **tag-FE OLS**: `v_pre = alpha_tag + beta_b * ln(buzz_dur) + beta_p * ln(1 + post_pause)` (pooled tag-FE AND per-tag OLS slopes tested with two-sided sign-flip `p` across tags).
- **`G2` (pre-`SON` only):** restrict to buzzes with `a < first_son`.
- **`G3` (`100 m` depth-matched):** within-tag `100 m` strata on `z_pre` (`>= 2` lo and `>= 2` hi, `min(n_lo, n_hi)`-weighted) for `v_pre` and `v_post`.
- **`G4` (date-clustered):** average paired contrasts across tags sharing `tg[:8]`.
- **`G5` (strict `BUZZ` only):** exclude `"BUZZ?"` uncertain annotations.

### 4. Inference (seed `20261226`)

Equal-tag means, two-sided sign-flip `p` (`10,000` MC flips, exact `2^N` when `N <= 16`), 95% bootstrap CI (`2,000` resamples, linear quantiles).

## Frozen decision rules (`v_pre` primary + `G1` continuous)

- **`NORWAY_OPPOSING_CONFIRMED`:** `d_v_pre(buzz_dur > 5) > 0` (`p_tag <= 0.05`) AND `d_v_pre(post_pause > 3) < 0` (`p_tag <= 0.05`), AND continuous `G1` per-tag `beta_b > 0` (`p <= 0.05`) and `beta_p < 0` (`p <= 0.05`).
- **`PARTIAL_OR_CONTINUOUS_ONLY`:** either (a) one primary cutoff passes `p <= 0.05` in the predicted direction while the other matches sign, OR (b) continuous `G1` per-tag `beta_b > 0` and `beta_p < 0` with both `p <= 0.05` and at least one `p <= 0.01`.
- **`NOT_CONFIRMED`:** otherwise.

## Verification and limits

- `test_score.py`: verifies `v_pre`/`v_post`/`braking` exact formulas, zero chord-attenuation on `v_pre` for bent trajectories, tag-FE continuous OLS recovery of planted opposing slopes `(+0.10, -0.07)`, depth-matched `G3`, and `BUZZ` vs `BUZZ?` filtering.
- `check.py` (zero imports from `score.py`): independent recomputation of `d_v_pre`/`d_v_post`/`d_braking` for both splits and pooled tag-FE continuous OLS `(beta_b, beta_p)` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 foraging kinematics only; zero listener claim).
