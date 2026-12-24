# Report (Iteration 03 — `cumulative-arc`): Overlapping companion codas do not predict a larger 5-second cumulative 3D angular path length

- **Verdict:** **FAILED (retire prediction)**
- **Plan:** `experiments/overlap-suite/iter03/plan.md` (frozen before evaluating on real data)
- **Scorer:** `experiments/overlap-suite/iter03/score.py` (pure Python 3.12 stdlib; `--selftest` passed)
- **Independent verifier:** `experiments/overlap-suite/iter03/check.py` (zero shared code, independent MAT v5 & CSV parsers, exact `Decimal`, Cholesky solver; exact count equality and machine-precision parity `< 1e-6`, internal diff `<= 1.4e-16`)

## Executive summary

Switching from Iteration 01's *net* 5-second endpoint turn to the **cumulative 3D angular path length** (`arc_post_5s`, summed across 10 half-second trailing unit body-axis steps over `[t_pred, t_pred + 5.0 s]`) does capture genuine turn-and-return maneuvers in the data (overall mean `arc_post_5s` is roughly double the net endpoint turn `theta_post_net`). However, an overlapping companion coda entry (`overlap_entry = 1`) does **not** predict a larger cumulative 3D angular path length:

| Gate | Requirement | Observed | Status |
|---|---|---|---|
| Support floor | `>= 4` mixed dev dates (`>= 3` each), `>= 30` cue=1, `>= 30` cue=0 | `5/7` mixed dates, `N = 427` (`cue=1`: `121`, `cue=0`: `306`) | **PASS** |
| Gate 1 (gain) | `eq_gain >= +0.005` AND `rel_gain >= +1.0%` | `base = 0.139931`, `cue = 0.140411`, **`gain = -0.000481` (`-0.34%`)** | **FAIL** |
| Gate 2 (sign) | `beta_cue > 0` in `>= 5/7` LODO folds AND full fit | **`0/7` positive folds**, `full_beta_cue = -0.076385` | **FAIL** |
| Gate 3 (jackknife) | Delete-one-date jackknife `min_jk_gain > 0` | Range **`[-0.002096, +0.003679]`** (`5/7` negative) | **FAIL** |
| Gate 4 (rotation) | 1,000 within-tag cyclic rotations `p_rot < 0.05` | **`p_rot = 0.2777`** (`rot_mean = -0.002011`, `rot_p95 = +0.004145`) | **FAIL** |
| Gate 5a (placebo) | Pre-cue placebo (`ln(1 + arc_pre_5s)`) `< post_cue_gain` | `placebo_gain = -0.004334` (`-1.63%`, `beta = +0.015363`) | **PASS** |
| Gate 5b (later) | Held-out later-date `gain > 0` (when floor met) | Later floor met (`N = 93`, `28` cue=1, `6` mixed dates), **`later_gain = -0.000870` (`-0.52%`)** | **FAIL** |

In fact, the fitted cue coefficient has the **opposite sign** from the tested reorientation hypothesis in all `7/7` development folds (`beta_cue` from `-0.1247` to `-0.0061`, full-fit `-0.0764`), and raw cumulative arcs are slightly *smaller* after overlap entries than after non-overlap anchors (`cue=1`: mean `15.64 deg`, median `13.38 deg`; `cue=0`: mean `17.54 deg`, median `16.53 deg`, with a similar pre-cue gap: `16.51 deg` vs `18.92 deg`).

## Data accounting and exclusions

Loaded `S19A` (`3,933` rows; `102` cross-tag disputed wearer rows across `sw119a-sw119b`: `37`, `sw090a-sw090b`: `8`, `sw091a-sw091b`: `6` double-`Focal=1` matches). All 21 `S06` sensor files passed SHA-256 verification, radian range checks, and accelerometer gravity-norm checks (`0.85 <= median(||A||) <= 1.15`). Independent `S01` role cross-check matched `427/427` development anchors (`427` `S01_Whale=1`, `0` mismatch) and `121/121` development `cue=1` companion entries (`121` `S01_Whale!=1`, `0` mismatch).

### Development primary tags (7 dates)

| Tag | All | BlkF | Wear | Short | Disp | Cov | NoEx | Amb | Spac | Kept | Cue1 | Cue0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `sw106a` | 105 | 0 | 50 | 0 | 0 | 25 | 14 | 1 | 4 | 6 | 3 | 3 |
| `sw114b` | 50 | 0 | 28 | 0 | 0 | 0 | 13 | 0 | 7 | 8 | 2 | 6 |
| `sw119a` | 95 | 0 | 59 | 0 | 37 | 0 | 14 | 0 | 3 | 5 | 2 | 3 |
| `sw061b` | 1270 | 0 | 407 | 2 | 0 | 0 | 52 | 3 | 142 | 208 | 59 | 149 |
| `sw078a` | 182 | 0 | 70 | 0 | 0 | 0 | 11 | 1 | 19 | 39 | 8 | 31 |
| `sw085a` | 427 | 0 | 199 | 0 | 0 | 0 | 41 | 2 | 58 | 98 | 34 | 64 |
| `sw090a` | 333 | 0 | 142 | 0 | 8 | 0 | 43 | 2 | 26 | 63 | 13 | 50 |
| **TOTAL** | **2462** | **0** | **955** | **2** | **45** | **25** | **188** | **9** | **259** | **427** | **121** | **306** |

Descriptive raw angular path statistics on the `427` retained development anchors:
- `cue = 1` (`n = 121`): `arc_pre_5s` mean `16.51 deg` (med `14.63`), `arc_dur_1s` mean `4.41 deg`, `arc_post_5s` mean `15.64 deg` (med `13.38`), `net_post` mean `7.04 deg`.
- `cue = 0` (`n = 306`): `arc_pre_5s` mean `18.92 deg` (med `16.94`), `arc_dur_1s` mean `4.60 deg`, `arc_post_5s` mean `17.54 deg` (med `16.53`), `net_post` mean `8.27 deg`.

### Held-out later primary tags (7 dates)

| Tag | All | BlkF | Wear | Short | Disp | Cov | NoEx | Amb | Spac | Kept | Cue1 | Cue0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `sw091b` | 128 | 0 | 54 | 0 | 6 | 0 | 11 | 0 | 14 | 23 | 9 | 14 |
| `sw097a` | 44 | 0 | 15 | 0 | 0 | 0 | 4 | 0 | 4 | 7 | 2 | 5 |
| `sw100b` | 173 | 0 | 55 | 0 | 0 | 0 | 5 | 5 | 17 | 28 | 6 | 22 |
| `sw103a` | 134 | 0 | 47 | 0 | 0 | 0 | 13 | 0 | 10 | 24 | 8 | 16 |
| `sw115b` | 45 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 4 | 1 | 3 |
| `sw133b` | 157 | 157 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `sw134a` | 42 | 0 | 17 | 0 | 0 | 0 | 4 | 1 | 5 | 7 | 2 | 5 |
| **TOTAL** | **723** | **157** | **195** | **0** | **6** | **0** | **37** | **6** | **53** | **93** | **28** | **65** |

## Primary development LODO results (`lambda = 10.0`)

| Date | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain | Beta_cue |
|---|---:|---:|---:|---:|---:|---:|---:|
| `2014-04-16` | 6 | 3 | 3 | 0.133614 | 0.132386 | +0.001228 | -0.00609 |
| `2014-04-24` | 8 | 2 | 6 | 0.132302 | 0.133197 | -0.000895 | -0.07068 |
| `2014-04-29` | 5 | 2 | 3 | 0.187279 | 0.196101 | -0.008822 | -0.12473 |
| `2015-03-02` | 208 | 59 | 149 | 0.133147 | 0.130970 | +0.002177 | -0.07189 |
| `2015-03-19` | 39 | 8 | 31 | 0.136301 | 0.139523 | -0.003222 | -0.09727 |
| `2015-03-26` | 98 | 34 | 64 | 0.147401 | 0.145058 | +0.002343 | -0.07505 |
| `2015-03-31` | 63 | 13 | 50 | 0.109469 | 0.105643 | +0.003825 | -0.05964 |
| **Equal-date mean** | **427** | **121** | **306** | **0.139931** | **0.140411** | **-0.000481 (-0.34%)** | **-0.076385 (full)** |

- Equal-date raw-degree MAE: `base = 5.8123 deg`, `cue = 5.7868 deg`, saving `+0.0255 deg` (driven by negative `beta_cue`, i.e., predicting slightly *smaller* turning after overlap).
- **Delete-one-date jackknife** (refitting LODO without each date):
  - Omit `2014-04-16`: `-0.001389`
  - Omit `2014-04-24`: `-0.001169`
  - Omit `2014-04-29`: `+0.003679`
  - Omit `2015-03-02`: `-0.001710`
  - Omit `2015-03-19`: `+0.002415`
  - Omit `2015-03-26`: `-0.002067`
  - Omit `2015-03-31`: `-0.002096`
  - Range: `[-0.002096, +0.003679]`.
- **Within-tag cyclic rotation control (1,000 draws, `0.49 s` runtime):**
  `obs_gain = -0.000481`, `rot_mean = -0.002011`, `rot_p95 = +0.004145`, one-sided `p_rot = 0.2777`.

## Pre-cue placebo (`target = ln(1 + arc_pre_5s)`)

Using the 7 non-angular features (`depth`, `vspeed_5s`, `abs_pitch`, `b_clicks_1s`, `other_calls_15s`, `wearer_calls_15s`, `prior_a_clicking`) + `cue`:
- Equal-date MSE: `base = 0.266156`, `cue = 0.270490`, `gain = -0.004334 (-1.63%)`, full-fit `beta_cue = +0.015363`.
- Although `placebo_gain < post_cue_gain`, both are negative, showing no predictive value of `overlap_entry` either before or after `t_B1`.

## Held-out later-date transfer (frozen 7-date dev model)

| Date | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain |
|---|---:|---:|---:|---:|---:|---:|
| `2015-04-01` | 23 | 9 | 14 | 0.241632 | 0.243109 | -0.001477 |
| `2015-04-07` | 7 | 2 | 5 | 0.153655 | 0.165315 | -0.011659 |
| `2015-04-10` | 28 | 6 | 22 | 0.147790 | 0.146193 | +0.001598 |
| `2016-04-12` | 24 | 8 | 16 | 0.144624 | 0.148495 | -0.003871 |
| `2016-04-24` | 4 | 1 | 3 | 0.207319 | 0.196430 | +0.010889 |
| `2016-05-13` | 7 | 2 | 5 | 0.099871 | 0.100570 | -0.000699 |
| **Equal-date mean** | **93** | **28** | **65** | **0.165815** | **0.166685** | **-0.000870 (-0.52%)** |

## Planned sensitivities

| Sensitivity | N (Cue1) | MSE_base | MSE_cue | Gain | Full `beta_cue` |
|---|---:|---:|---:|---:|---:|
| Alternate dev tags (`DEV_ALT`) | 355 (108) | 0.248699 | 0.254611 | -0.005912 | -0.02193 |
| Alternate later tags (`LATER_ALT`, frozen dev model) | 85 (25) | 0.146711 | 0.149609 | -0.002898 | — |
| Finer `0.2 s` step arc — dev LODO | 427 (121) | 0.272591 | 0.278122 | -0.005531 | +0.00363 |
| Finer `0.2 s` step arc — later transfer | 93 (28) | 0.122578 | 0.122580 | -0.000001 | — |
| Settled wearers (`arc_pre_5s <= 20 deg`) | 290 (92) | 0.144943 | 0.130247 | +0.014696 | -0.17229 |
| IPI-verified distinct callers (`|dIPI| >= 0.15 ms`) | 363 (57) | 0.137375 | 0.137985 | -0.000610 | +0.05200 |
| Unspaced dev anchors | 686 (217) | 0.124533 | 0.123694 | +0.000839 | -0.11113 |
| Ridge `lambda = 1.0` | 427 (121) | 0.142450 | 0.143019 | -0.000569 | -0.08331 |
| Ridge `lambda = 10.0` (primary) | 427 (121) | 0.139931 | 0.140411 | -0.000481 | -0.07638 |
| Ridge `lambda = 50.0` | 427 (121) | 0.136451 | 0.137452 | -0.001001 | -0.06089 |
| Pre-B1 baseline (drop `during_arc_1s`) | 427 (121) | 0.172207 | 0.172026 | +0.000181 | -0.08978 |
| Immediate arc target `[t_B1, t_pred]` | 427 (121) | 0.254118 | 0.261706 | -0.007589 | -0.03961 |
| Strict clean entry (`prior_a_clicking == 0`) | 286 (112) | 0.153845 | 0.156595 | -0.002750 | -0.04934 |

Note on the settled-wearers subset (`arc_pre_5s <= 20 deg`, `gain = +0.014696`): its `beta_cue` is strongly **negative** (`-0.17229`), meaning it moves opposite to the planned positive-reorientation hypothesis (predicting *less* post-cue turning when an overlap occurs), and this pattern neither survives the primary full sample, alternate tags, finer 0.2 s resolution, IPI-verified distinct callers, nor held-out later dates. It is reported transparently as a planned sensitivity and is not used to rescue or reverse the failed primary verdict.

## Largest misses and wins (counterexamples with `S19A` row locators)

Because the fitted `beta_cue` is negative (`-0.0764`), the cue model systematically predicts slightly *smaller* cumulative turning on `cue = 1` anchors and slightly *larger* turning on `cue = 0` anchors.

- **Largest misses (cue hurt MSE most):**
  - `2015-03-26 sw085a` `row=1880` (`cue=1`, `A_row=1881`): `arc_pre=16.6`, `arc_post=49.9` (`net_post=49.2 deg`), `pred_b=18.0`, `pred_c=16.8`, `dSE=-0.13043`.
  - `2015-03-02 sw061b` `row=867` (`cue=1`, `A_row=868`): turn-and-return example where `arc_post=30.6 deg` while `net_post=6.6 deg`, yet cue model moved prediction downward (`pred_b=13.0 -> pred_c=12.4`, `dSE=-0.07839`).
  - `2015-03-02 sw061b` `row=860` (`cue=1`, `A_row=861`): `arc_pre=17.0`, `arc_post=29.2` (`net_post=28.7 deg`), `pred_b=19.2 -> pred_c=17.7`, `dSE=-0.06892`.
  - `2015-03-02 sw061b` `row=146` (`cue=0`): `arc_pre=22.7`, `arc_post=9.3` (`net_post=1.1 deg`), `pred_b=20.0 -> pred_c=20.9`, `dSE=-0.06380`.
- **Largest wins (cue helped MSE most):**
  - `2015-03-02 sw061b` `row=607` (`cue=1`, `A_row=608`): `arc_pre=12.5`, `arc_post=5.7` (`net_post=2.6 deg`), `pred_b=16.0 -> pred_c=15.0`, `dSE=+0.10924` (wearer stayed unusually steady after overlap).
  - `2015-03-26 sw085a` `row=1884` (`cue=1`, `A_row=1885`): `arc_pre=49.7`, `arc_post=10.4` (`net_post=8.9 deg`), `pred_b=21.7 -> pred_c=20.3`, `dSE=+0.08389`.
  - `2015-03-02 sw061b` `row=364` (`cue=1`, `A_row=365`): `arc_pre=14.5`, `arc_post=6.6` (`net_post=2.8 deg`), `pred_b=13.4 -> pred_c=12.5`, `dSE=+0.07583`.
  - `2015-03-31 sw090a` `row=2239` (`cue=1`, `A_row=2240`): `arc_pre=33.7`, `arc_post=20.7` (`net_post=7.0 deg`), `pred_b=38.3 -> pred_c=36.0`, `dSE=+0.06955`.

## Verification and claim limits

- **Self-tests (`score.py --selftest`):** Passed linear solver accuracy (`4.44e-16`), bit-for-bit zero future sensor leakage at both `10 Hz` and `12.5 Hz`, exact `90 deg` turn-and-return vs `0 deg` net-turn geometry, fast Schur-complement rotator exact parity (`6.94e-17`), synthetic planted `+15 deg` recovery (`gain = +0.08384`, `7/7` folds, `p_rot = 0.0050`), and synthetic shared-state null (`gain = +0.00056`, `p_rot = 0.1144`).
- **Independent checker (`check.py "$D"`):** Passed exact count equality (`disputed=102`, `dev=427/121/306`, `later=93/28`, all sensitivity counts) and `< 1e-6` parity across every primary, jackknife, placebo, transfer, and sensitivity metric (internal floating-point agreement `<= 1.4e-16` between Gaussian elimination and Cholesky).
- **Claim limits:** This null result retires the specific prediction that an overlapping companion coda predicts a larger 5-second cumulative 3D body-axis angular path length (`0.5 s` or `0.2 s` step) on these Dominica DTAG deployments. It does not exclude finer-scale non-body-axis responses (e.g., roll, acceleration/fluking, vertical speed, or acoustic responses outside the tested 5 s angular-path window), nor can it test whether a modest *stabilization* (negative `beta_cue`, hinted only in the settled-wearers subset) would replicate without a separate frozen test on independent recordings.

## Repeatable commands

```sh
python3 -I experiments/overlap-suite/iter03/score.py --selftest
python3 -I experiments/overlap-suite/iter03/score.py "$D" --details
python3 -I experiments/overlap-suite/iter03/check.py "$D"
```
