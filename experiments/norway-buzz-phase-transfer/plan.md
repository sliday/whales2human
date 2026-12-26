# Frozen Plan · Three-Ocean Transfer: Do Northern Norway Male Buzz Phases (`ramp_up` vs `plateau` vs `terminal`) Match Dominica `S590Z` & Azores `sw17_196a`?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-buzz-phase-transfer`
**Stage:** Stage 3 (independent 3rd ocean-basin, multi-male within-whale transfer; zero listener claim)
**Status:** Frozen before any kinematic or pause outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - Our sibling branch [`research/s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics) (`bd5f728003`, `RAMP_UP_APPROACH_TRANSFERRED`) showed in Dominica **`S590Z`** (`DSWP 2014–2018` `3,452`b / `20` ind + `CETI 2024` `226`b / `9` units, social units) that **`ramp_up`** predicts faster swimming (`vertical_speed` `diff = −0.1716 / −0.3502 m/s`, `p < 0.001`), **`post_ramp`** drives rolling (`+3.120°/s`), and DSWP **`plateau` (+0.0646)** vs **`terminal` (−0.1421)** reverse sign predicting downstream `log1p(post_buzz_pause_s)`.
  - Our sibling branch [`research/azores-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-buzz-phase-transfer) (`56d06404ec`, `TRANSFERRED_TO_AZORES`) replicated both with zero tuning in North Atlantic Azores male **`sw17_196a`** (`102`b / `20` multi-buzz dives): `vertical_speed` **`diff = −0.1283 m/s [−0.2713, −0.0317] (p = 0.002)`** and 3-phase `log_pause` **`diff (term − plat) = −0.5293 [−0.9003, −0.0167] (p = 0.039)`**.
- **Independent target ocean basin & cohort:** **[S101B](../../SOURCES.md#s101b-buzz-tables) + [S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (Isojunno & Miller 2018, *Frontiers in Ecology and Evolution*, `28` Northern Norway male tags, `3,715` buzzes). Derived summaries only; no raw rows redistributed. Zero listener claim.
- **Distinguishing predictions (exact zero-tuning `5-ICI` / `75% p90` click-rate segmentation carried verbatim from Iteration 45):**
  - **Test 1 (primary verdict — `abs_vspeed = |vspeed_mean|`):** **`diff = β(z_log_post_ramp) − β(z_log_ramp) < 0`**.
  - **Test 2 (secondary maneuvering proxies — `odba_rms`, `pitch_var`, `head_var`):** test whether `post_ramp` exceeds `ramp_up` (mirroring Dominica roll `+3.120°/s`).
  - **Test 3 (secondary 3-phase downstream pause — `log_pause = log1p(pausedurl)`):** **`β(z_log_plat) > 0`**, **`β(z_log_term) < 0`**, **`diff_term_minus_plat < 0`**.

## Blinded inventory and SHA-256 checksums (zero kinematic/pause outcomes seen)

- `Data_Sheet_1.ZIP` (`S101B`, using `IsojunnoMiller_2018_btab.csv` only; no `.Rd` loaded): SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
- `data_sheet_2.zip` (`S243C`, `12` `C_table_*.mat` files): SHA-256 `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476`.
- `data_sheet_3.zip` (`S243C`, `16` `C_table_*.mat` files): SHA-256 `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`.
- `S2648R` v1 `experiment_clean.RData` (used only for `first_son` timestamps in `G2` undisturbed guard; primitive XDR vectors only, no R code run): SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
- **Blinded counts:** `103,294` total `btab.csv` rows (`99,579` blank `NA` padding rows); **`3,715` buzz rows across `28/28` matched `C_table` tags** (`filtBool1 == TRUE`: `1,891`, `FALSE`: `1,824`).
  - `3,694` segmented cleanly (`99.4%`); `3,688` complete rows (`odba_rms`, `vspeed_mean`, `pitch_var`, `head_var`, `depth_mean`, `pausedurl`); `2,592` strictly `pre-SON`.
  - `buzztype`: `shallow-sparse` (`1,061`), `deep` (`1,046`), `mid-active` (`768`), `deep-descent` (`275`), `NA` (`565`).
  - Blinded phase durations (`5-ICI` centered median, `75%` of `p90` click rate, `#150` `+0.01 s` end offset): `dur` med `11.85 s`, **`ramp` med `1.68 s`** (IQR `[0.80, 3.62]`), `plat` med `6.87 s`, `term` med `1.31 s`. Near-zero (`<= 0.05 s`): `ramp=206`, `plat=0`, `term=94`. **`corr(ramp, post_ramp) = 0.108`**, **`corr(plat, term) = 0.246`**.

## Whole method (fixed before scoring)

### 1. Click-rate 3-phase segmentation (identical to Iteration 45)

For each `btab` buzz `[t0, t0 + duration + 0.01]` (`#150` 10 ms end offset):
1. Extract finite `sfromtot` clicks from `C_table_<tag>.mat` inside `[t0, t1]` (`np.searchsorted`). Keep strictly increasing clicks (`ici > 0`); require `len(ici) >= 5`.
2. Centered 5-ICI median rate: `rate[i] = 1.0 / median(ici[max(0, i-2) : min(len(ici), i+3)])` at `t_mid[i] = 0.5 * (cl[i] + cl[i+1])`.
3. `thr = 0.75 * percentile(rate, 90)`; `hi = flatnonzero(rate >= thr)`.
4. `ramp = t_mid[hi[0]] - cl[0]`, `plat = t_mid[hi[-1]] - t_mid[hi[0]]`, `term = cl[-1] - t_mid[hi[-1]]`, `post_ramp = cl[-1] - t_mid[hi[0]]`.
5. Primary models require finite outcomes/controls and strictly positive logged durations (`ramp > 0`, `post_ramp > 0`, `pausedurl >= 0` for 2-phase; plus `plat > 0`, `term > 0` for 3-phase). Report exact dropped counts.

### 2. Primary tag-fixed-effects OLS (exact sufficient-statistic tag-cluster bootstrap, `2,000` resamples, seed `20261226`)

Standardize `log_ramp`, `log_post_ramp`, `log_plat`, `log_term`, `depth_mean`, and `log_pause = log1p(pausedurl)` (`ddof = 0`) within the active sample:
- **Test 1 (primary):** `abs_vspeed ~ α_tag + z_log_ramp + z_log_post_ramp + z_depth + z_log_pause` (`diff = post_ramp − ramp`).
- **Test 2 (secondary):** same 2-phase FE model on **`odba_rms`**, **`pitch_var`**, **`head_var`**.
- **Test 3 (secondary 3-phase):** `log_pause ~ α_tag + z_log_ramp + z_log_plat + z_log_term + z_depth` (`diff_term_minus_plat = term − plat`). Also report 3-phase FE on `abs_vspeed`, `odba_rms`, `pitch_var`, `head_var`.

### 3. Guards (no primary vote)

- **`G1` (`filtBool1 == TRUE` & `buzztype`):** rerun Tests 1 & 3 on Isojunno & Miller's coarse-filtered subset (`filtBool1 == TRUE`) and within each `buzztype` (`shallow-sparse`, `mid-active`, `deep`, `deep-descent`).
- **`G2` (strictly `pre-SON` undisturbed):** rerun Tests 1–3 on buzzes ending strictly before each tag's `first_son` from `S2648R`.
- **`G3` (click-rate cutoff sensitivity):** rerun Tests 1 & 3 at `0.65` and `0.85` of `p90` click rate.
- **`G4` (date-clustered & leave-one-tag-out):** cluster bootstrap by deployment date `tg[:8]` and compute LOTO min/max range on Test 1 `diff` and Test 3 `diff_term_minus_plat`.
- **`G5` (unadjusted & `log1p` zero-edge sensitivity):** (a) drop `z_depth` and `z_log_pause`; (b) use `log1p(ramp)`, `log1p(post_ramp)`, `log1p(plat)`, `log1p(term)` so zero-length edge rows are retained instead of dropped!

## Frozen verdict rules

- **Primary (`Test 1` `abs_vspeed` `diff = post_ramp − ramp`, tag-FE):**
  - **`TRANSFERRED_TO_NORWAY`:** `diff < 0` AND 95% tag-cluster CI `< 0` (`boot_p < 0.05`).
  - **`SAME_SIGN_UNDERPOWERED`:** `diff < 0` AND 95% CI includes `0`.
  - **`NOT_TRANSFERRED`:** `diff >= 0`.
- **Secondary (`Test 3` `log_pause` `diff_term_minus_plat = term − plat`):** explicitly reported as `PAUSED_REPLICATED` (`plat > 0`, `term < 0`, `diff < 0` with 95% CI `< 0`) vs `PAUSED_NOT_REPLICATED`.

## Verification and limits

- `test_score.py`: unit tests verifying (1) `5-ICI` / `75% p90` segmentation identity, (2) exact tag-FE recovery with sufficient-statistic cluster bootstrap, (3) `log1p` edge-retention handling, and (4) verdict logic.
- `check.py` (zero imports from `score.py`): independent recomputation of Test 1 `diff`, Test 2 (`odba_rms`) `diff`, and Test 3 `diff_term_minus_plat` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 within-whale structure; zero listener claim; derived summaries only).
