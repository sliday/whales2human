# Report (Iteration 08 — `reverse-causality`): Exploratory follow-up on pre-call kinematic steadiness and companion overlap entry (open lead)

## Verdict

- **Primary model (`Baseline + prior_turn_5s`, 6 features, strictly `<= t_B1`, `lambda = 10.0`):** **`OPEN LEAD (exploratory follow-up on seen 427 calls)`** — passes all **6/6** local gates, but was prompted by Iteration 1's placebo result on the same 427 calls (not a prospective confirmation) and fails Holm-Bonferroni multiple-test correction across the suite (`p_holm = 1.000` in `M = 62`, `0.140` in `M = 4`).
- **Secondary model (`Baseline + 3-feature steadiness`: `prior_turn_5s`, `prior_path_5s`, `prior_odba_5s`, 8 features):** **`FAILED`** — improves development CV Brier more (`+0.006913`, `+3.26%`, `p_rot = 0.0340`), but fails Gate 3 (collinearity with `prior_path_5s` flips `beta_prior_turn` positive in `7/7` folds) and fails Gate 6 by overfitting held-out later dates (`-0.008113` Brier gain).
- **Mechanistic qualification & strict claim limits:** Pre-call steadiness outperforms the symmetric post-call future placebo (`post_turn_5s` over `[t_B1 + 1.0, t_B1 + 6.0]`) and retains incremental value controlling for `post_turn_5s`. However, four major caveats bound any biological claim:
  1. **Shallow-only confinement:** The effect is strong in shallow water (`depth <= 20.0 m`: Brier gain `+0.007276`, `beta = -0.5259`) and **vanishes completely in deeper water** (`depth > 20.0 m`: Brier gain `-0.006989`, `beta = -0.0169`).
  2. **IPI-verified distinct-caller attenuation:** Restricting `Y = 1` to overlaps with `|median_IPI(A) - median_IPI(B)| >= 0.15 ms` (`57/121` overlaps) collapses the gain nearly to zero (`+0.000126`, `beta = -0.1474`).
  3. **Fragile later-date transfer:** Although equal-date later transfer passes (`+0.003276` Brier, `+0.01365 bits`, equal-date AUC `0.7193 -> 0.7738`), positive Brier gains occur on only **2 of 6** active later dates (`2015-04-07`, `2016-04-12`), pooled later AUC drops slightly (`0.7341 -> 0.7082`), and alternate later tags (`LATER_ALT`) transfer negatively (`-0.002002`).
  4. **Reused exploratory dataset:** These Dominica recordings (`S19A`, `S06`) were already examined in Iteration 1 and prior studies; this cannot count as independent biological replication.

## Anchor set reconciliation & descriptive kinematics

Exact parity with Iteration 1's anchor set was verified across all exclusions and both implementations:
- **Development primary (7 dates):** `N = 427` retained anchors (`121` overlap `Y = 1`, `306` non-overlap `Y = 0`), `5/7` dates with `>= 3` of each class (support floor PASS).
- **Held-out later primary (7 tags, 6 active dates; `sw133b` has 0 `Focal == 1` rows):** `N = 93` retained anchors (`28` overlap `Y = 1`, `65` non-overlap `Y = 0`), `6/6` active dates contain both classes (transfer floor PASS).

Descriptive kinematics on development primary (`N = 427`):

| Outcome group | `N` | `prior_turn_5s` mean (med) | `post_turn_5s` mean (med) | `prior_odba_5s` mean | `post_odba_5s` mean | `depth_b1` med | `other_calls_15s` mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Y = 1` (overlapped) | 121 | `6.89°` (`5.06°`) | `7.04°` (`4.86°`) | `0.1021 g` | `0.0921 g` | `16.8 m` | `3.03` |
| `Y = 0` (non-overlapped) | 306 | `9.34°` (`6.60°`) | `8.27°` (`6.20°`) | `0.1323 g` | `0.1297 g` | `15.0 m` | `3.04` |

## Primary & secondary development LODO CV (`lambda = 10.0`)

### Primary model: `Baseline + prior_turn_5s` (6 features, strictly `<= t_B1`)

| Date | `N` | `Y1` | `Y0` | `Brier_base` | `Brier_mod` | `Brier_gain` | `LL_gain` (bits) | `AUC_base` | `AUC_mod` | `beta_prior_turn` (raw) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `2014-04-16` | 6 | 3 | 3 | `0.253824` | `0.240466` | `+0.013358` | `+0.04274` | `0.6667` | `1.0000` | `-0.29654` |
| `2014-04-24` | 8 | 2 | 6 | `0.173878` | `0.169505` | `+0.004373` | `+0.01771` | `0.7500` | `0.7500` | `-0.51650` |
| `2014-04-29` | 5 | 2 | 3 | `0.268818` | `0.263201` | `+0.005618` | `+0.01630` | `0.5000` | `0.3333` | `-0.48918` |
| `2015-03-02` | 208 | 59 | 149 | `0.200640` | `0.198080` | `+0.002560` | `+0.00897` | `0.5854` | `0.6123` | `-0.41432` |
| `2015-03-19` | 39 | 8 | 31 | `0.168745` | `0.167195` | `+0.001550` | `+0.00463` | `0.6048` | `0.5806` | `-0.50958` |
| `2015-03-26` | 98 | 34 | 64 | `0.227355` | `0.222214` | `+0.005141` | `+0.01632` | `0.6218` | `0.6103` | `-0.47839` |
| `2015-03-31` | 63 | 13 | 50 | `0.190914` | `0.192177` | `-0.001263` | `-0.01315` | `0.4446` | `0.4985` | `-0.55332` |
| **Equal-date mean** | **427** | **121** | **306** | **`0.212025`** | **`0.207548`** | **`+0.004477` (`+2.11%`)** | **`+0.013361`** | **`0.5962`** | **`0.6264`** | **Full: `-0.48400`** |

- **Pooled out-of-fold AUC:** `0.5586 -> 0.6028` (`+0.0442`).
- **Full-fit standardized coefficients (`max ||grad|| = 4.63e-11`):** `intercept = -0.83225`, `depth_b1 = -0.58738`, `vspeed_pre_5s = +0.06594`, `abs_pitch_b1 = +0.52718`, `other_calls_15s = -0.11600`, `wearer_calls_15s = +0.17706`, **`prior_turn_5s = -0.31371`** (`raw = -0.48400`).
- **Negative `beta_prior_turn` folds:** **`7/7`**.
- **Positive Brier gain dates:** **`6/7`** (only `2015-03-31` is negative at `-0.001263`, while its AUC rises `0.4446 -> 0.4985`).
- **Delete-one-date jackknife (refitting completely without each omitted date):**
  - Omit `2014-04-16`: `+0.002810`; omit `2014-04-24`: `+0.004690`; omit `2014-04-29`: `+0.002221`; omit `2015-03-02`: `+0.004110`; omit `2015-03-19`: `+0.004141`; omit `2015-03-26`: `+0.003227`; omit `2015-03-31`: `+0.006356`.
  - **Jackknife range:** **`[+0.002221, +0.006356]`** (all 7 omitted-date refits stay positive and above `+0.002`).
- **Within-tag cyclic rotation control (`1,000` draws, `10.43 s`):**
  - Observed Brier gain `+0.004477` vs rotation mean `-0.003370`, 95th percentile `+0.003171`, one-sided **`p_rot = 0.0350`** (`< 0.05`).

### Secondary model: `Baseline + 3-feature steadiness` (`prior_turn_5s`, `prior_path_5s`, `prior_odba_5s`)

- **Equal-date LODO Brier:** `0.212025 -> 0.205112`, gain **`+0.006913` (`+3.26%`)**; **Log-loss gain:** `+0.022479 bits`; **Equal-date AUC:** `0.5962 -> 0.6515`; **Pooled AUC:** `0.5586 -> 0.6225`.
- **Jackknife range:** `[+0.004977, +0.010028]`; **Cyclic rotation (`1,000` draws):** `rot_mean = -0.006611`, `rot_p95 = +0.005312`, `p_rot = 0.0340`.
- **Collinearity sign flip (Gate 3 FAIL):** Full-fit extra betas `raw = [+0.12026, -0.80490, -0.23218]`, `std = [+0.07795, -0.42148, -0.12321]`. Because `prior_path_5s` (peak 5 s excursion) strongly dominates `prior_turn_5s`, `beta_prior_turn` flips slightly positive in `7/7` folds (`0/7` negative).
- **Transfer failure (Gate 6 FAIL):** Held-out later-date Brier gain drops to **`-0.008113` (`-4.27%`)**, log-loss gain `-0.015716 bits`, pooled AUC `0.7341 -> 0.6341`.

## Held-out later-date transfer (`N = 93`, `28/65`, 6 active dates)

Frozen 7-date development Primary (`+ prior_turn_5s`) model scored once:

| Date | Tag | `N` | `Y1` | `Y0` | `Brier_base` | `Brier_mod` | `Brier_gain` | `LL_gain` (bits) | `AUC_base` | `AUC_mod` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `2015-04-01` | `sw091b` | 23 | 9 | 14 | `0.243963` | `0.244714` | `-0.000751` | `-0.00219` | `0.4841` | `0.4841` |
| `2015-04-07` | `sw097a` | 7 | 2 | 5 | `0.196557` | `0.176950` | `+0.019608` | `+0.06216` | `0.9000` | `1.0000` |
| `2015-04-10` | `sw100b` | 28 | 6 | 22 | `0.163959` | `0.164549` | `-0.000590` | `+0.00028` | `0.8485` | `0.8030` |
| `2016-04-12` | `sw103a` | 24 | 8 | 16 | `0.199716` | `0.188933` | `+0.010783` | `+0.03973` | `0.7500` | `0.7891` |
| `2016-04-24` | `sw115b` | 4 | 1 | 3 | `0.185373` | `0.187870` | `-0.002496` | `+0.00010` | `0.3333` | `0.6667` |
| `2016-05-13` | `sw134a` | 7 | 2 | 5 | `0.149587` | `0.156482` | `-0.006896` | `-0.01818` | `1.0000` | `0.9000` |
| **Equal-date mean** | **6 dates** | **93** | **28** | **65** | **`0.189859`** | **`0.186583`** | **`+0.003276` (`+1.73%`)** | **`+0.013652`** | **`0.7193`** | **`0.7738`** |

Pooled later-date AUC: `0.7341 -> 0.7082`. Only 2 of 6 individual dates (`2015-04-07` and `2016-04-12`) show positive Brier gain (though 4 of 6 show positive log-loss gain), making later-date transfer positive on the frozen equal-date gate yet visibly concentrated in two dates.

## Crucial rival diagnostic: Future placebo (`post_turn_5s` over `[t_B1 + 1.0, t_B1 + 6.0]`)

To separate a specific pre-call kinematic precondition from a symmetric steady bout state spanning both before and after the call:

| Model (on dev `N = 427`, later `N = 93`) | Dev Brier gain | Dev LL gain (bits) | Dev `p_rot` | Full `beta_std` | Later Brier gain |
|---|---:|---:|---:|---:|---:|
| **Primary: `Base + prior_turn_5s`** | **`+0.004477` (`+2.11%`)** | **`+0.013361`** | **`0.0350`** | **`-0.3137`** | **`+0.003276`** |
| Future placebo: `Base + post_turn_5s` | `-0.008443` (`-3.98%`) | `-0.026469` | `0.9740` | `-0.2189` | `-0.001376` |
| Future placebo 3-feat (`post turn/path/odba`) | `-0.009237` (`-4.36%`) | `-0.04612` | — | `[+0.023, -0.208, -0.226]` | `-0.000675` |
| Joint: `Base + prior_turn_5s + post_turn_5s` | `-0.004707` (`-2.22%`) | `-0.01621` | — | `(-0.2708, -0.1432)` | — |
| Incremental `prior_turn_5s` over `Base + post_turn_5s` | **`+0.003736`** | **`+0.01026`** | — | `-0.2708` | — |
| Incremental `post_turn_5s` over `Base + prior_turn_5s` | `-0.009184` | `-0.02957` | — | `-0.1432` | — |

**Nuanced reading of the rival diagnostic:**
- Headline metrics strongly favor `prior_turn_5s` over `post_turn_5s`: `prior_turn_5s` has a larger standardized effect (`-0.314` vs `-0.219`, and nearly 2x larger in the joint model `-0.271` vs `-0.143`), adds `+0.003736` incrementally over `post_turn_5s`, passes cyclic rotation (`p = 0.0350` vs `0.9740`), and transfers positively to later dates (`+0.003276` vs `-0.001376`).
- **Important outlier transparency:** `post_turn_5s`'s large negative equal-date dev Brier gain (`-0.008443`) is heavily dragged down by a single 5-anchor date (`2014-04-29`: `-0.073132`). On the remaining 6 development dates, `post_turn_5s` has positive Brier gain on 5 of 6 dates (`+0.00208`, `+0.00082`, `-0.00313`, `+0.00322`, `+0.00633`, `+0.00472`, average `+0.00234`) and `r(prior_turn_5s, post_turn_5s) = +0.4493`. Thus, there **is** a correlated steady-bout-state background spanning the call, with steadiness peaking more strongly and predictively **before** `t_B1` than after `t_B1 + 1 s`.

## Frozen plan gates summary

| Gate | Requirement | Primary (`+ prior_turn_5s`) | Secondary (`+ 3-feat`) |
|---|---|---|---|
| 1. Support floor | `>= 4` mixed dates (`>=3`/`>=3`), `>=30` each | **PASS** (`427`: `121/306`, `5/7` mixed) | **PASS** |
| 2. CV Brier gain | `>= +0.002` AND rel `>= 1.0%` | **PASS** (`+0.004477`, `+2.11%`) | **PASS** (`+0.006913`, `+3.26%`) |
| 3. Sign consistency | `beta_prior_turn < 0` in `>= 5/7` folds & full fit | **PASS** (`7/7` folds, full `-0.48400`) | **FAIL** (`0/7` folds, full `+0.12026`) |
| 4. Jackknife | All 7 leave-one-date refits `> 0` | **PASS** (`[+0.002221, +0.006356]`) | **PASS** (`[+0.004977, +0.010028]`) |
| 5. Cyclic rotation | 1,000 within-tag shifts `p_rot < 0.05` | **PASS** (`p_rot = 0.0350`) | **PASS** (`p_rot = 0.0340`) |
| 6. Later-date transfer | Frozen model Brier gain `> 0` on later dates | **PASS** (`+0.003276`) | **FAIL** (`-0.008113`) |

## Planned sensitivities

| Sensitivity | `N` (`Y1`) | `+ prior_turn_5s` Brier gain (`beta_raw`) | `+ 3-feat` Brier gain | Note |
|---|---:|---:|---:|---|
| Single feature `+ prior_turn_5s` | 427 (121) | `+0.004477` (`-0.4840`) | — | Later: `+0.003276` (only feature transferring `+`) |
| Single feature `+ prior_path_5s` | 427 (121) | `+0.008570` (`-0.8405`) | — | Later: `-0.005548` (fails transfer) |
| Single feature `+ prior_odba_5s` | 427 (121) | `+0.004714` (`-0.6196`) | — | Later: `-0.005196` (fails transfer) |
| Alternate dev tags (`DEV_ALT`) | 355 (108) | `+0.002037` (`-0.2655`) | `-0.004461` | Primary stays positive; 3-feat fails |
| Alternate later tags (`LATER_ALT`) | 85 (25) | `-0.002002` | `-0.013721` | Frozen primary model negative on alt later tags |
| Shallow (`depth <= median 15.4 m`) | 214 (52) | `+0.003249` (`-0.3580`) | `+0.007728` | Positive in shallow water |
| Deep (`depth > median 15.4 m`) | 213 (69) | `-0.002348` (`-0.3529`) | `-0.002483` | Negative CV gain in deeper half |
| **Shallow (`depth <= 20.0 m`)** | **267 (68)** | **`+0.007276` (`-0.5259`)** | **`+0.013732`** | **Strongest regime (surface socializing)** |
| **Deep (`depth > 20.0 m`)** | **160 (53)** | **`-0.006989` (`-0.0169`)** | **`-0.015674`** | **Effect vanishes completely below 20 m** |
| Unspaced dev anchors | 686 (217) | `+0.010447` (`-0.6875`) | `+0.012627` | Unspaced later `+turn`: `-0.005478` |
| `lambda = 1.0` / `10.0` / `50.0` | 427 (121) | `+0.004807` / `+0.004477` / `+0.001406` | `+0.003039` / `+0.006913` / `+0.006728` | Smooth monotonic shrinkage |
| Clean entry (`prior_a_clicking = 0`) | 286 (112) | `+0.003130` (`-0.4780`) | `+0.004964` | Persists when no prior A coda crosses `t_B1` |
| **IPI-verified `Y = 1` (`\|dIPI\| >= 0.15 ms`)** | **363 (57)** | **`+0.000126` (`-0.1474`)** | **`+0.000558`** | **Collapses nearly to zero on distinct-IPI subset** |

## Counterexamples (largest misses and wins on Primary `+ prior_turn_5s`)

- **Largest misses (steadiness model hurt Brier most):**
  - `2015-03-26` `sw085a` `S19A` row `1884` (`Y = 1`, `depth = 8.7 m`): wearer turned `49.3°` pre-call yet was still overlapped (`p: 0.2742 -> 0.1309`, `dBrier = -0.22863`).
  - `2015-03-31` `sw090a` `S19A` rows `2269` (`depth = 140.4 m`, `pre = 0.7°`) and `2273` (`depth = 151.7 m`, `pre = 1.3°`): deep, very steady wearers with `Y = 0` (`dBrier = -0.18763` and `-0.16263`), directly illustrating why the model fails below `20 m` where whales glide steadily without being overlapped.
  - `2015-03-26` `sw085a` `S19A` row `1663` (`Y = 0`, `depth = 4.1 m`, `pre = 0.3°`, `dBrier = -0.15070`) and row `1669` (`Y = 1`, `depth = 3.1 m`, `pre = 23.6°`, `dBrier = -0.14089`).
- **Largest wins (steadiness model helped Brier most):**
  - `2015-03-26` `sw085a` `S19A` rows `1703`, `1687`, `1835`, `1529`, `1701` (`Y = 1`, shallow `15.2–18.5 m`, `pre = 0.6°–2.0°`, `dBrier = +0.1449` to `+0.2181`): calm, steady near-surface whales whose codas were overlapped.
  - `2015-03-19` `sw078a` `S19A` row `1416` (`Y = 0`, `depth = 18.2 m`, `pre = 96.9°`, `p: 0.4486 -> 0.1857`, `dBrier = +0.16673`): sharply turning shallow whale not overlapped.

## Verification & independent parity

1. `score.py --selftest` passed all four checks before scoring real data:
   - IRLS/Newton convergence (`||grad|| = 2.38e-15`, central finite-difference gradient `2.84e-08`).
   - Bit-for-bit zero future sensor (`p`, `pitch`, `head`, `A`) and click leakage strictly after `t_B1` at both `10 Hz` and `12.5 Hz`.
   - Planted prospective steadiness (`beta_turn = -1.2`) recovery (`Brier gain = +0.02289`, `7/7` negative folds, `p_rot = 0.0050`).
   - Shared-confounder null rejection (`Brier gain = -0.00032`, `p_rot = 0.3682`).
2. `check.py` (completely independent MATLAB v5 stream walker, exact `Decimal` timestamps, and row-oriented Cholesky-factorized damped Newton solver, zero shared code) matched every integer count (`427`, `93`, `355`, `85`, `686`) exactly and matched all **27/27** primary, secondary, jackknife, future-placebo, sensitivity, and later-date transfer metrics within `< 5e-7`.

## Repeatable commands

```sh
python3 -I experiments/overlap-suite/iter08/score.py --selftest
python3 -I experiments/overlap-suite/iter08/score.py "$D" --details
python3 -I experiments/overlap-suite/iter08/check.py "$D"
```
