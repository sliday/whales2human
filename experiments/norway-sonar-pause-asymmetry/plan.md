# Frozen Plan · Does Sonar Exposure (`SON`) Create or Amplify Norway's Ascent Transit-Pause Asymmetry (`S2648R` × `S429C`)?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-sonar-pause-asymmetry`
**Stage:** Stage 3 (within-whale acoustic disturbance control; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - [T-2960](../../theories/current/s429c-ascent-descent-pause-asymmetry.md) (`#2960`) and [T-2960 follow-up · `transit-dive-boundaries`](../../theories/current/transit-dive-boundaries.md) (`#3146`, merged on `origin/main`) found Norway has the largest ascent-minus-descent click-pause excess (`> 2.50 s`): `+18.03 pp` on `237` ten-minute segments and `+20.64 pp` on `437` archive dives (`32` tags, `23` dates).
  - Our sibling branch [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) (`d0ea43e86`) showed `98.9%` of the Norwegian ascent pause excess (`+17.93` of `+18.12 pp`, `38` tags) is pure silence, and `G1` pre-`SON` remained `+15.30 pp` (`p = 0.0003`) — **without running a within-tag paired `post-SON − pre-SON` contrast** or checking whether sonar exposure shifts `pf_asc`, `pf_desc`, `PURE_SILENT`, `BUZZ`, or `SC`/`CODA`.
  - Related concern: [T-2977](../../theories/current/no-catch-no-stay.md) flagged that post-sonar dives can confound behavioral inferences on Norwegian 3S deployments.
- **Shared encounters:** Reuses **`S2648R` v1** (`experiment_clean.RData`, OSF `g698z`, CC BY 4.0; primitive XDR vectors only, no R code run) paired with **`S429C`** `clall.txt` (`38` aligned Norwegian tags, excl. duplicate `sw19_243a` per `T-2964` and clock-shifted `sw05_199a`). Zero listener claim.
- **Distinguishing predictions (`post-SON − pre-SON` paired within the exact same `20` tags!):**
  - **`SONAR_AMPLIFIES_ASYMMETRY`:** `delta_d = d_total(post-SON) − d_total(pre-SON) >= +0.05` (`+5 pp`, `p_tag <= 0.01`, `date p <= 0.05`).
  - **`SONAR_REDUCES_ASYMMETRY`:** `delta_d <= −0.05` (`−5 pp`, `p_tag <= 0.01`, `date p <= 0.05`).
  - **`BASELINE_INVARIANT`:** `|delta_d| < 0.05` OR `p_tag > 0.05`, AND undisturbed `pre-SON` `d_total >= +0.10` (`p_tag <= 0.01`) — demonstrating Norway's ascent silent-glide excess is a **natural undisturbed baseline**, not a sonar artifact!

## Blinded inventory and SHA-256 checksums (zero pause or sonar outcomes seen)

- `S429C` `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- `S2648R` v1 `experiment_clean.RData`: SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
- Blinded split of qualifying dives (both legs `>= 20` transit clicks, valid span `>= 60.0 s`, `max_z >= 200 m`):
  - **`tags_with_pre`:** `28` tags (`99` dives with `td[0] < first_son`, incl. `10` never-exposed tags with `62` dives? Wait: exact script counts `10` `no_SON` tags with `62` dives separately from the `28` sonar-exposed tags!).
  - **`paired_both` (primary):** **`20` tags** holding BOTH `pre-SON` and `post-SON` qualifying dives (`125` post-`SON` dives). Exact non-straddling count (`td[-1] < first_son` vs `td[0] >= first_son`) reported at runtime.

## Whole method (fixed before scoring)

### 1. Dive segmentation and transit pause fraction (exact `T-2960` / `d0ea43e86` rule)

1. Sort finite `(sss, z)` by ascending `sss` (`mergesort`), split at raw-click gaps `> 600.0 s`, retain `max_dive_z >= 200.0 m`, `i_max = argmax(z)`, `hi_z = 0.75 * max_dive_z`.
2. For descent (`0..i_max`) and ascent (`i_max..n-1`): `m = (z <= hi_z)`, `v = m[:-1] & m[1:]`, require `>= 20` clicks and valid interval span `>= 60.0 s` on **both** legs of the dive.
3. Pause fraction per leg: `pf = sum(dt[v & (dt > 2.50)]) / sum(dt[v])`. Asymmetry per dive: **`d_total = pf_asc - pf_desc`**.
4. Decompose each pause interval `[t_k, t_{k+1}]` (`dt > 2.50 s`, `tol = 1.0 s`) into `buzz`, `sc_coda`, `rc_omit` (`>= 50%` overlap), or `pure_silent` (exact `d0ea43e86` classifier, priority `buzz > sc_coda > rc_omit > pure_silent`). Define `d_cat = pf_cat_asc - pf_cat_desc` so `sum(d_cat) == d_total`.

### 2. Primary contrast (paired within-tag `post-SON − pre-SON`)

Let `first_son` be the earliest `SON` timestamp for a tag (`+inf` if none).
- **`pre` dives:** `td[-1] < first_son` (strictly completed **before** any `SON` exposure — zero straddling dives!).
- **`post` dives:** `td[0] >= first_son` (strictly started **at or after** the first `SON` event).
- **`straddle` dives** (`td[0] < first_son <= td[-1]`): excluded from primary paired test and counted explicitly!

For each tag holding `>= 1` `pre` dive AND `>= 1` `post` dive:
- **`delta_d_total = mean_post(d_total) - mean_pre(d_total)`** (primary)
- **`delta_pf_asc = mean_post(pf_asc) - mean_pre(pf_asc)`**
- **`delta_pf_desc = mean_post(pf_desc) - mean_pre(pf_desc)`**
- **`delta_d_pure_silent`, `delta_d_buzz`, `delta_d_sc_coda`, `delta_d_rc_omit`** (exact 4-way additive decomposition of `delta_d_total`!)

### 3. Guards (no primary vote)

- **`G1` (unpaired `no-SON` tags vs all `pre-SON` dives vs all `post-SON` dives):** compare `d_total`, `pf_asc`, `pf_desc` on the `10` never-exposed tags (`first_son == +inf`) against `pre-SON` dives on exposed tags (controls for any selection bias between sonar and non-sonar deployments!).
- **`G2` (acute `0–6 h` post-`SON` vs `> 6 h` post-`SON`):** checks whether an immediate transient sonar effect is masked by pooling long post-exposure tails!
- **`G3` (include straddling dives assigned by `td[0] < first_son`):** sensitivity matching our earlier `d0ea43e86` `G1` convention.
- **`G4` (date-clustered):** average paired `delta_*` across tags sharing `tg[:8]`.

### 4. Inference (seed `20261226`)

Equal-tag means, two-sided sign-flip `p` (`10,000` MC flips, exact `2^N` when `N <= 16`), 95% bootstrap CI (`2,000` resamples, linear quantiles).

## Frozen decision rules (primary: paired non-straddling `post − pre` tags)

- **`SONAR_AMPLIFIES_ASYMMETRY`:** `delta_d_total >= +0.05` AND `p_tag <= 0.01` AND `date p <= 0.05`.
- **`SONAR_REDUCES_ASYMMETRY`:** `delta_d_total <= -0.05` AND `p_tag <= 0.01` AND `date p <= 0.05`.
- **`BASELINE_INVARIANT`:** (`|delta_d_total| < 0.05` OR `p_tag > 0.05`) AND `pre_d_total >= +0.10` (`p_tag <= 0.01`).
- **`MIXED_OR_INCONCLUSIVE`:** otherwise.

## Verification and limits

- `test_score.py`: verifies (1) strict non-straddling `pre`/`post`/`straddle` partition, (2) exact additive identity `sum(d_cat) == d_total` and `sum(delta_d_cat) == delta_d_total`, (3) acute `0–6 h` vs `> 6 h` `G2` windowing, and (4) `SON` tag exclusion (`sw19_243a`, `sw05_199a`).
- `check.py` (zero imports from `score.py`): independent recomputation of `pre_d_total`, `post_d_total`, `delta_d_total`, `delta_pf_asc`, `delta_pf_desc`, and `delta_d_pure_silent` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 acoustic-disturbance control only; zero listener claim).
