# Frozen Plan · Within-Buzz Vertical Speed, Tortuosity & Source-Level Profiles in Northern Norway Males (`S101B × S243C`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-within-buzz-profile`
**Stage:** Stage 3 (within-whale acoustic-kinematic structure; zero listener claim; derived summaries only)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:**
  - [`research/s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics) (`bd5f728003`, `RAMP_UP_APPROACH_TRANSFERRED`): Dominica `S590Z` (`DSWP` `3,452`b / `20`ind, `CETI 2024` `226`b / `9`u) showed `ramp_up` predicts faster `vertical_speed` and `post_ramp` predicts slower `vertical_speed` (`diff = −0.1716 / −0.3502 m/s, p < 0.001`) plus higher rolling (`+3.120°/s`).
  - [`research/azores-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-buzz-phase-transfer) (`56d06404ec`, `TRANSFERRED_TO_AZORES`): Azores male `sw17_196a` (`102`b / `20`d) replicated both `vertical_speed` (`−0.1283 m/s, p = 0.002`) and `log_pause` 3-phase reversal (`−0.5293, p = 0.039`).
  - [`research/norway-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/norway-buzz-phase-transfer) (`16e2c14e33`): across `28` Northern Norway male tags (`S101B btab.csv × S243C C_table_*.mat`, `3,688` buzzes), maneuvering surged massively in `post_ramp` (`odba_rms +0.2838`, `pitch_var +0.0353`, `head_var +0.1071`, all `p < 0.001`), while signed `|vspeed_mean|` yielded `SAME_SIGN_UNDERPOWERED` (`−0.0310 [−0.0914, +0.0185], p = 0.225`; `pre-SON −0.0768, p = 0.018`).
- **Key rival resolved here:** `btab.csv` `vspeed_mean` is a **signed** mean across the entire buzz, so vertical reversals *inside* long Norwegian buzzes (median `11.85 s`) can cancel out! Joining `0.5 s` bins from **`IsojunnoMiller_2018_ltab.csv`** (`S101B`) lets us (1) measure **unsigned instantaneous `mean(|Δz|/Δt)`** and **vertical tortuosity** across buzzes, and (2) compare **`ramp_up` vs `plateau` vs `terminal` *within the exact same buzz*** — eliminating across-buzz confounding entirely — for both vertical speed and click source level (`ltab` `ppeak.max`, `sel`, and unclipped `C_table` `ppeak`).
- **Shared encounters & license boundary:** **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`IsojunnoMiller_2018_btab.csv`, `IsojunnoMiller_2018_ltab.csv`), **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`28` `C_table_*.mat` files), and **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)** (`first_son` timestamps only for `G1`, primitive XDR vectors only). No R objects loaded; derived summaries only, zero raw rows redistributed. Zero listener claim.

## Blinded inventory and SHA-256 checksums (zero outcome correlations seen)

- `Data_Sheet_1.ZIP` (`S101B`): SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
- `data_sheet_2.zip` (`S243C`, `12` tags): SHA-256 `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476`.
- `data_sheet_3.zip` (`S243C`, `16` tags): SHA-256 `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`.
- `S2648R` v1 `experiment_clean.RData`: SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
- **Blinded alignment:** `IsojunnoMiller_2018_ltab.csv` contains `103,294` total rows (`103,241` valid across `28/28` tags). **`3,147 / 3,715` `btab` buzzes** hold `>= 3` `ltab` bins inside `[sfromtot - 0.01, sfromtot + duration + 0.01]` (median `25` bins/buzz, IQR `[15, 37]`, max `392`).

## Whole method (fixed before scoring)

### 1. Click-rate 3-phase segmentation (identical to Iterations 45–46)

For each `btab` buzz `[t0, t0 + duration + 0.01]` (`#150` `+0.01 s` end offset):
1. Extract finite `sfromtot` clicks from `C_table_<tag>.mat` inside `[t0, t1]`, keep strictly increasing (`ici > 0`), require `len(ici) >= 5`.
2. Vectorized centered `5-ICI` median rate (`sliding_window_view` interior, exact edge medians for `0, 1, n-2, n-1`), `thr = 0.75 * percentile(rate, 90)`, `hi = flatnonzero(rate >= thr)`.
3. Boundaries: `ps = t_mid[hi[0]]`, `pe = t_mid[hi[-1]]`, `ramp = ps - cl[0]`, `plat = pe - ps`, `term = cl[-1] - pe`, `post_ramp = cl[-1] - ps`.
4. Phase assignment for timestamp `m`: `ramp_up` if `m < ps`, `plateau` if `ps <= m <= pe`, `terminal` if `m > pe`.

### 2. Part 1 · Signed-cancellation resolution (across-buzz tag-FE OLS, `2,000` tag-cluster bootstraps, seed `20261226`)

For each buzz with `>= 3` sorted `ltab` bins inside `[t0 - 0.01, t1]`, compute consecutive intervals with `0.1 <= Δt <= 2.0 s` (`Δt = t[i+1] - t[i]`, `Δz = depth[i+1] - depth[i]`; require `>= 2` valid intervals):
- `mean_abs_vz = mean(|Δz| / Δt)` (m/s).
- `v_tortuosity = 1.0 - |depth[-1] - depth[0]| / sum(|Δz|)` when `sum(|Δz|) > 0` (else `None`).
- Fit `y ~ α_tag + z_log_ramp + z_log_post_ramp + z_depth + z_log_pause` (`diff = post_ramp − ramp`, requiring `ramp > 0`, `post_ramp > 0`, finite `pausedurl >= 0`, `depth_mean`):
  - **Test 1A:** `mean_abs_vz` (expect `diff < 0` if signed cancellation attenuated Iteration 46's `|vspeed_mean|`).
  - **Test 1B:** `v_tortuosity` (expect `diff > 0` if prolonged `post_ramp` drives vertical reversals).

### 3. Part 2 · Within-buzz paired phase-by-phase kinematics & source levels

- Assign each valid `ltab` interval midpoint `0.5 * (t[i] + t[i+1])` to `ramp_up`, `plateau`, or `terminal` for `|Δz|/Δt`.
- Assign each `ltab` bin midpoint `t[i] + 0.5 * dur_b[i]` to `ramp_up`, `plateau`, or `terminal` for `ppeak.max` and `sel`.
- Assign each unclipped `C_table` click (`clipped == 0`, finite `ppeak`) inside `[t0, t1]` to `ramp_up`, `plateau`, or `terminal` and take per-phase median `ppeak`.
- Within each buzz holding `>= 1` observation in both compared phases, compute:
  - **`delta_vz_plat_minus_ramp`** (primary Part 2 metric) and `delta_vz_term_minus_plat`.
  - `delta_ppeak_ltab_plat_minus_ramp`, `delta_ppeak_ltab_term_minus_plat`, `delta_sel_plat_minus_ramp`, `delta_sel_term_minus_plat`.
  - `delta_ppeak_unclip_plat_minus_ramp` and `delta_ppeak_unclip_term_minus_plat`.
- Average within each tag, then take equal-tag mean across qualifying tags (`2,000` tag-bootstrap 95% CI, `10,000` MC sign flips / exact `2^N` when `N <= 16`, plus date-clustered `tg[:8]`).

### 4. Guards (no primary vote)

- **`G1`:** strictly `pre-SON` undisturbed subset (`t1 < first_son` from `S2648R`).
- **`G2`:** `filtBool1 == TRUE` and breakdown by `buzztype` (`shallow-sparse`, `mid-active`, `deep`, `deep-descent`).
- **`G3`:** downstream `log1p(pausedurl)` tag-FE OLS adding `z(delta_vz_plat_minus_ramp)` and `z(delta_ppeak_unclip_plat_minus_ramp)` alongside `z_log_ramp`, `z_log_plat`, `z_log_term`, and `z_depth`.
- **`G4`:** leave-one-tag-out range + `0.65` / `0.85` click-rate cutoffs + `date` (`tg[:8]`) clustering on Part 1A.

## Frozen verdict rules

- **`VERDICT_CANCELLATION`:**
  - **`CANCELLATION_CONFIRMED`:** Test 1A `diff < 0` (95% CI `< 0`, `boot_p < 0.05`) AND Test 1B `v_tortuosity` `diff > 0` (95% CI `> 0`).
  - **`SPEED_REVERSAL_CONFIRMED_NO_TORTUOSITY`:** Test 1A passes without Test 1B.
  - **`NOT_CONFIRMED`:** otherwise.
- **`VERDICT_WITHIN_BUZZ`:**
  - **`WITHIN_BUZZ_BRAKING_CONFIRMED`:** `delta_vz_plat_minus_ramp < 0`, `p_tag <= 0.01`, `p_date <= 0.05`.
  - **`WITHIN_BUZZ_ACCEL_CONFIRMED`:** `delta_vz_plat_minus_ramp > 0`, `p_tag <= 0.01`, `p_date <= 0.05`.
  - **`MIXED_OR_FLAT`:** otherwise.

## Verification and limits

- `test_score.py`: 4 synthetic unit tests covering (1) `mean_abs_vz` vs `v_tortuosity` cancellation, (2) within-buzz phase assignment, (3) unclipped `ppeak` filtering, and (4) verdict logic.
- `check.py` (zero imports from `score.py`): independent recomputation of Test 1A `diff`, Test 1B `diff`, Part 2 `delta_vz_plat_minus_ramp`, and unclipped `delta_ppeak_unclip_plat_minus_ramp` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 within-whale structure; zero listener claim; derived summaries only).
