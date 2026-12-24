# Report: Iteration 04 (`yaw-vs-pitch`) — Horizontal Yaw Turn vs Vertical Pitch Tilt After Overlap Entry

## Verdict Summary

| Target | Support Floor | Dev Primary LODO Gain (Rel) | `beta_cue` (Full / Pos Folds) | Jackknife Range | Cyclic Rot `p_rot` (1,000 draws) | Pre-Cue Placebo Gain | Later-Date Transfer Gain | Frozen Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Primary: Horizontal Yaw (`\|Δyaw\|`)** | **PASS** (`N=340`, 90/250, 4/7 mixed) | **`-0.007001`** (`-1.03%`) | `+0.002383` (`5/7`) | `[-0.021011, -0.002934]` | `0.5954` | `-0.044458` | `+0.000015` (`N=27`, 3/24; floor unmet) | **FAILED (retire prediction)** |
| **Secondary: Vertical Pitch (`\|Δpitch\|`)** | **PASS** (`N=427`, 121/306, 5/7 mixed) | **`-0.010301`** (`-2.26%`) | `-0.240878` (`0/7`) | `[-0.020790, +0.013191]` | `0.6533` | `+0.001265` | `-0.005071` (`N=93`, 28/65; floor met) | **FAILED (retire prediction)** |

**Bottom line:** Decomposing the 5-second 3D body turn into horizontal heading turns (`|Δyaw|`) and vertical body tilting (`|Δpitch|`) does **not** recover a positive overlap-triggered reorientation response on either axis.

- **Horizontal yaw (primary):** After applying the strictly causal `|mean_pitch| <= 60°` compass-singularity guard at `t_B1` and `t_pred`, overlapping (`cue=1`) and non-overlapping (`cue=0`) anchors show virtually identical raw 5 s horizontal heading turns (`mean 6.82°` vs `6.70°`, `median 3.40°` vs `3.94°`). Adding `overlap_entry` hurts LODO MSE (`-0.007001`, `-1.03%`), yields a near-zero full-fit slope (`+0.002383`), remains negative across all seven jackknife omissions (`[-0.021011, -0.002934]`), and is indistinguishable from within-tag cyclic rotations (`p_rot = 0.5954`).
- **Vertical pitch (secondary):** Without the 60° pitch filter, overlapping codas actually occur during **steadier** vertical pitch stretches (`post_5s mean 3.46°` vs `4.88°`; `pre_5s mean 3.83°` vs `5.49°`). The fitted cue coefficient is strongly **negative** in all `7/7` LODO folds (`full beta_cue = -0.240878`, `0/7` positive folds), hurts overall equal-date LODO MSE (`-0.010301`, `-2.26%`), fails cyclic rotation (`p_rot = 0.6533`), fails held-out later dates (`-0.005071`), and is preceded by a same-sign pre-cue placebo (`prior_pitch_5s` gain `+0.001265`, `beta_cue = -0.109767` negative in all 7 folds). This directly supports the shared-behavioral-state competing explanation: overlapping codas cluster during steadier-pitch vocal bouts rather than triggering a larger vertical tilt.

---

## Primary Axis: Horizontal Yaw Turn (`|Δyaw|`, causal `|mean_pitch| <= 60°`)

### Development Exclusions and Sample Integrity (7 Primary Dates)

Cross-tag credit screening flagged `102` double-`Focal=1` rows across `S19A` (`2014-04-29: sw119a-sw119b = 37`, `2015-03-31: sw090a-sw090b = 8`, `2015-04-01: sw091a-sw091b = 6`).

| Tag | All | BlkF | Wear | Short | Disp | Cov | StpP (`>60°`) | NoEx | Amb | Spac | Kept | Cue1 | Cue0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sw106a` | 105 | 0 | 50 | 0 | 0 | 25 | 20 | 4 | 0 | 0 | 1 | 0 | 1 |
| `sw114b` | 50 | 0 | 28 | 0 | 0 | 0 | 20 | 5 | 0 | 1 | 2 | 1 | 1 |
| `sw119a` | 95 | 0 | 59 | 0 | 37 | 0 | 0 | 14 | 0 | 3 | 5 | 2 | 3 |
| `sw061b` | 1270 | 0 | 407 | 2 | 0 | 0 | 118 | 22 | 3 | 111 | 151 | 39 | 112 |
| `sw078a` | 182 | 0 | 70 | 0 | 0 | 0 | 2 | 10 | 1 | 18 | 39 | 8 | 31 |
| `sw085a` | 427 | 0 | 199 | 0 | 0 | 0 | 19 | 28 | 2 | 58 | 92 | 31 | 61 |
| `sw090a` | 333 | 0 | 142 | 0 | 8 | 0 | 31 | 33 | 1 | 19 | 50 | 9 | 41 |
| **TOTAL** | **2462** | **0** | **955** | **2** | **45** | **25** | **210** | **116** | **7** | **210** | **340** | **90** | **250** |

- **Support floor:** PASS (`4/7` mixed dates with `>= 3` of each class; `90 >= 30` `cue=1`, `250 >= 30` `cue=0`).
- **S01 role agreement:** `340/340` wearer anchors matched `S01` (`Whale == 1`: `340/340`); `90/90` `cue=1` companion entries matched `S01` (`Whale != 1`: `90/90`).
- **Raw yaw angles:**
  - `cue=1` (`n=90`): `pre_5s` mean `6.11°` (median `3.78°`), `during_1s` mean `2.39°`, `post_5s` mean `6.82°` (median `3.40°`).
  - `cue=0` (`n=250`): `pre_5s` mean `7.51°` (median `4.19°`), `during_1s` mean `2.37°`, `post_5s` mean `6.70°` (median `3.94°`).

### Primary Development LODO CV (`lambda = 10.0`)

| Date | N | Cue1 | Cue0 | `MSE_base` | `MSE_cue` | Gain | `beta_cue` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | 1 | 0 | 1 | 0.839364 | 0.873864 | `-0.034499` | `+0.04091` |
| `2014-04-24` | 2 | 1 | 1 | 0.484165 | 0.484815 | `-0.000650` | `+0.00620` |
| `2014-04-29` | 5 | 2 | 3 | 0.871184 | 0.873676 | `-0.002493` | `+0.01873` |
| `2015-03-02` | 151 | 39 | 112 | 0.720337 | 0.720409 | `-0.000072` | `+0.00117` |
| `2015-03-19` | 39 | 8 | 31 | 0.468837 | 0.469677 | `-0.000840` | `-0.01245` |
| `2015-03-26` | 92 | 31 | 61 | 0.619884 | 0.619854 | `+0.000030` | `-0.00287` |
| `2015-03-31` | 50 | 9 | 41 | 0.771569 | 0.782056 | `-0.010487` | `+0.06184` |
| **Equal-date** | **340** | **90** | **250** | **0.682192** | **0.689193** | **`-0.007001` (`-1.03%`)** | **Full `+0.002383` (`5/7` > 0)** |

- **Equal-date raw-degree MAE:** `base = 4.9903°`, `cue = 5.0063°`, saving `-0.0159°`.

### Yaw Robustness Controls (Jackknife, Cyclic Rotation, Pre-Cue Placebo, Later Dates)

- **Delete-one-date jackknife:** `[-0.021011, -0.002934]` (negative for every omitted date):
  - omit `2014-04-16`: `-0.004993`; omit `2014-04-24`: `-0.004223`; omit `2014-04-29`: `-0.002934`; omit `2015-03-02`: `-0.016381`; omit `2015-03-19`: `-0.007753`; omit `2015-03-26`: `-0.017895`; omit `2015-03-31`: `-0.021011`.
- **Within-tag cyclic rotation (1,000 draws):** observed `-0.007001`, rotation mean `-0.002885`, 95th percentile `+0.019630`, one-sided **`p_rot = 0.5954`**.
- **Pre-cue placebo (`prior_yaw_5s`):** `base = 1.707965`, `cue = 1.752423`, `gain = -0.044458` (`-2.60%`), full `beta_cue = -0.033128`.
- **Held-out later dates (frozen 7-date dev model):** The causal 60° pitch filter excluded `139/195` later wearer rows (reflecting steep dive/ascent calling on `sw091b`, `sw097a`, `sw100b`, `sw103a`), leaving `N = 27` (`cue1 = 3`, `cue0 = 24`, 3 mixed dates; transfer floor unmet). Descriptive transfer: `base = 0.861134`, `cue = 0.861119`, `gain = +0.000015` (`+0.00%`).
  - Per-date later yaw: `2015-04-01` (`N=4`, 1/3): `-0.000166`; `2015-04-10` (`N=14`, 1/13): `+0.000173`; `2016-04-12` (`N=1`, 0/1): `-0.000102`; `2016-04-24` (`N=4`, 1/3): `+0.000096`; `2016-05-13` (`N=4`, 0/4): `+0.000072` (`sw097a` and `sw133b` had 0 retained anchors).

### Yaw Planned Sensitivities

| Sensitivity | N (Cue1) | `MSE_base` | `MSE_cue` | Gain | Full `beta_cue` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Alternate dev tags (`DEV_ALT`) | 278 (83) | 0.902018 | 0.874624 | `+0.027394` | `+0.31128` |
| Alternate later tags (`LATER_ALT`, frozen primary model) | 21 (4) | 0.833603 | 0.833939 | `-0.000336` | — |
| Shallow-only (`depth <= 50 m`, 6 dates) | 290 (77) | 0.556868 | 0.559686 | `-0.002818` | `+0.08906` |
| Settled wearers (`prior_yaw_path_5s <= ln(1+15)`) | 294 (81) | 0.466603 | 0.470634 | `-0.004032` | `-0.01776` |
| IPI-verified distinct callers (`\|ΔIPI\| >= 0.15 ms`) | 295 (45) | 0.588261 | 0.609908 | `-0.021648` | `+0.14769` |
| Unspaced dev anchors | 550 (160) | 0.566450 | 0.573428 | `-0.006978` | `+0.04926` |
| Ridge `lambda = 1.0` | 340 (90) | 0.723200 | 0.731613 | `-0.008413` | `-0.00241` |
| Ridge `lambda = 10.0` (primary) | 340 (90) | 0.682192 | 0.689193 | `-0.007001` | `+0.00238` |
| Ridge `lambda = 50.0` | 340 (90) | 0.641134 | 0.646345 | `-0.005210` | `+0.01392` |
| Pre-B1 baseline (drop `during_yaw_1s`) | 340 (90) | 0.793545 | 0.802198 | `-0.008653` | `-0.00046` |

*Note on `DEV_ALT`:* Swapping to alternate tags on multi-tag dates yields a positive LODO gain (`+0.027394`, `beta = +0.31128`), whereas every other primary sensitivity (shallow-only, settled, IPI-verified, unspaced, all `lambda` values, and `LATER_ALT`) is negative. Per the frozen plan, alternate-tag runs are diagnostic only and cannot rescue a failed primary verdict.

### Yaw Counterexamples (Largest Misses and Wins, `S19A` Row Locators)

- **Largest misses (cue hurt most):**
  - `2015-03-31 sw090a` row `2245` (`cue=1`, `A_row=2246`): `pre=15.5°`, `post=1.6°`, `pred_b=29.5°`, `pred_c=30.7°`, `dSE=-0.19910`.
  - `2015-03-31 sw090a` row `2239` (`cue=1`, `A_row=2240`): `pre=10.2°`, `post=4.8°`, `pred_b=12.2°`, `pred_c=12.8°`, `dSE=-0.08355`.
  - `2015-03-31 sw090a` row `1968` (`cue=0`): `pre=8.4°`, `post=36.3°`, `pred_b=6.5°`, `pred_c=6.3°`, `dSE=-0.07762`.
  - `2015-03-31 sw090a` row `2145` (`cue=0`): `pre=0.7°`, `post=17.2°`, `pred_b=3.0°`, `pred_c=2.9°`, `dSE=-0.07693`.
- **Largest wins (cue helped most):**
  - `2015-03-31 sw090a` row `2139` (`cue=1`, `A_row=2140`): `pre=7.9°`, `post=13.6°`, `pred_b=3.2°`, `pred_c=3.4°`, `dSE=+0.09612`.
  - `2015-03-31 sw090a` row `2178` (`cue=1`, `A_row=2179`): `pre=5.1°`, `post=21.9°`, `pred_b=4.9°`, `pred_c=5.1°`, `dSE=+0.09239`.
  - `2015-03-31 sw090a` row `1972` (`cue=1`, `A_row=1973`): `pre=14.1°`, `post=11.7°`, `pred_b=4.0°`, `pred_c=4.2°`, `dSE=+0.06798`.

---

## Secondary Axis: Vertical Pitch Tilt (`|Δpitch|`, all valid pitches)

### Development Exclusions and Sample Integrity (7 Primary Dates)

| Tag | All | BlkF | Wear | Short | Disp | Cov | StpP | NoEx | Amb | Spac | Kept | Cue1 | Cue0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sw106a` | 105 | 0 | 50 | 0 | 0 | 25 | 0 | 14 | 1 | 4 | 6 | 3 | 3 |
| `sw114b` | 50 | 0 | 28 | 0 | 0 | 0 | 0 | 13 | 0 | 7 | 8 | 2 | 6 |
| `sw119a` | 95 | 0 | 59 | 0 | 37 | 0 | 0 | 14 | 0 | 3 | 5 | 2 | 3 |
| `sw061b` | 1270 | 0 | 407 | 2 | 0 | 0 | 0 | 52 | 3 | 142 | 208 | 59 | 149 |
| `sw078a` | 182 | 0 | 70 | 0 | 0 | 0 | 0 | 11 | 1 | 19 | 39 | 8 | 31 |
| `sw085a` | 427 | 0 | 199 | 0 | 0 | 0 | 0 | 41 | 2 | 58 | 98 | 34 | 64 |
| `sw090a` | 333 | 0 | 142 | 0 | 8 | 0 | 0 | 43 | 2 | 26 | 63 | 13 | 50 |
| **TOTAL** | **2462** | **0** | **955** | **2** | **45** | **25** | **0** | **188** | **9** | **259** | **427** | **121** | **306** |

- **Support floor:** PASS (`5/7` mixed dates `>= [3, 3]`, `121 >= 30` `cue=1`, `306 >= 30` `cue=0`).
- **S01 role agreement:** `427/427` anchors (`Whale == 1`: `427`); `121/121` `cue=1` companion rows (`Whale != 1`: `121`).
- **Raw pitch tilts:**
  - `cue=1` (`n=121`): `pre_5s` mean `3.83°` (median `3.00°`), `during_1s` mean `2.24°`, `post_5s` mean `3.46°` (median `2.90°`).
  - `cue=0` (`n=306`): `pre_5s` mean `5.49°` (median `3.50°`), `during_1s` mean `2.58°`, `post_5s` mean `4.88°` (median `3.34°`).

### Secondary Development LODO CV (`lambda = 10.0`)

| Date | N | Cue1 | Cue0 | `MSE_base` | `MSE_cue` | Gain | `beta_cue` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | 6 | 3 | 3 | 0.716232 | 0.687427 | `+0.028805` | `-0.11953` |
| `2014-04-24` | 8 | 2 | 6 | 0.213900 | 0.192697 | `+0.021204` | `-0.21329` |
| `2014-04-29` | 5 | 2 | 3 | 0.234104 | 0.378110 | `-0.144007` | `-0.41561` |
| `2015-03-02` | 208 | 59 | 149 | 0.629512 | 0.661613 | `-0.032102` | `-0.27964` |
| `2015-03-19` | 39 | 8 | 31 | 0.452324 | 0.423143 | `+0.029181` | `-0.19585` |
| `2015-03-26` | 98 | 34 | 64 | 0.441002 | 0.420362 | `+0.020640` | `-0.22593` |
| `2015-03-31` | 63 | 13 | 50 | 0.502515 | 0.498343 | `+0.004172` | `-0.25086` |
| **Equal-date** | **427** | **121** | **306** | **0.455655** | **0.465956** | **`-0.010301` (`-2.26%`)** | **Full `-0.240878` (`0/7` > 0)** |

- **Equal-date raw-degree MAE:** `base = 2.6859°`, `cue = 2.7631°`, saving `-0.0772°`.

### Pitch Robustness Controls (Jackknife, Cyclic Rotation, Pre-Cue Placebo, Later Dates)

- **Delete-one-date jackknife:** `[-0.020790, +0.013191]` (fails `jk_min > 0`):
  - omit `2014-04-16`: `-0.007250`; omit `2014-04-24`: `-0.020790`; omit `2014-04-29`: `+0.013191`; omit `2015-03-02`: `-0.012170`; omit `2015-03-19`: `-0.013158`; omit `2015-03-26`: `-0.020645`; omit `2015-03-31`: `-0.016324`.
- **Within-tag cyclic rotation (1,000 draws):** observed `-0.010301`, rotation mean `-0.006637`, 95th percentile `+0.010951`, one-sided **`p_rot = 0.6533`**.
- **Pre-cue placebo (`prior_pitch_5s`):** `base = 0.521128`, `cue = 0.519863`, **`gain = +0.001265` (`+0.24%`)**, full `beta_cue = -0.109767` (negative in `7/7` folds; fails Gate 5a because `placebo_gain > post_cue_gain`).
- **Held-out later dates (frozen 7-date dev model):** `N = 93` (`cue1 = 28`, `cue0 = 65`, 6 mixed dates — transfer floor met). `base = 0.447738`, `cue = 0.452809`, **`gain = -0.005071` (`-1.13%`)** (fails Gate 5b).
  - Per-date later pitch: `2015-04-01` (`N=23`, 9/14): `-0.009026`; `2015-04-07` (`N=7`, 2/5): `-0.033691`; `2015-04-10` (`N=28`, 6/22): `-0.045747`; `2016-04-12` (`N=24`, 8/16): `+0.022697`; `2016-04-24` (`N=4`, 1/3): `+0.070427`; `2016-05-13` (`N=7`, 2/5): `-0.035085`.

### Pitch Planned Sensitivities

| Sensitivity | N (Cue1) | `MSE_base` | `MSE_cue` | Gain | Full `beta_cue` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Alternate dev tags (`DEV_ALT`) | 355 (108) | 0.449383 | 0.464392 | `-0.015009` | `-0.02223` |
| Alternate later tags (`LATER_ALT`, frozen primary model) | 85 (25) | 0.474556 | 0.482689 | `-0.008133` | — |
| Shallow-only (`depth <= 50 m`, 6 dates) | 297 (79) | 0.427680 | 0.426873 | `+0.000806` | `-0.19363` |
| Settled wearers (`prior_pitch_path_5s <= ln(1+15)`) | 408 (117) | 0.457789 | 0.467854 | `-0.010064` | `-0.24184` |
| IPI-verified distinct callers (`\|ΔIPI\| >= 0.15 ms`) | 363 (57) | 0.516799 | 0.521991 | `-0.005193` | `-0.14827` |
| Unspaced dev anchors | 686 (217) | 0.519572 | 0.523367 | `-0.003795` | `-0.17367` |
| Ridge `lambda = 1.0` | 427 (121) | 0.466018 | 0.477191 | `-0.011174` | `-0.24831` |
| Ridge `lambda = 10.0` (secondary) | 427 (121) | 0.455655 | 0.465956 | `-0.010301` | `-0.24088` |
| Ridge `lambda = 50.0` | 427 (121) | 0.435826 | 0.442984 | `-0.007158` | `-0.21558` |
| Pre-B1 baseline (drop `during_pitch_1s`) | 427 (121) | 0.449809 | 0.461064 | `-0.011255` | `-0.24090` |
| Non-vertical subset (`\|pitch\| <= 60°` diagnostic) | 339 (90) | 0.786762 | 0.755536 | `+0.031226` | `-0.24310` |

*Note on non-vertical pitch diagnostic:* Even when restricted to `|pitch| <= 60°`, the cue coefficient remains strongly negative (`beta_cue = -0.24310`), meaning any MSE reduction on that subset reflects *reduced* vertical pitch change during overlapping calls rather than a larger tilt response.

### Pitch Counterexamples (Largest Misses and Wins, `S19A` Row Locators)

- **Largest misses (cue hurt most):**
  - `2015-03-02 sw061b` row `404` (`cue=0`): `pre=6.5°`, `post=0.4°`, `pred_b=13.9°`, `pred_c=18.0°`, `dSE=-1.19453`.
  - `2015-03-02 sw061b` row `473` (`cue=0`): `pre=7.6°`, `post=1.9°`, `pred_b=16.9°`, `pred_c=21.8°`, `dSE=-0.94002`.
  - `2015-03-02 sw061b` row `324` (`cue=0`): `pre=38.8°`, `post=3.6°`, `pred_b=35.7°`, `pred_c=43.4°`, `dSE=-0.82789`.
  - `2015-03-02 sw061b` row `860` (`cue=1`, `A_row=861`): `pre=2.0°`, `post=13.6°`, `pred_b=2.5°`, `pred_c=1.8°`, `dSE=-0.67207`.
- **Largest wins (cue helped most):**
  - `2015-03-02 sw061b` row `905` (`cue=0`): `pre=1.5°`, `post=25.3°`, `pred_b=0.9°`, `pred_c=1.2°`, `dSE=+0.89344`.
  - `2015-03-02 sw061b` row `592` (`cue=1`, `A_row=593`): `pre=4.8°`, `post=0.2°`, `pred_b=2.3°`, `pred_c=1.5°`, `dSE=+0.52539`.
  - `2015-03-02 sw061b` row `504` (`cue=0`): `pre=3.5°`, `post=18.9°`, `pred_b=3.1°`, `pred_c=3.8°`, `dSE=+0.41468`.

---

## Independent Verification and Reproducibility

1. **`score.py --selftest`:** Passed all self-tests before real-data scoring (linear solver max error `4.44e-16`, bit-for-bit zero future sensor leakage and causal-only pitch gate verification, fast Schur-complement rotator parity `4.16e-17`, planted `+10°` recovery with `p_rot = 0.0010`, shared-state null with `p_rot = 0.3980`).
2. **Independent second implementation (`check.py`):** Zero shared imports with `score.py` or `experiments/overlap_turn.py`; independent MATLAB v5 parser (verifying SHA-256 checksums, `IM` header, `A` median norm `0.85..1.15`, and radian bounds), exact `Decimal` timing, and Cholesky factorization ridge solver (verified `< 1e-9` linear residuals). Matched all `58/58` counts and scores across primary yaw and secondary pitch with max rounded diff `0.00e+00` (`< 1e-6`).
3. **Reproducible commands:**
   ```sh
   python3 -I experiments/overlap-suite/iter04/score.py --selftest
   python3 -I experiments/overlap-suite/iter04/score.py "$D" --details
   python3 -I experiments/overlap-suite/iter04/check.py "$D"
   ```

## Claim Limits

- **Exploratory reused dataset:** All recordings come from reused Dominica `S19A`/`S06` deployments; results test whether horizontal yaw or vertical pitch explains an overlap turn response within these deployments and cannot rule out subtle responses below our sensor/sample resolution or in different behavioral contexts.
- **Compass-singularity filtering in yaw:** Causally excluding `|mean_pitch| > 60°` removes `210` dev and `139` later wearer rows (steep dives/ascents), leaving later-date yaw transfer underpowered (`N=27`, `cue1=3`).
- **No post-hoc rescue:** Neither the positive alternate-tag yaw sensitivity (`+0.027394`) nor the sign-reversed negative-beta pitch association (`beta = -0.240878`, already present pre-cue) rescues the planned positive turn prediction; both primary yaw and secondary pitch predictions are retired as **FAILED**.
