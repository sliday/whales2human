# Report: Iteration 07 (`vertical-shift`) — Overlapping companion codas do not predict a 10-second vertical movement response

## Executive Verdict

- **Primary target (`Y_dz`, signed 10 s depth displacement in meters):** **FAILED (retire prediction).**
  - Support floor met (`N = 293`: `cue=1: 83`, `cue=0: 210`, `4/7` mixed development dates with `>= 3` of each class).
  - Adding `overlap_entry` to the 11-feature causal baseline **worsened** equal-date LODO MSE from `0.982020` to `1.010052 m²` (`gain = -0.028032 m²`, `-2.85%`; full-fit `beta_cue = -0.058932 m`, negative in `5/7` folds — opposite of the directional descent hypothesis).
  - Delete-one-date jackknife range: `[-0.047047, -0.016099] m²` (negative for every omitted date).
  - Within-tag cyclic rotation control (1,000 draws): `p_rot = 0.8412` (`rot_mean = -0.012773`, `rot_p95 = +0.015176`).
  - Pre-cue 10 s depth-change placebo (`Y_dz_pre`): `gain = +0.030297 m²` (`+0.34%`, `beta_cue = +0.394860 m`), exceeding the negative post-cue gain and supporting the shared-behavioral-state / dive-phase competing explanation.
  - Held-out later dates (`N = 65`, `cue=1: 19`, `cue=0: 46`, `6` mixed dates, transfer floor met): `base = 2.626655`, `cue = 2.624844`, `gain = +0.001811 m²` (`+0.07%`, essentially zero).
- **Secondary target (`Y_dv`, `ln(0.05 + |vspeed_post_10s - vspeed_pre_5s|)`):** **FAILED (retire prediction).**
  - Equal-date LODO MSE worsened from `0.221879` to `0.230091` (`gain = -0.008211`, `-3.70%`; full-fit `beta_cue = +0.013950`, split `4/7` positive vs `3/7` negative folds).
  - Delete-one-date jackknife range: `[-0.012191, -0.003112]`.
  - Within-tag cyclic rotation control (1,000 draws): `p_rot = 0.7343` (`rot_mean = -0.002485`, `rot_p95 = +0.016494`).
  - Pre-cue placebo (`Y_dv_pre`): `gain = -0.007416` (`-1.81%`), larger than the post-cue gain (`-0.008211`).
  - Held-out later dates: `base = 0.216254`, `cue = 0.217029`, `gain = -0.000775` (`-0.36%`).
- **Independent verification:** `score.py --selftest` passed all unit, zero-future-leakage, bordered-Schur exactness, planted-positive, and shared-state-null checks. The independent second implementation (`check.py`, zero shared imports, independent MAT v5 parser, `Decimal` timestamps, Cholesky `LL^T` solver) matched every sample/exclusion count identically and matched all MSE, gain, beta, jackknife, placebo, and transfer metrics within `< 5e-7`.

---

## Sample Construction, Exclusions, and Role Cross-Check

All 21 `S06` `.mat` files, `S19A` (`3,933` rows), and `S01` passed SHA-256 verification before reading; all 21 `S06` files passed radians orientation checks and accelerometer norm checks (`0.85 <= median(||A||) <= 1.15`). Cross-tag credit dispute screening flagged `102` double-`Focal=1` rows (`37` pairs on `2014-04-29:sw119a-sw119b`, `8` pairs on `2015-03-31:sw090a-sw090b`, `6` pairs on `2015-04-01:sw091a-sw091b`).

### Development Primary Tags (7 dates, causal 10.0 s spacing)

| Tag | Date | All | BlkF | Wearer | Short | Disputed | Cov | NoExch | Ambig | Spaced | Kept | Cue=1 | Cue=0 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sw106a` | 2014-04-16 | 105 | 0 | 50 | 0 | 0 | 25 | 14 | 1 | 6 | 4 | 2 | 2 |
| `sw114b` | 2014-04-24 | 50 | 0 | 28 | 0 | 0 | 0 | 13 | 0 | 9 | 6 | 2 | 4 |
| `sw119a` | 2014-04-29 | 95 | 0 | 59 | 0 | 37 | 0 | 14 | 0 | 4 | 4 | 2 | 2 |
| `sw061b` | 2015-03-02 | 1270 | 0 | 407 | 2 | 0 | 0 | 52 | 3 | 204 | 146 | 41 | 105 |
| `sw078a` | 2015-03-19 | 182 | 0 | 70 | 0 | 0 | 0 | 11 | 1 | 32 | 26 | 7 | 19 |
| `sw085a` | 2015-03-26 | 427 | 0 | 199 | 0 | 0 | 0 | 41 | 2 | 89 | 67 | 20 | 47 |
| `sw090a` | 2015-03-31 | 333 | 0 | 142 | 0 | 8 | 0 | 43 | 2 | 49 | 40 | 9 | 31 |
| **TOTAL** | | **2462** | **0** | **955** | **2** | **45** | **25** | **188** | **9** | **393** | **293** | **83** | **210** |

- **Support floor:** `4/7` mixed dates (`>= 3` each of `cue=1` and `cue=0`; floor `>= 4`), `83` `cue=1` (`>= 25`), `210` `cue=0` (`>= 25`) -> **PASS**.
- **`S01` vs `S19A` focal role check:** `293/293` dev anchors matched (`293` `S01_Whale=1`, `0` `S01_Whale!=1`); `83/83` dev `cue=1` companion entries matched (`83` `S01_Whale!=1`, `0` `S01_Whale==1`).
- **Raw descriptive summaries (dev primary):**
  - `cue=1` (`n = 83`): mean depth `52.0 m` (med `16.8 m`), mean `Y_dz = +0.284 m` (med `+0.184 m`), mean `|dv| = 0.076 m/s` (med `0.052 m/s`), mean `Y_dv = -2.2193`.
  - `cue=0` (`n = 210`): mean depth `45.2 m` (med `15.2 m`), mean `Y_dz = -0.165 m` (med `-0.110 m`), mean `|dv| = 0.082 m/s` (med `0.063 m/s`), mean `Y_dv = -2.1644`.

### Held-Out Later Primary Tags (7 dates, causal 10.0 s spacing)

| Tag | Date | All | BlkF | Wearer | Short | Disputed | Cov | NoExch | Ambig | Spaced | Kept | Cue=1 | Cue=0 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sw091b` | 2015-04-01 | 128 | 0 | 54 | 0 | 6 | 0 | 11 | 0 | 20 | 17 | 6 | 11 |
| `sw097a` | 2015-04-07 | 44 | 0 | 15 | 0 | 0 | 0 | 4 | 0 | 7 | 4 | 2 | 2 |
| `sw100b` | 2015-04-10 | 173 | 0 | 55 | 0 | 0 | 0 | 5 | 5 | 26 | 19 | 5 | 14 |
| `sw103a` | 2016-04-12 | 134 | 0 | 47 | 0 | 0 | 0 | 13 | 0 | 17 | 17 | 4 | 13 |
| `sw115b` | 2016-04-24 | 45 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 4 | 3 | 1 | 2 |
| `sw133b` | 2016-05-12 | 157 | 157 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `sw134a` | 2016-05-13 | 42 | 0 | 17 | 0 | 0 | 0 | 4 | 1 | 7 | 5 | 1 | 4 |
| **TOTAL** | | **723** | **157** | **195** | **0** | **6** | **0** | **37** | **6** | **81** | **65** | **19** | **46** |

- Later transfer floor: `6` dates with both classes (`>= 3`), `19` `cue=1` (`>= 15`) -> **MET**.

---

## Primary Target Results: `Y_dz` (Signed 10 s Depth Displacement, m)

### Development LODO CV (`lambda = 10.0`)

| Date | N | Cue=1 | Cue=0 | MSE_base | MSE_cue | Gain (m²) | Fold `beta_cue` (m) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 4 | 2 | 2 | 1.282670 | 1.331007 | -0.048337 | +0.08486 |
| 2014-04-24 | 6 | 2 | 4 | 0.385870 | 0.383854 | +0.002016 | -0.04281 |
| 2014-04-29 | 4 | 2 | 2 | 0.494124 | 0.561656 | -0.067532 | -0.19724 |
| 2015-03-02 | 146 | 41 | 105 | 2.364839 | 2.371904 | -0.007065 | -0.07449 |
| 2015-03-19 | 26 | 7 | 19 | 0.621682 | 0.664931 | -0.043249 | -0.16646 |
| 2015-03-26 | 67 | 20 | 47 | 0.444922 | 0.442925 | +0.001997 | -0.03280 |
| 2015-03-31 | 40 | 9 | 31 | 1.280030 | 1.314085 | -0.034055 | +0.09553 |
| **Equal-date mean** | **293** | **83** | **210** | **0.982020** | **1.010052** | **-0.028032 (-2.85%)** | **Full: -0.058932** |

- Equal-date MAE: `base = 0.775470 m`, `cue = 0.787584 m`, saving `-0.012114 m`.
- **Delete-one-date jackknife (`Y_dz`):**
  - Omit `2014-04-16`: `-0.016099` | Omit `2014-04-24`: `-0.046679` | Omit `2014-04-29`: `-0.021721` | Omit `2015-03-02`: `-0.047047` | Omit `2015-03-19`: `-0.018861` | Omit `2015-03-26`: `-0.042963` | Omit `2015-03-31`: `-0.026507`.
  - Range: `[-0.047047, -0.016099] m²`.
- **Within-tag cyclic rotation (1,000 draws):** Observed `-0.028032`, null mean `-0.012773`, 95th percentile `+0.015176`, one-sided `p_rot = 0.8412`.
- **Pre-cue placebo (`Y_dz_pre = depth(t_B1) - depth(t_B1 - 10.0)`):**
  - Equal-date MSE: `base = 9.013856`, `cue = 8.983559`, `gain = +0.030297 m²` (`+0.34%`), full-fit `beta_cue = +0.394860 m` (positive in `7/7` folds: `+0.094` to `+0.665 m`).
- **Held-out later dates (`Y_dz`, frozen 7-date dev model):**
  - `2015-04-01`: `+0.013591` (`n=17`), `2015-04-07`: `-0.041177` (`n=4`), `2015-04-10`: `+0.001528` (`n=19`), `2016-04-12`: `+0.028231` (`n=17`), `2016-04-24`: `+0.003930` (`n=3`), `2016-05-13`: `+0.004761` (`n=5`).
  - Equal-date MSE: `base = 2.626655`, `cue = 2.624844`, `gain = +0.001811 m²` (`+0.07%`).

### Gate Summary (`Y_dz`)

| Gate | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Support floor | `>=4` mixed dates (`>=3` each), `>=25` each class | `4/7` mixed, `83` cue=1, `210` cue=0 | **PASS** |
| Gate 1 (gain) | `gain >= +0.05 m²` and `rel >= +1.0%` | `-0.028032 m²` (`-2.85%`) | **FAIL** |
| Gate 2 (sign) | Consistent sign in `>=5/7` folds & full fit | `5/7` negative (`full = -0.058932`, opposite of descent) | **PASS (consistency only; negative sign)** |
| Gate 3 (jackknife) | `jk_min > 0` | `[-0.047047, -0.016099]` | **FAIL** |
| Gate 4 (rotation) | `p_rot < 0.05` (1,000 draws) | `p_rot = 0.8412` | **FAIL** |
| Gate 5a (placebo) | `placebo_gain < post_gain` | `+0.030297 > -0.028032` | **FAIL** |
| Gate 5b (later) | `later_gain > 0` (floor met) | `+0.001811` (`+0.07%`) | **PASS** |
| **Verdict (`Y_dz`)** | All gates required | Failed Gates 1, 3, 4, 5a | **FAILED (retire prediction)** |

---

## Secondary Target Results: `Y_dv` (`ln(0.05 + |vspeed_post_10s - vspeed_pre_5s|)`)

### Development LODO CV (`lambda = 10.0`)

| Date | N | Cue=1 | Cue=0 | MSE_base | MSE_cue | Gain | Fold `beta_cue` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 4 | 2 | 2 | 0.214696 | 0.234847 | -0.020151 | +0.08770 |
| 2014-04-24 | 6 | 2 | 4 | 0.238565 | 0.240326 | -0.001761 | -0.02551 |
| 2014-04-29 | 4 | 2 | 2 | 0.309285 | 0.329785 | -0.020500 | -0.08327 |
| 2015-03-02 | 146 | 41 | 105 | 0.311657 | 0.313221 | -0.001564 | +0.03785 |
| 2015-03-19 | 26 | 7 | 19 | 0.133991 | 0.135502 | -0.001511 | +0.03523 |
| 2015-03-26 | 67 | 20 | 47 | 0.150618 | 0.152352 | -0.001734 | -0.02088 |
| 2015-03-31 | 40 | 9 | 31 | 0.194342 | 0.204600 | -0.010259 | +0.07905 |
| **Equal-date mean** | **293** | **83** | **210** | **0.221879** | **0.230091** | **-0.008211 (-3.70%)** | **Full: +0.013950** |

- Equal-date MAE: `base = 0.382394`, `cue = 0.388106`, saving `-0.005712`.
- **Delete-one-date jackknife (`Y_dv`):**
  - Omit `2014-04-16`: `-0.004413` | Omit `2014-04-24`: `-0.010078` | Omit `2014-04-29`: `-0.003112` | Omit `2015-03-02`: `-0.012191` | Omit `2015-03-19`: `-0.010046` | Omit `2015-03-26`: `-0.010166` | Omit `2015-03-31`: `-0.010682`.
  - Range: `[-0.012191, -0.003112]`.
- **Within-tag cyclic rotation (1,000 draws):** Observed `-0.008211`, null mean `-0.002485`, 95th percentile `+0.016494`, one-sided `p_rot = 0.7343`.
- **Pre-cue placebo (`Y_dv_pre`):** Equal-date MSE `base = 0.408812`, `cue = 0.416228`, `gain = -0.007416` (`-1.81%`), full-fit `beta_cue = -0.009200`.
- **Held-out later dates (`Y_dv`, frozen 7-date dev model):**
  - `2015-04-01`: `-0.002374`, `2015-04-07`: `-0.002290`, `2015-04-10`: `+0.000434`, `2016-04-12`: `-0.001201`, `2016-04-24`: `-0.002603`, `2016-05-13`: `+0.003383`.
  - Equal-date MSE: `base = 0.216254`, `cue = 0.217029`, `gain = -0.000775` (`-0.36%`).

### Gate Summary (`Y_dv`)

| Gate | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Support floor | `>=4` mixed dates (`>=3` each), `>=25` each class | `4/7` mixed, `83` cue=1, `210` cue=0 | **PASS** |
| Gate 1 (gain) | `gain >= +0.005` and `rel >= +1.0%` | `-0.008211` (`-3.70%`) | **FAIL** |
| Gate 2 (sign) | Consistent sign in `>=5/7` folds & full fit | `4/7` positive, `3/7` negative (`full = +0.013950`) | **FAIL** |
| Gate 3 (jackknife) | `jk_min > 0` | `[-0.012191, -0.003112]` | **FAIL** |
| Gate 4 (rotation) | `p_rot < 0.05` (1,000 draws) | `p_rot = 0.7343` | **FAIL** |
| Gate 5a (placebo) | `placebo_gain < post_gain` | `-0.007416 > -0.008211` | **FAIL** |
| Gate 5b (later) | `later_gain > 0` (floor met) | `-0.000775` (`-0.36%`) | **FAIL** |
| **Verdict (`Y_dv`)** | All gates required | Failed Gates 1, 2, 3, 4, 5a, 5b | **FAILED (retire prediction)** |

---

## Planned Sensitivities

### `Y_dz` Sensitivities

| Sensitivity | Dates | N | Cue=1 | Cue=0 | MSE_base | MSE_cue | Gain | Rel % | Full `beta_cue` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1a. Alternate dev tags (`DEV_ALT`) | 7 | 245 | 76 | 169 | 2.67770 | 2.70443 | -0.02673 | -1.00% | +0.04780 |
| 1b. Alternate later tags (`LATER_ALT`) | 7 | 59 | 17 | 42 | 2.25977 | 2.26547 | -0.00570 | -0.25% | — |
| 2. Shallow-only (`depth <= 20 m`) | 6 | 183 | 46 | 137 | 1.96723 | 1.80758 | +0.15965 | +8.12% | +0.54566 |
| 3. Deep-only (`depth > 20 m`) | 5 | 110 | 37 | 73 | 2.33605 | 2.00311 | +0.33294 | +14.25% | -0.96150 |
| 4. IPI-verified (`\|dIPI\| >= 0.15 ms`) | 7 | 258 | 48 | 210 | 0.97826 | 1.00220 | -0.02394 | -2.45% | +0.05945 |
| 5. Unspaced dev anchors | 7 | 686 | 217 | 469 | 1.00109 | 1.01775 | -0.01666 | -1.66% | -0.28293 |
| 6a. Ridge `lambda = 1.0` | 7 | 293 | 83 | 210 | 0.97334 | 1.00397 | -0.03062 | -3.15% | -0.08012 |
| 6b. Ridge `lambda = 10.0` (primary) | 7 | 293 | 83 | 210 | 0.98202 | 1.01005 | -0.02803 | -2.85% | -0.05893 |
| 6c. Ridge `lambda = 50.0` | 7 | 293 | 83 | 210 | 1.44226 | 1.46808 | -0.02583 | -1.79% | +0.02479 |

### `Y_dv` Sensitivities

| Sensitivity | Dates | N | Cue=1 | Cue=0 | MSE_base | MSE_cue | Gain | Rel % | Full `beta_cue` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1a. Alternate dev tags (`DEV_ALT`) | 7 | 245 | 76 | 169 | 0.42559 | 0.44215 | -0.01656 | -3.89% | +0.07786 |
| 1b. Alternate later tags (`LATER_ALT`) | 7 | 59 | 17 | 42 | 0.24589 | 0.24674 | -0.00085 | -0.35% | — |
| 2. Shallow-only (`depth <= 20 m`) | 6 | 183 | 46 | 137 | 0.36163 | 0.36564 | -0.00402 | -1.11% | +0.06567 |
| 3. Deep-only (`depth > 20 m`) | 5 | 110 | 37 | 73 | 0.23298 | 0.23861 | -0.00563 | -2.42% | +0.01804 |
| 4. IPI-verified (`\|dIPI\| >= 0.15 ms`) | 7 | 258 | 48 | 210 | 0.19587 | 0.20213 | -0.00626 | -3.20% | +0.10629 |
| 5. Unspaced dev anchors | 7 | 686 | 217 | 469 | 0.21918 | 0.22278 | -0.00360 | -1.64% | -0.05006 |
| 6a. Ridge `lambda = 1.0` | 7 | 293 | 83 | 210 | 0.22245 | 0.23130 | -0.00886 | -3.98% | +0.00025 |
| 6b. Ridge `lambda = 10.0` (primary) | 7 | 293 | 83 | 210 | 0.22188 | 0.23009 | -0.00821 | -3.70% | +0.01395 |
| 6c. Ridge `lambda = 50.0` | 7 | 293 | 83 | 210 | 0.21813 | 0.22469 | -0.00656 | -3.01% | +0.01992 |

### Note on the Opposite-Sign Shallow/Deep `Y_dz` Sensitivities (Not Used to Rescue Verdict)

Although all full-sample sensitivities (`DEV_ALT`, `LATER_ALT`, IPI-verified, unspaced, and all three `lambda` values) confirm negative MSE gain for both `Y_dz` and `Y_dv`, the two planned depth-stratified sensitivities for `Y_dz` showed opposite-sign effects:
- **Shallow (`depth <= 20 m`, 6 dates, `n = 183`, `c1 = 46`):** positive `beta_cue` in `6/6` folds (`+0.41` to `+0.66 m`, full fit `+0.546 m` deeper), positive gain on `5/6` dates (`+0.15965 m²`, `+8.12%`). Note that `2014-04-24` has only `n = 1` (`c1 = 0`) and `2014-04-29` has `n = 4` (`c1 = 2`).
- **Deep (`depth > 20 m`, 5 dates, `n = 110`, `c1 = 37`):** negative `beta_cue` in `5/5` folds (`-0.44` to `-1.09 m`, full fit `-0.962 m` shallower), positive gain on `4/5` dates (`+0.33294 m²`, `+14.25%`). Note that `2014-04-16` has only `n = 4` (`c1 = 2`) and `2014-04-24` has `n = 5` (`c1 = 2`).

Per the exploratory protocol, **this post-hoc subgroup pattern does NOT rescue Iteration 07**. Neither depth stratum was subjected to planned rotation, pre-cue placebo, or transfer gates, both strata include very small dates (`n = 1` to `5`) that receive heavy weight under equal-date averaging, and the full-sample pre-cue placebo already detected pre-existing dive-phase correlation (`Y_dz_pre beta_cue = +0.395 m`). Any depth-by-overlap interaction hypothesis would require a separate planned test with depth-stratified placebos, rotations, and held-out validation.

---

## Counterexamples (Largest Misses and Wins on Development Primary)

### Primary `Y_dz` (m)

- **Largest misses (cue hurt most):**
  - `2015-03-31` `sw090a` row `2239` (`cue=1`, `A_row=2240`, depth `113.6 m`, `vs5 = -1.05 m/s`): actual `-12.709 m`, `pred_base = -8.164 m`, `pred_cue = -8.082 m` (`dSE = -0.74646`).
  - `2015-03-02` `sw061b` row `218` (`cue=1`, `A_row=219`, depth `5.4 m`, `vs5 = -1.32 m/s`): actual `-5.906 m`, `pred_base = -11.477 m`, `pred_cue = -11.521 m` (`dSE = -0.49235`).
  - `2015-03-02` `sw061b` row `50` (`cue=0`, depth `4.9 m`, `vs5 = +0.03 m/s`): actual `-0.902 m`, `pred_base = +3.578 m`, `pred_cue = +3.627 m` (`dSE = -0.44370`).
  - `2015-03-02` `sw061b` row `476` (`cue=0`, depth `3.5 m`, `vs5 = +0.01 m/s`): actual `-0.797 m`, `pred_base = +3.260 m`, `pred_cue = +3.308 m` (`dSE = -0.38922`).
- **Largest wins (cue helped most):**
  - `2015-03-02` `sw061b` row `1229` (`cue=0`, depth `151.6 m`, `vs5 = +1.36 m/s`): actual `+16.153 m`, `pred_base = +11.798 m`, `pred_cue = +11.847 m` (`dSE = +0.42676`).
  - `2015-03-02` `sw061b` row `236` (`cue=0`, depth `39.8 m`, `vs5 = +1.07 m/s`): actual `+12.277 m`, `pred_base = +10.324 m`, `pred_cue = +10.394 m` (`dSE = +0.27123`).
  - `2015-03-02` `sw061b` row `871` (`cue=1`, `A_row=872`, depth `3.9 m`, `vs5 = +0.04 m/s`): actual `-0.018 m`, `pred_base = +3.493 m`, `pred_cue = +3.458 m` (`dSE = +0.24202`).

### Secondary `Y_dv` (log m/s)

- **Largest misses:** `2015-03-31` `sw090a` row `2254` (`cue=0`, `dSE = -0.10550`); `2015-03-02` `sw061b` row `211` (`cue=0`, `dSE = -0.08149`); `2014-04-16` `sw106a` row `3241` (`cue=1`, `A_row=3242`, `dSE = -0.08114`).
- **Largest wins:** `2015-03-31` `sw090a` row `2239` (`cue=1`, `A_row=2240`, `dSE = +0.08968`); `2015-03-02` `sw061b` row `218` (`cue=1`, `A_row=219`, `dSE = +0.07459`); `2015-03-02` `sw061b` row `921` (`cue=1`, `A_row=922`, `dSE = +0.04881`).

---

## Independent Checker Parity (`check.py`)

`python3 -I experiments/overlap-suite/iter07/check.py "$D"` verified:
- Exact integer parity on all dataset counts (`3,933` S19A rows, `102` disputed rows, `293` dev primary [`83`/`210`], `65` later primary [`19`/`46`], `245` alt dev [`76`/`169`], `59` alt later [`17`/`42`], `686` unspaced dev [`217`/`469`]).
- Exact non-overlapping `>= 10.0 s` anchor spacing invariant across every tag in exact `Decimal`.
- Exact numerical parity (`max diff = 4.66e-7`, all `< 1e-6`) across all 20 primary/secondary MSE, gain, beta, jackknife, placebo, and later-date transfer metrics, plus exact Cholesky solver residuals (`< 1e-9`).

## Claim Limits

- This negative result applies specifically to an additive main effect of `overlap_entry` (`[+0.010, +1.000 s]`) predicting 10-second signed depth displacement (`Y_dz`) or 10-second log vertical-speed change magnitude (`Y_dv`) across pooled depths after controlling for recent depth, vertical velocity, signed/unsigned pitch, prior 3D turning, and vocal activity in these reused Dominica DTAG deployments.
- It does not exclude shorter-horizon (<10 s) or longer-horizon (>10 s) dive-coordination effects, nor does it evaluate a depth-dependent (shallow vs deep interaction) model, which was not planned here.

## Reproduction Commands

```sh
python3 -I experiments/overlap-suite/iter07/score.py --selftest
python3 -I experiments/overlap-suite/iter07/score.py "$D" --details
python3 -I experiments/overlap-suite/iter07/check.py "$D"
```
