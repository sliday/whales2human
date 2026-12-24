# Report: Iteration 09 (`overlap-timing-dose`) — Tight Overlap Entry & Overlap Click Dose

- **Verdict (Primary cue `tight_entry` `[0.010, 0.350] s`):** **`FAILED (retire prediction)`** — Support floor passed (`4/7` mixed dates, `60` tight / `367` non-tight), but **all 6 gates failed** (`dev gain = -0.003715 (-0.96%)`, `0/7` positive `beta_cue` folds, full-fit `beta = -0.178588`, jackknife `[-0.011768, +0.009065]`, `p_rot = 0.5485`, placebo gain `+0.003132` > post-cue gain, later-date gain `-0.007126`).
- **Verdict (Secondary cue `overlap_click_dose = ln(1 + n_other_clicks_1s)`):** **`FAILED (retire prediction)`** — Support floor passed (`5/7` mixed dates, `121` dose>0 / `306` dose=0), but **all 6 gates failed** (`dev gain = -0.007643 (-1.98%)`, `0/7` positive `beta_cue` folds, full-fit `beta = -0.109222`, jackknife `[-0.014695, +0.005451]`, `p_rot = 0.6404`, placebo gain `+0.011380` > post-cue gain, later-date gain `-0.012716`).
- **Bottom line:** Iteration 1's null result was **not** caused by dilution of a rapid-entry (`0.010–0.350 s`) or click-dose response. Splitting the 121 overlapping dev entries into almost equal halves (`60` tight vs `61` late) or scaling by overlapping click count (`1–18` clicks arriving by `t_pred`) consistently **worsens** out-of-date 5 s body-turn forecasts and fits uniformly **negative** cue weights (`0/7` positive folds), reflecting a pre-existing calmer behavioral state already visible *before* `t_B1` (pre-cue placebo gain `+0.003132` for `tight_entry` and `+0.011380` for `overlap_click_dose`, both with negative `beta_cue`).

---

## 1. Anchor Counts & Descriptive Movement Breakdown

Exact anchor parity with Iteration 1 (`427` dev primary anchors, `93` later primary anchors; `102` cross-tag disputed wearer rows excluded; all 427/93 anchors have finite S06 acceleration `A` with verified `0.85 <= median(||A||) <= 1.15`).

### Development Primary (7 dates)
| Tag | Date | Kept | `overlap=1` | `tight_entry=1` | Late `(0.350,1.000]` | `overlap=0` | Mean clicks \| ov=1 | Max clicks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `sw106a` | 2014-04-16 | 6 | 3 | 1 | 2 | 3 | 5.00 | 6 |
| `sw114b` | 2014-04-24 | 8 | 2 | 0 | 2 | 6 | 2.00 | 2 |
| `sw119a` | 2014-04-29 | 5 | 2 | 1 | 1 | 3 | 2.50 | 3 |
| `sw061b` | 2015-03-02 | 208 | 59 | 31 | 28 | 149 | 2.78 | 6 |
| `sw078a` | 2015-03-19 | 39 | 8 | 5 | 3 | 31 | 3.25 | 8 |
| `sw085a` | 2015-03-26 | 98 | 34 | 15 | 19 | 64 | 4.24 | 18 |
| `sw090a` | 2015-03-31 | 63 | 13 | 7 | 6 | 50 | 2.69 | 5 |
| **TOTAL** | | **427** | **121** | **60** | **61** | **306** | **3.25** | **18** |

### Held-Out Later Primary (7 dates; `sw133b` has 0 eligible anchors)
| Tag | Date | Kept | `overlap=1` | `tight_entry=1` | Late `(0.350,1.000]` | `overlap=0` |
|---|---:|---:|---:|---:|---:|---:|
| `sw091b` | 2015-04-01 | 23 | 9 | 2 | 7 | 14 |
| `sw097a` | 2015-04-07 | 7 | 2 | 1 | 1 | 5 |
| `sw100b` | 2015-04-10 | 28 | 6 | 3 | 3 | 22 |
| `sw103a` | 2016-04-12 | 24 | 8 | 6 | 2 | 16 |
| `sw115b` | 2016-04-24 | 4 | 1 | 1 | 0 | 3 |
| `sw133b` | 2016-05-12 | 0 | 0 | 0 | 0 | 0 |
| `sw134a` | 2016-05-13 | 7 | 2 | 2 | 0 | 5 |
| **TOTAL** | | **93** | **28** | **15** | **13** | **65** |

### Descriptive Movement by Timing & Click Dose (Dev Primary, `N = 427`)
| Stratum | N | Pre-5s turn mean | During-1s turn mean | Post-5s turn mean (median) | Post-5s ODBA mean |
|---|---:|---:|---:|---:|---:|
| No overlap (`ov=0`) | 306 | 9.34° | 3.66° | 8.27° (6.20°) | 0.0380 g |
| Tight overlap (`0.010–0.350 s`) | 60 | 7.39° | 3.49° | 6.73° (5.45°) | 0.0337 g |
| Late overlap (`0.350–1.000 s`) | 61 | 6.40° | 3.13° | 7.34° (4.42°) | 0.0343 g |
| Dose 0 clicks | 306 | 9.34° | 3.66° | 8.27° (6.20°) | 0.0380 g |
| Dose 1–2 clicks | 61 | 6.39° | 3.59° | 6.67° (4.42°) | 0.0347 g |
| Dose 3–4 clicks | 34 | 6.74° | 2.83° | 8.26° (5.88°) | 0.0320 g |
| Dose 5+ clicks | 26 | 8.28° | 3.27° | 6.30° (4.18°) | 0.0351 g |

Notice the pre-cue pattern immediately: both tight and late overlapping entries—and all positive click-dose bins—occur during slightly **calmer** stretches (`pre_5s = 6.4–8.3°` vs `9.34°` for non-overlap) and show slightly **smaller** post-5s turns (`6.3–7.3°` vs `8.27°`) and lower post-5s ODBA (`0.032–0.035 g` vs `0.0380 g`).

---

## 2. Primary Cue Results: `tight_entry` (`[0.010, 0.350] s`)

### Development Primary LODO CV (`lambda = 10.0`)
| Date | N | `tight=1` | `tight=0` | `MSE_base` | `MSE_cue` | Gain (`base - cue`) | Fold `beta_cue` |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 6 | 1 | 5 | 0.293928 | 0.280540 | +0.013387 | -0.06203 |
| 2014-04-24 | 8 | 0 | 8 | 0.272222 | 0.288162 | -0.015940 | -0.18032 |
| 2014-04-29 | 5 | 1 | 4 | 0.575031 | 0.609720 | -0.034689 | -0.28981 |
| 2015-03-02 | 208 | 31 | 177 | 0.424120 | 0.423417 | +0.000703 | -0.19479 |
| 2015-03-19 | 39 | 5 | 34 | 0.225640 | 0.214392 | +0.011248 | -0.13234 |
| 2015-03-26 | 98 | 15 | 83 | 0.458833 | 0.470587 | -0.011754 | -0.23419 |
| 2015-03-31 | 63 | 7 | 56 | 0.446763 | 0.435728 | +0.011036 | -0.13505 |
| **Equal-date mean** | **427** | **60** | **367** | **0.385220** | **0.388935** | **-0.003715 (-0.96%)** | **Full: -0.178588 (std -0.060006)** |

- **Positive `beta_cue` folds:** `0/7` (all 7 folds negative).
- **Delete-one-date jackknife range:** `[-0.011768, +0.009065]` (5 of 7 omissions negative; omitting `2014-04-29` gives `+0.009065`, omitting `2015-03-31` gives `-0.011768`).
- **Within-tag cyclic rotation (1,000 draws, 1.37 s):** `obs = -0.003715`, `rot_mean = -0.003472`, `rot_p95 = +0.006701`, **`p_rot = 0.5485`**.
- **Pre-cue placebo (`target = prior_turn_5s`):** `base = 0.391823`, `cue = 0.388691`, **`gain = +0.003132 (+0.80%)`**, full-fit `beta = -0.217701` (larger MSE gain *before* the cue than after).
- **Held-out later dates (frozen 7-date dev model, later floor MET: 6 mixed dates, `15` tight / `78` non-tight):**
  `base = 0.483343`, `cue = 0.490469`, **`gain = -0.007126 (-1.47%)`** (gains by date: `2015-04-01: +0.002724`, `2015-04-07: -0.025846`, `2015-04-10: -0.004218`, `2016-04-12: +0.003434`, `2016-04-24: -0.005271`, `2016-05-13: -0.013577`).

---

## 3. Secondary Cue Results: `overlap_click_dose` (`ln(1 + n_other_clicks_1s)`)

### Development Primary LODO CV (`lambda = 10.0`)
| Date | N | `dose>0` | `dose=0` | `MSE_base` | `MSE_cue` | Gain (`base - cue`) | Fold `beta_cue` |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 6 | 3 | 3 | 0.293928 | 0.293820 | +0.000107 | -0.00019 |
| 2014-04-24 | 8 | 2 | 6 | 0.272222 | 0.262307 | +0.009915 | -0.10055 |
| 2014-04-29 | 5 | 2 | 3 | 0.575031 | 0.635137 | -0.060106 | -0.18891 |
| 2015-03-02 | 208 | 59 | 149 | 0.424120 | 0.438195 | -0.014074 | -0.13150 |
| 2015-03-19 | 39 | 8 | 31 | 0.225640 | 0.226762 | -0.001122 | -0.11203 |
| 2015-03-26 | 98 | 34 | 64 | 0.458833 | 0.458149 | +0.000684 | -0.12075 |
| 2015-03-31 | 63 | 13 | 50 | 0.446763 | 0.435668 | +0.011096 | -0.09258 |
| **Equal-date mean** | **427** | **121** | **306** | **0.385220** | **0.392862** | **-0.007643 (-1.98%)** | **Full: -0.109222 (std -0.074777)** |

- **Positive `beta_cue` folds:** `0/7` (all 7 folds negative).
- **Delete-one-date jackknife range:** `[-0.014695, +0.005451]` (6 of 7 omissions negative; only omitting `2014-04-29` turns slightly positive at `+0.005451`).
- **Within-tag cyclic rotation (1,000 draws, 1.40 s):** `obs = -0.007643`, `rot_mean = -0.005648`, `rot_p95 = +0.007326`, **`p_rot = 0.6404`**.
- **Pre-cue placebo (`target = prior_turn_5s`):** `base = 0.391823`, `cue = 0.380443`, **`gain = +0.011380 (+2.90%)`**, full-fit `beta = -0.147658` (strong pre-existing shared-state confound: higher overlap click dose correlates with *less* turning prior to `t_B1`).
- **Held-out later dates (frozen 7-date dev model, later floor MET: 6 mixed dates, `28` dose>0 / `65` dose=0):**
  `base = 0.483343`, `cue = 0.496059`, **`gain = -0.012716 (-2.63%)`** (hurts on 5 of 6 active later dates: `2015-04-01: -0.008799`, `2015-04-07: -0.012658`, `2015-04-10: -0.023897`, `2016-04-12: +0.020382`, `2016-04-24: -0.027441`, `2016-05-13: -0.023884`).

---

## 4. Gate Summary Table

| Gate | Requirement | `tight_entry` (Primary) | `overlap_click_dose` (Secondary) |
|---|---|---|---|
| Support floor | `>=4` mixed dates (`>=[3,3]`), `>=25` pos, `>=30` zero | **PASS** (`4/7`, `60/367`) | **PASS** (`5/7`, `121/306`) |
| Gate 1 (gain) | `eq_gain >= +0.005` AND `rel >= +1.0%` | **FAIL** (`-0.003715`, `-0.96%`) | **FAIL** (`-0.007643`, `-1.98%`) |
| Gate 2 (sign) | `beta > 0` in `>=5/7` folds AND full fit | **FAIL** (`0/7`, `-0.178588`) | **FAIL** (`0/7`, `-0.109222`) |
| Gate 3 (jackknife) | `min(jk_gain) > 0` | **FAIL** (`[-0.011768, +0.009065]`) | **FAIL** (`[-0.014695, +0.005451]`) |
| Gate 4 (rotation) | `p_rot < 0.05` (1,000 draws) | **FAIL** (`p = 0.5485`) | **FAIL** (`p = 0.6404`) |
| Gate 5a (placebo) | `placebo_gain < eq_gain` | **FAIL** (`+0.003132 > -0.003715`) | **FAIL** (`+0.011380 > -0.007643`) |
| Gate 5b (later) | `later_gain > 0` (when floor met) | **FAIL** (`-0.007126`, floor met) | **FAIL** (`-0.012716`, floor met) |
| **VERDICT** | | **`FAILED (retire prediction)`** | **`FAILED (retire prediction)`** |

---

## 5. Planned Sensitivities

| Sensitivity | `tight_entry`: Base / Cue / Gain / Beta | `overlap_click_dose`: Base / Cue / Gain / Beta |
|---|---|---|
| 1. Within `overlap_entry == 1` only (`n=121`, 7 dates, 60 tight / 61 late) | `0.340812 / 0.330138 / +0.010674 / -0.197405` (`0/7` pos folds) | `0.340812 / 0.336083 / +0.004729 / -0.161011` (`0/7` pos folds) |
| 2a. Alternate dev tags (`n=355`; 55 tight / 108 dose>0) | `0.440441 / 0.450070 / -0.009629 / +0.13446` | `0.440441 / 0.439689 / +0.000752 / +0.11605` |
| 2b. Alternate later tags (`n=85`; 17 tight / 25 dose>0) | `0.504865 / 0.510599 / -0.005733` | `0.504865 / 0.509625 / -0.004759` |
| 3a. `ODBA_post_5s` (12-feat base, `n=427`) | `0.240363 / 0.240064 / +0.000299 / -0.04186` | `0.240363 / 0.244969 / -0.004606 / -0.07160` |
| 3b. `ODBA_post_5s` (10-feat base, `n=427`) | `0.411178 / 0.413508 / -0.002330 / +0.00319` | `0.411178 / 0.419007 / -0.007828 / -0.01361` |
| 4. Unspaced dev anchors (`n=686`; 110 tight / 217 dose>0) | `0.351451 / 0.351683 / -0.000232 / -0.16737` | `0.351451 / 0.356152 / -0.004701 / -0.05096` |
| 5a. Ridge `lambda = 1.0` | `0.391396 / 0.395215 / -0.003819 / -0.17815` | `0.391396 / 0.399128 / -0.007732 / -0.11279` |
| 5b. Ridge `lambda = 10.0` (primary) | `0.385220 / 0.388935 / -0.003715 / -0.17859` | `0.385220 / 0.392862 / -0.007643 / -0.10922` |
| 5c. Ridge `lambda = 50.0` | `0.372928 / 0.375612 / -0.002684 / -0.17686` | `0.372928 / 0.379916 / -0.006989 / -0.09732` |
| 6a. Drop `during_turn_1s` (`target = y_post`) | `0.393485 / 0.398773 / -0.005289 / -0.15745` | `0.393485 / 0.401812 / -0.008327 / -0.10155` |
| 6b. Immediate turn `[t_B1, t_pred]` (9 pre-B1 feats) | `0.484919 / 0.490578 / -0.005659 / +0.17557` | `0.484919 / 0.483690 / +0.001229 / +0.06477` |

**Interpretation of sensitivities:**
- Even inside the `overlap_entry == 1` subset (`n = 121`), the fitted sign on both `tight_entry` (`beta = -0.197405`) and `overlap_click_dose` (`beta = -0.161011`) is **strictly negative in 7/7 folds** (tighter/denser overlaps associate with *smaller*, not larger, turns — opposite to the reorientation hypothesis), and switching to alternate dev tags flips `beta` to positive (`+0.13446` / `+0.11605`) while failing to produce gain (`-0.009629` / `+0.000752`), confirming instability rather than a consistent negative/steadying effect either.
- `ODBA_post_5s` shows zero meaningful gain (`+0.000299` for `tight_entry`, `-0.004606` for `overlap_click_dose` with the 12-feature baseline), ruling out a stroking/acceleration response that missed body-axis rotation.
- Dropping `during_turn_1s` does not rescue post-5s prediction, and predicting `during_turn_1s` directly yields negative gain for `tight_entry` (`-0.005659`) and negligible gain (`+0.001229`) for `overlap_click_dose`.

---

## 6. Counterexamples (Largest Misses & Wins, `S19A` Row Locators)

Because both models fit a negative `beta_cue`, their largest misses occur when tight/high-dose overlaps are followed by large turns, while their largest wins occur when tight/high-dose overlaps happen during near-straight gliding:
- **Largest `tight_entry` misses (cue hurt most):**
  - `2015-03-02` `sw061b` row `394` (`tight=1`, `lag=0.226 s`, `nclk=4`): `pre=15.2°`, `post=53.9°`; baseline predicted `9.1°`, cue pulled down to `7.1°` (`dSE = -0.78234`).
  - `2015-03-26` `sw085a` row `1888` (`tight=1`, `lag=0.129 s`, `nclk=5`): `pre=5.3°`, `post=13.2°`; baseline `4.2°` vs cue `3.4°` (`dSE = -0.39255`).
  - `2015-03-02` `sw061b` row `586` (`tight=1`, `lag=0.101 s`, `nclk=4`): `pre=6.5°`, `post=12.5°`; baseline `2.6°` vs cue `2.2°` (`dSE = -0.33572`).
- **Largest `overlap_click_dose` wins vs misses:**
  - Largest win: `2015-03-26` `sw085a` row `1672` (`tight=1`, `nclk=16`, `lag=0.316 s`): `post=1.4°`; baseline `6.0°` vs cue `4.3°` (`dSE = +0.51062`), and row `1677` (`nclk=18`, `lag=0.184 s`): `post=2.2°`, `dSE = +0.35129` — dense chorusing bouts where the wearer stayed almost straight.
  - Largest miss: `2015-03-02` `sw061b` row `473` (`ov=0`, `nclk=0`): `post=4.9°`; baseline `15.8°`, cue pushed up to `19.2°` (`dSE = -0.41347`).

---

## 7. Independent Verification & Claim Limits

- **Self-tests (`score.py --selftest`):** Passed all assertions — linear solver max error `4.44e-16`, bit-for-bit zero future leakage on `p`, `pitch`, `head`, `A`, and clicks `> t_pred`, exact `0.350 s` boundary check, fast cyclic-rotation engine parity error `8.33e-17` vs full LODO, recovery of planted `+12°` (`tight_entry`) and `+7*dose°` (`overlap_click_dose`) effects (`7/7` folds, `p_rot = 0.0050`), and shared-state null rejection for both cues.
- **Independent checker (`check.py`):** Zero shared imports with `score.py` or `overlap_turn.py`; independent MAT v5 parser (including column-major `A` with verified `median(||A||) in [0.85, 1.15]`), exact `Decimal` timeline comparisons, and Cholesky factorization for SPD ridge normal equations. **All 48 checks passed** with exact integer count parity and max float rounding difference `4.85e-07` (`< 1e-6`) across dev/later counts, primary/secondary scores, jackknife ranges, placebos, held-out later transfer, and all sensitivities.
- **Claim limits:** This null applies to 3D body-axis reorientation over `[t_pred, t_pred + 5.0 s]` (and 5 s ODBA / 1 s immediate turn) following companion coda overlaps (`0.010–0.350 s` tight entries and 1 s click counts) in the reused Dominica `S19A`/`S06` dataset. It does not rule out finer sub-second acoustic adjustments, longer-horizon group trajectory changes beyond 5 s, or directional turns defined relative to the companion's bearing (unmeasured on single-whale DTAGs).

### Reproducible Commands
```sh
python3 -I experiments/overlap-suite/iter09/score.py --selftest
python3 -I experiments/overlap-suite/iter09/score.py "$D" --details
python3 -I experiments/overlap-suite/iter09/check.py "$D"
```
