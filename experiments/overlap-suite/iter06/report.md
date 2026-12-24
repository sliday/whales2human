# Iteration 06 Report: Overlap Entry -> Swimming Propulsion / Locomotor Effort (`odba-effort`)

**Verdict: `FAILED (retire prediction)`**

An overlapping companion coda (`overlap_entry` in `[+0.010, +1.000]` s after wearer coda onset `t_B1`) does **not** reliably improve out-of-date forecasts of the tag wearer's 5-second post-cue dynamic body acceleration `Y_odba = ln(0.01 + ODBA_post_5s)` above strictly causal kinematic, ODBA, and vocal baselines. Under the exploratory plan (`plan.md`), the cohort meets the support floor (`N = 427`, `121 cue=1`, `306 cue=0`, `5/7` mixed dates), but fails 5 of 6 primary gates (`eq_gain = -0.002651`, `-2.42%`, `beta_cue` negative in `7/7` folds opposite the planned surge direction, jackknife min `-0.006282`, cyclic rotation `p_rot = 0.8711`, pre-cue placebo gain `-0.001340 > -0.002651`). While 6 of 7 dev primary dates show small positive MSE gains with a negative coefficient (`beta_cue = -0.0885`, suggesting slightly lower post-overlap effort) and primary later-date transfer is mildly positive (`+0.001673`), the apparent negative effect fails on alternate dev tags (`-0.003262`), alternate later tags (`-0.000760`), whale-frame `Aw` (`-0.003017`), strict clean entry (`-0.006152`), and collapses to zero (`beta_cue = +0.00027`, `gain = -0.003427`) on IPI-verified distinct callers.

---

## 1. Frozen Gate Summary

| Criterion | Frozen Requirement | Observed | Status |
|---|---|---|---|
| Support floor (dev primary) | `>= 4` mixed dates (`>= [3, 3]`), `cue1 >= 30`, `cue0 >= 30` | `5/7` mixed dates, `cue1 = 121`, `cue0 = 306` (`N = 427`) | **PASS** |
| Gate 1 (LODO MSE gain) | `eq_gain >= +0.005` AND `rel_gain >= +1.0%` | `eq_gain = -0.002651` (`-2.42%`) | **FAIL** |
| Gate 2 (Primary sign) | `beta_cue > 0` in `>= 5/7` folds AND full fit | `0/7` positive (`7/7` negative), full `beta_cue = -0.088494` | **FAIL** |
| Gate 3 (Jackknife stability) | `min(jk_gain) > 0.0` | `[-0.006282, +0.009425]` | **FAIL** |
| Gate 4 (Cyclic rotation) | 1,000-draw one-sided `p_rot < 0.05` | `p_rot = 0.8711` (`rot_mean = -0.000794`, `p95 = +0.002800`) | **FAIL** |
| Gate 5a (Pre-cue placebo) | `placebo_eq_gain < primary_eq_gain` | `placebo_eq_gain = -0.001340` (`> -0.002651`) | **FAIL** |
| Gate 5b (Later transfer) | `later_eq_gain > 0.0` if later floor met | `later_floor = True` (`N = 93`, `28 cue=1`), `later_gain = +0.001673` (`+1.15%`) | **PASS** |

---

## 2. Data Integrity, Exclusions, and Descriptive ODBA

- **Integrity**: All SHA-256 digests verified for `S19A` (`3,933` rows; `102` cross-tag disputed wearer rows across `sw119a-sw119b`, `sw090a-sw090b`, `sw091a-sw091b`), `S01`, and all `21` `S06` `.mat` files.
- **Accelerometer calibration**: Across all 21 `S06` sensors, `median(||A||)` lies in `[0.9964, 1.0039] g` and `median(||Aw||)` lies in `[0.9964, 1.0039] g` (strictly inside `[0.85, 1.15] g`).
- **S01 role cross-check (dev primary)**: `427/427` wearer anchors match `S01 Whale == 1`; `121/121` overlapping `cue = 1` companion codas match `S01 Whale != 1`.

### Development Primary Exclusions (7 dates)

| Tag | All | Wearer | Short | Disp | Cov | NoEx | Amb | Spac | Kept | Cue1 | Cue0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `sw106a` | 105 | 50 | 0 | 0 | 25 | 14 | 1 | 4 | 6 | 3 | 3 |
| `sw114b` | 50 | 28 | 0 | 0 | 0 | 13 | 0 | 7 | 8 | 2 | 6 |
| `sw119a` | 95 | 59 | 0 | 37 | 0 | 14 | 0 | 3 | 5 | 2 | 3 |
| `sw061b` | 1270 | 407 | 2 | 0 | 0 | 52 | 3 | 142 | 208 | 59 | 149 |
| `sw078a` | 182 | 70 | 0 | 0 | 0 | 11 | 1 | 19 | 39 | 8 | 31 |
| `sw085a` | 427 | 199 | 0 | 0 | 0 | 41 | 2 | 58 | 98 | 34 | 64 |
| `sw090a` | 333 | 142 | 0 | 8 | 0 | 43 | 2 | 26 | 63 | 13 | 50 |
| **TOTAL** | **2462** | **955** | **2** | **45** | **25** | **188** | **9** | **259** | **427** | **121** | **306** |

### Raw Unadjusted ODBA Summary (Dev Primary)

- **`cue = 1` (overlap entry, `n = 121`)**: `pre_5s` mean `0.0880 g` (median `0.0787 g`), `during_1s` mean `0.1046 g`, `post_5s` mean `0.0826 g` (median `0.0689 g`), mean `delta_ln = -0.0606`.
- **`cue = 0` (non-overlap, `n = 306`)**: `pre_5s` mean `0.1106 g` (median `0.0930 g`), `during_1s` mean `0.1249 g`, `post_5s` mean `0.1093 g` (median `0.0919 g`), mean `delta_ln = -0.0088`.

Notice that `cue = 1` anchors already occur at lower baseline ODBA (`0.0880 g` vs `0.1106 g`), and both groups show elevated `during_1s` ODBA while clicking, followed by a modest raw post-window drop (`delta_ln = -0.0606` vs `-0.0088`).

---

## 3. Primary LODO Results, Controls, and Transfer

### Primary Development LODO (`Y_odba = ln(0.01 + ODBA_post_5s)`, `lambda = 10.0`)

| Date | Tag | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain | Fold `beta_cue` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `2014-04-16` | `sw106a` | 6 | 3 | 3 | 0.076614 | 0.070140 | +0.006474 | -0.03338 |
| `2014-04-24` | `sw114b` | 8 | 2 | 6 | 0.065563 | 0.064573 | +0.000990 | -0.07780 |
| `2014-04-29` | `sw119a` | 5 | 2 | 3 | 0.056467 | 0.096781 | -0.040314 | -0.18517 |
| `2015-03-02` | `sw061b` | 208 | 59 | 149 | 0.175197 | 0.171341 | +0.003856 | -0.08815 |
| `2015-03-19` | `sw078a` | 39 | 8 | 31 | 0.125419 | 0.124631 | +0.000788 | -0.08928 |
| `2015-03-26` | `sw085a` | 98 | 34 | 64 | 0.151975 | 0.146979 | +0.004996 | -0.06630 |
| `2015-03-31` | `sw090a` | 63 | 13 | 50 | 0.115134 | 0.110480 | +0.004654 | -0.07154 |
| **Equal-date mean** | | **427** | **121** | **306** | **0.109481** | **0.112132** | **-0.002651 (-2.42%)** | **Full: -0.088494** |

- Equal-date raw-g ODBA MAE: `base = 0.02847 g`, `cue = 0.02935 g`, saving `-0.00088 g`.
- Full-fit standardized weights show post-cue ODBA is dominated by causal kinematic persistence: `ln_odba_during_1s` (`+0.1961`), `ln_odba_pre_5s` (`+0.1057`), `odba_trend` (`+0.0858`), `vspeed_5s` (`-0.0793`), and `abs_pitch` (`-0.0465`), compared to `cue` (`-0.0410`, raw `-0.0885`).

### Delete-One-Date Jackknife (Full 6-Date LODO Refits)

| Omitted Date | 6-Date MSE_base | 6-Date MSE_cue | 6-Date Gain |
|---|---:|---:|---:|
| `2014-04-16` | 0.113989 | 0.118728 | -0.004740 |
| `2014-04-24` | 0.119935 | 0.124512 | -0.004576 |
| `2014-04-29` | 0.114716 | 0.105291 | +0.009425 |
| `2015-03-02` | 0.105737 | 0.110243 | -0.004506 |
| `2015-03-19` | 0.109734 | 0.112979 | -0.003246 |
| `2015-03-26` | 0.106797 | 0.111475 | -0.004678 |
| `2015-03-31` | 0.110506 | 0.116788 | -0.006282 |

Jackknife range: **`[-0.006282, +0.009425]`**. Omitting `2014-04-29` (`sw119a`, `N = 5`) flips the equal-date gain to `+0.009425`, showing extreme single-date sensitivity on a 5-anchor day where `sw119a` had 37 cross-tag disputed rows removed. However, as the sensitivities below demonstrate, this is **not** a robust negative-effort effect masked only by `sw119a`.

### Within-Tag Cyclic Rotation Control (1,000 draws, `seed = 20261221`)

- Observed equal-date gain: `-0.002651`
- Rotation null mean: `-0.000794`; 95th percentile: `+0.002800`
- One-sided **`p_rot = 0.8711`** (871 of 1,000 rotated draws met or exceeded the observed gain).

### Pre-Cue ODBA Placebo (`target = ln(0.01 + ODBA_pre_5s)`)

- **Frozen 8 non-ODBA features** (`prior_turn_5s`, `depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`): `base = 0.234303`, `cue = 0.235643`, **`gain = -0.001340 (-0.57%)`**, full `beta_cue = +0.011877`.
- **7 context features (dropping `prior_turn_5s`)**: `base = 0.310134`, `cue = 0.310573`, `gain = -0.000439`, full `beta_cue = -0.071540`.

### Held-Out Later Dates (Frozen 7-Date Dev Model Scored Once)

Six of the 7 later primary tags yielded eligible anchors (`sw133b` had 157 blank-`Focal` rows -> 0 anchors), giving `N = 93` (`28 cue=1`, `65 cue=0`; 6 mixed dates `>= [1, 1]`, meeting the later support floor).

| Date | Tag | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain |
|---|---|---:|---:|---:|---:|---:|---:|
| `2015-04-01` | `sw091b` | 23 | 9 | 14 | 0.173093 | 0.172775 | +0.000318 |
| `2015-04-07` | `sw097a` | 7 | 2 | 5 | 0.113992 | 0.117737 | -0.003744 |
| `2015-04-10` | `sw100b` | 28 | 6 | 22 | 0.127527 | 0.125961 | +0.001566 |
| `2016-04-12` | `sw103a` | 24 | 8 | 16 | 0.078350 | 0.078737 | -0.000388 |
| `2016-04-24` | `sw115b` | 4 | 1 | 3 | 0.059289 | 0.050310 | +0.008979 |
| `2016-05-13` | `sw134a` | 7 | 2 | 5 | 0.318462 | 0.315156 | +0.003306 |
| **Equal-date mean** | | **93** | **28** | **65** | **0.145119** | **0.143446** | **+0.001673 (+1.15%)** |

Transfer is mildly positive on primary later tags (heavily aided by `N = 4` on `2016-04-24` with `+0.008979`), but turns negative on alternate later tags (`-0.000760`).

---

## 4. Secondary Target and Planned Sensitivities

| Analysis | N (Cue1) | MSE_base | MSE_cue | Gain | Full `beta_cue` | Notes |
|---|---:|---:|---:|---:|---:|---|
| Primary (`Y_odba`, `A`, `lam=10`) | 427 (121) | 0.109481 | 0.112132 | -0.002651 | -0.08849 | `p_rot = 0.8711`, `0/7` pos |
| Secondary (`delta_odba`, `lam=10`) | 427 (121) | 0.107718 | 0.110180 | -0.002462 | -0.08873 | `p_rot = 0.8541`, `jk=[-0.0059, +0.0092]`, later `+0.001794` |
| 1a. Alternate dev tags (`DEV_ALT`) | 355 (108) | 0.172791 | 0.176053 | -0.003262 | -0.07259 | Negative even after swapping `sw119a -> sw119b` |
| 1b. Alternate later tags (`LATER_ALT`) | 85 (25) | 0.126428 | 0.127188 | -0.000760 | — | Frozen primary dev model fails on alternate later tags |
| 2. Whale-frame `Aw` | 427 (121) | 0.106124 | 0.109141 | -0.003017 | -0.07980 | `p_rot = 0.9341`, later `+0.001175` |
| 3. Low-effort/gliding (`ODBA_pre <= 0.0891 g`) | 214 (73) | 0.101528 | 0.097272 | +0.004256 | -0.11184 | Positive gain, still `< 0.005`, opposite primary direction |
| 4. IPI-verified distinct (`|dIPI| >= 0.15 ms`) | 363 (57) | 0.095685 | 0.099112 | -0.003427 | +0.00027 | **Negative `beta_cue` collapses completely to zero** |
| 5. Unspaced dev anchors | 686 (217) | 0.123802 | 0.126892 | -0.003090 | -0.11687 | Remains negative |
| 6a. Ridge `lambda = 1.0` | 427 (121) | 0.109459 | 0.112403 | -0.002944 | -0.08879 | Stable negative gain |
| 6b. Ridge `lambda = 50.0` | 427 (121) | 0.110418 | 0.112311 | -0.001892 | -0.08663 | Stable negative gain |
| 7a. Pre-B1 baseline (drop `ln_odba_during_1s`) | 427 (121) | 0.124755 | 0.126371 | -0.001617 | -0.08821 | Remains negative |
| 7b. Immediate effort `(t_B1, t_pred]` | 427 (121) | 0.183286 | 0.185078 | -0.001793 | +0.00089 | Zero immediate effort shift during `[t_B1, t_pred]` |
| 7c. Strict clean entry (`prior_a_clicking = 0`) | 286 (112) | 0.133061 | 0.139213 | -0.006152 | -0.07126 | Worse MSE when restricting to non-overlapping prior context |

---

## 5. Counterexamples and Failure Mechanism

Inspecting the largest out-of-date misses explains why the negative `beta_cue` does not generalize reliably:
- On `2014-04-29` (`sw119a`, `row=3538`, `cue=1`), the wearer actually accelerated sharply after overlap (`pre = 0.1418 g -> post = 0.2100 g`), while the negative-beta cue model pushed the prediction down (`0.1298 g -> 0.1138 g`), causing a single-case penalty of `dSE = -0.125172` (which alone accounted for most of `2014-04-29`'s `-0.040314` date loss).
- Similarly on `2015-03-02` (`sw061b`), multiple `cue = 1` anchors surged strongly after overlap (`row=860`: `0.0528 -> 0.1501 g`, `dSE = -0.105760`; `row=750`: `0.0341 -> 0.1050 g`, `dSE = -0.092456`; `row=513`: `0.0718 -> 0.2390 g`, `dSE = -0.065720`), while other `cue = 1` anchors glided down (`row=878`: `0.2190 -> 0.0364 g`, `dSE = +0.105474`; `row=607`: `0.0393 -> 0.0219 g`, `dSE = +0.098170`).
- Most decisively, restricting `cue = 1` to IPI-verified distinct companions (`|dIPI| >= 0.15 ms`, `n = 363`, `57 cue=1`) eliminates the negative coefficient completely (`beta_cue = +0.00027`), showing that the modest negative slope in the full set is fragile to companion-size/identity mix and cannot support a reliable causal locomotor-effort effect.

---

## 6. Verification and Claim Limits

- **Self-tests (`python3 -I experiments/overlap-suite/iter06/score.py --selftest`)**: PASS — linear solver max error `4.44e-16`; bit-for-bit zero future sensor leakage verified on `p`, `pitch`, `head`, and `A` (both `> t_pred` and `> t_B1` boundaries); `FastLodoEvaluator` parity `2.78e-17`; synthetic planted `+0.35` log-ODBA recovery (`gain = +0.02182`, `7/7` folds, `p_rot = 0.0050`); shared-state confounded null rejected (`gain = -0.00051`, `p_rot = 0.5423`).
- **Independent verifier (`python3 -I experiments/overlap-suite/iter06/check.py $D`)**: PASS — zero shared code, independent MATLAB v5 parser, exact `Decimal` timestamps, and Cholesky (`LL^T`) linear solver matched every count identically and every 6-decimal score within `<= 3.36e-07` (`< 1e-6`).
- **Claim limits**: This result retires the hypothesis that clean companion coda overlap (`[+0.010, +1.000]` s) causes a generalizable 5-second surge (or reliable directional shift) in tag-measured triaxial ODBA across days in this 2014–2016 Dominica DTAG dataset. It does not rule out finer sub-second fluke-stroke phase adjustments, longer-horizon (>5 s) behavioral transitions, or effects on acoustic parameters (e.g., coda rhythm/tempo) rather than gross locomotor acceleration.
