# Frozen Plan · Decomposing T-2960 Ascent Transit Click Pauses Using `S2648R` and `sw17_196a` Buzz Labels

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/transit-pause-buzz-decomp`
**Stage:** Stage 3 (within-dive transit acoustic mechanism test; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** [T-2960](../../theories/current/s429c-ascent-descent-pause-asymmetry.md) (`#2960`, corrected 2026-12-25) reported that during strict transit (`z <= 0.75 * max_dive_z`), sperm whales spend **`+7.56 pp`** more transit time in click pauses (`> 2.50 s`) on ascent (`21.19%`) than descent (`13.63%`) across `105` listed `S429C` tags (Norway `9` tags `+0.1131`, `7/9` pos; Azores `28` tags `+0.0984`, `23/28` pos). T-2960 explicitly asked for its next test: *"Pair with raw audio/buzz labels (`S299R`/`S744A`) to separate true silent ascents from feeding-buzz pauses during ascent transit."*
- **Shared encounters:** Reuses `S429C` Norwegian tags paired with the independent human acoustic audit `S2648R` (Burslem, Miller & Isojunno, OSF `g698z`, CC BY 4.0) plus the out-of-archive Azores tag `sw17_196a` (`S744A`, Tønnesen et al. 2020, Dryad/Zenodo CC0 1.0). All encounters were previously analyzed for other questions; this four-way gap decomposition is new.
- **What distinguishes the competing explanations:**
  - If ascending whales genuinely perform **silent glides** (`TRUE_SILENT_GLIDES`), `PURE_SILENT` pauses should carry `>= 50%` of the ascent excess and remain clearly positive under pre-sonar, `> 5.0 s`, and `tol = 0.0 s` guards.
  - If the excess comes from **omitted feeding buzzes or `S429C` click-detector omissions** (`BUZZ_OR_ARTIFACT_DRIVEN`), `BUZZ + RC_OMISSION` should carry `>= 50%` of the excess while `PURE_SILENT` collapses.
  - If **slow clicks/codas** (`SC_CODA`) or multiple mechanisms share the excess, the four-way additive decomposition quantifies each share exactly.

## Blinded inventory and exclusions (inspected before freezing; zero outcomes seen)

- `S2648R` `Pipeline/experiment_clean.RData` v1 (`320,502,077` bytes, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`, read purely via primitive XDR vectors — no R code executed).
- `S429C` `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- `S744A` `sw17_196a_data.mat` (SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`): `20 / 27` qualifying dives, `108` `buzz_start`/`buzz_end` intervals.
- **Overlapping Norwegian tags (`S429C` ∩ `S2648R`):** `40 / 44` tags.
  - Excluded **`sw19_243a`**: known duplicate of `sw19_241a` (`T-2964`, `#2964`).
  - Excluded **`sw05_199a`**: clock misaligned (`RC`-start vs nearest `S429C` click median `19,436.768 s`, only `19.5% <= 1.0 s`).
  - **Primary cohort: `38` aligned Norwegian tags** (all have `RC`-start `<= 1.0 s` agreement between `67.6%` and `100.0%`, median `0.003–0.115 s`).

## Whole method (fixed before scoring)

### 1. Dive segmentation and transit masks (exact corrected `T-2960` rule)

1. For each tag in `clall.txt`, keep finite `(sss, z)` sorted by ascending `sss` (`mergesort`).
2. Split into dives at raw-click gaps `> 600.0 s`; retain dives with `max_dive_z >= 200.0 m`.
3. Let `i_max` be the first index achieving `max_dive_z`, splitting descent (`0..i_max`) and ascent (`i_max..n-1`).
4. Set `hi_z = 0.75 * max_dive_z`. Transit click masks: `md = (z_d <= hi_z)`, `ma = (z_a <= hi_z)`.
5. Use only **consecutive-click intervals in the full dive record whose endpoints both lie inside the transit band**: `vd = md[:-1] & md[1:]`, `va = ma[:-1] & ma[1:]`.
6. Require `sum(md) >= 20`, `sum(ma) >= 20`, `span_d = sum(dtd[vd]) >= 60.0 s`, `span_a = sum(dta[va]) >= 60.0 s`.
7. Pause threshold: `pause_thr = 2.50 s` (primary); `5.00 s` (`G2`).

### 2. Four-way mutually exclusive gap classification (`S2648R`)

For each tag's `S2648R` rows with finite `start = sfromtot`, define interval `[start, start + dur]` where `dur` is `duration` if finite and `> 0`, else `0.0` (point mark). For `RC` intervals require finite `duration > 0`. Merge overlapping `RC` intervals into disjoint sorted spans.

For every qualifying pause gap `[t_k, t_{k+1}]` with `t_{k+1} - t_k > pause_thr`, assign **exactly one** category in priority order (using `tol = 1.0 s` primary, `tol = 0.0 s` guard `G4`):

1. **`BUZZ`:** overlaps any `BUZZ` or `BUZZ?` interval expanded by `±tol` (`end + tol >= t_k` and `start - tol <= t_{k+1}`).
2. **`SC_CODA`:** not `BUZZ`, and overlaps any `SC` or `CODA` interval expanded by `±tol`.
3. **`RC_OMISSION`:** not `BUZZ`/`SC_CODA`, and the merged union of valid `RC` intervals covers **`>= 50%`** of `(t_{k+1} - t_k)`.
4. **`PURE_SILENT`:** all remaining pause gaps `> pause_thr`.

On each leg (`desc`, `asc`), compute `pf_cat = sum(dt for qualifying pause gaps in cat) / span`. This obeys the exact additive identity:
`pf_total = pf_buzz + pf_sc_coda + pf_rc_omit + pf_pure_silent`,
and within each dive `d_cat = pf_cat_asc - pf_cat_desc` satisfies `d_total = d_buzz + d_sc_coda + d_rc_omit + d_pure_silent`.

Also report:
- `d_no_buzz = d_total - d_buzz`
- `d_no_buzz_adj`: pause fraction after deleting `BUZZ` gaps from both numerator and denominator span (skipping a dive if remaining span `< 30.0 s` on either leg).

### 3. Inference and clustering (seed `20261225`)

- Average `d_cat` across qualifying dives within each tag, then take the equal-tag mean across the `38` primary tags.
- Two-sided sign-flip `p` (exact `2^N` if `N <= 16`, else `10,000` MC flips) and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
- **Date-clustered sensitivity:** group tags sharing a deployment date prefix `swYY_DDD` (e.g., `sw05_199b/c`, `sw17_182a/b`, `sw17_186a/b`, `sw19_241a/b`, `sw19_253b/c`, `sw19_255b/c`, `sw19_259a/b`), average per date, and report `d_date`, sign-flip `p_date`, and bootstrap CI.

### 4. Guards (no primary vote)

- **`G1` (pre-first-`SON` dives only):** retain only dives with `dive_end < min(SON start)` (all dives if tag has `0` `SON` rows).
- **`G2` (`> 5.00 s` pauses):** replace `pause_thr = 2.50` with `5.00`.
- **`G3` (depth-matched mid-water transit):** `200.0 <= z <= 0.75 * max_dive_z`, `max_dive_z >= 350.0 m`, `>= 15` clicks and `>= 40.0 s` span per leg.
- **`G4` (strict `tol = 0.0 s`):** exact gap overlap without padding.
- **`G5` (out-of-archive Azores `sw17_196a`, `S744A`, CC0 1.0):** `CLreg`/`CLreg_depth` dives using `buzz_start`/`buzz_end` (`tol = 1.0 s`) for two-way `BUZZ` vs non-`BUZZ` decomposition (`SC`/`CODA`/`RC` unavailable).

## Frozen decision rules (primary: 38 aligned Norwegian tags, `> 2.50 s`, `tol = 1.0 s`)

- **`NO_BASELINE_ASYMMETRY`:** `p_total > 0.05` OR `|d_total| < 0.02`.
- **`TRUE_SILENT_GLIDES`:** `d_total >= 0.02`, `p_total <= 0.01`, `d_pure_silent >= 0.50 * d_total`, `p_pure_silent <= 0.01`, AND `d_pure_silent > 0` with `p_pure_silent <= 0.05` in `G1`, `G2`, and `G4`.
- **`BUZZ_OR_ARTIFACT_DRIVEN`:** `d_total >= 0.02`, `p_total <= 0.01`, `(d_buzz + d_rc_omit) >= 0.50 * d_total`, AND (`p_pure_silent > 0.05` OR `d_pure_silent < 0.25 * d_total`).
- **`MIXED_MECHANISM`:** `d_total >= 0.02`, `p_total <= 0.01`, and neither pure-silent nor buzz/artifact-driven holds.
- **`INCONCLUSIVE`:** otherwise.

## Verification and limits

- Unit tests (`test_score.py`): exact additive identity, double boundary-crossing zero-pause test, planted pure-buzz vs pure-silent ascent, merged overlapping `RC` union coverage.
- Independent checker (`check.py`, zero imports from `score.py`): verifies `n_tags`, `n_dives`, `d_total`, `d_buzz`, `d_sc_coda`, `d_rc_omit`, `d_pure_silent`, and `G1` means to `< 1e-9`.
- **No discovery or progress-bar change expected** unless a clear correction arises (Stage 3 mechanism check on reused Norwegian/Azores tags, zero listener claim).
