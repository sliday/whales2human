# `sel90 − ppeak` Window-Censoring Audit & Amplitude-Controlled Audit of `T-2513` (`S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-sel90-window-censoring`
**Frozen plan commit (before scoring):** `f5781528c5` ([plan.md](../../experiments/norway-sel90-window-censoring/plan.md))
**Stage:** Stage 3 (within-whale biosonar / detector-timing & integration-window audit; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Verdicts:** **`VERDICT_CENSORING: SCALE_INVARIANT_DURATION_COUPLING`** · **`VERDICT_T2513_AUDIT: T2513_MIXED_OR_INCONCLUSIVE`**

## Questions

Following [`research/norway-plateau-recharge-vs-doublets`](https://github.com/sliday/whales2human/tree/research/norway-plateau-recharge-vs-doublets) (`c8f414fc4a`, `HYBRID_TIME_WALK_AND_RECHARGE`: `tw_est = +5.5706 ms/10 dB`, `γ_sum = +3.3634 ms/10 dB`, with `sel90` dominating `ppeak`), we ran two frozen audits on `S101B × S243C`:

1. **Part 1 (`dur_proxy = sel90 − ppeak`):** Does shorter `ICI_next` truncate the `sel90` energy integration window (`α_next > 0`, `α_asym > 0`), and does that slope collapse at long ICIs (`40–250 ms`) where the next click falls outside the integration window?
2. **Part 2 (Amplitude/energy-controlled audit of [`T-2513`](buzz-phase-continuity.md)):** Because `S243C` carries a `~5.6 ms / 10 dB` trigger time-walk (`~7.9 ms / 10 dB` on `sel90`), does `T-2513`'s `+0.03068` disjoint-half short–long alternation phase agreement survive within-half linear residualization against both endpoint `ppeak` and `sel90`?

## Inputs & Checksums

- **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`Data_Sheet_1.ZIP`, SHA-256 `2b11e1a8…`): `IsojunnoMiller_2018_btab.csv` (`3,715` buzzes).
- **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): `28` `C_table_*.mat` files (`sfromtot`, `ppeak`, `sel90`, `clipped`).
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1** (`experiment_clean.RData`, `22da2fa0…`): primitive XDR `first_son` timestamps only for `G1`; no R objects loaded.
- Derived summaries only; zero raw rows or source locators redistributed. Exploratory reanalysis of previously studied `S101B`/`S243C` encounters (zero new encounters, zero listener claim).

## Part 1 — `dur_proxy = sel90 − ppeak` (`SCALE_INVARIANT_DURATION_COUPLING`)

`3,715` `btab.csv` buzzes → `24` segmentation fails, `96` `< 30` qualifying interior quintuples → **`3,595` buzzes (`28/28` tags, `23` dates, `1,607,171` interior plateau quintuples; `2,542` `pre-SON`, `1,884` `filtBool1 == TRUE`)**.

### Test 1A-i · Direct `dur_proxy` Regression (plateau `[0.005, 0.15] s`, jump-clean)

| Predictor | Equal-tag mean [95% CI] | Sign (`+/−`) | `p_tag` | `p_date` | LODO range |
| --- | --- | --- | --- | --- | --- |
| **`α_prev` (`∂dur_proxy / ∂log10(ICI_prev)`)** | **`−2.4272` `[−3.0499, −1.8048]`** | `1 / 27` | `0.0001` | `0.0001` | `[−2.569, −2.309]` |
| **`α_next` (`∂dur_proxy / ∂log10(ICI_next)`)** | **`+3.0061` `[+2.3313, +3.6854]`** | **`26 / 2`** | `0.0001` | `0.0001` | `[+2.845, +3.176]` |
| **`α_asym` (`α_next − α_prev`)** | **`+5.4333` `[+4.3679, +6.4369]`** | **`27 / 1`** | `0.0001` | `0.0001` | `[+5.226, +5.683]` |
| `α_ppeak` (`∂dur_proxy / ∂p_i`) | `−0.4774` `[−0.5138, −0.4402]` | `0 / 28` | `0.0001` | `0.0001` | `[−0.484, −0.471]` |
| `dur_mean` (`sel90 − ppeak`, dB) | `+6.0831` `[+5.5621, +6.6273]` | `28 / 0` | `0.0001` | `0.0001` | `[+5.933, +6.182]` |

### Test 1A-ii · Orthogonal `ppeak + dur_proxy` Time-Walk / Recharge (`ms / 10 dB`)

| Term | `γ_prev` [95% CI] | `γ_next` [95% CI] | `γ_sum` [95% CI] (`p_tag` / `p_date`) | `tw_est` [95% CI] (`+/−`) |
| --- | --- | --- | --- | --- |
| **`ppeak` (const. `dur_proxy`)** | `−7.7708` `[−9.5829, −6.2223]` | `+10.9071` `[+9.0321, +13.0423]` | **`+3.1363`** `[+0.5847, +5.3082]` (`0.0171` / `0.0413`) | **`+9.3389`** `[+7.9632, +10.8338]` (`28 / 0`) |
| **`dur_proxy` (const. `ppeak`)** | `−6.7929` `[−8.3693, −5.3364]` | `+9.0082` `[+6.8421, +11.2089]` | `+2.2153` `[−0.4300, +4.7173]` (`0.1210` / `0.1723`) | **`+7.9006`** `[+6.4358, +9.3187]` (`28 / 0`) |

Holding `ppeak` constant, `dur_proxy` carries almost the full **`+7.90 ms / 10 dB` trigger time-walk (`28/28` tags)** with a non-significant `span_2` residual (`+2.22 ms/10 dB, p_tag = 0.121`). Holding `dur_proxy` constant, `ppeak` carries **`+9.34 ms / 10 dB` time-walk (`28/28` tags)** and a marginal positive `span_2` residual (`+3.14 ms/10 dB, 22/28 pos, p_tag = 0.0171, p_date = 0.0413`).

### Test 1B · Full-Buzz ICI-Band Saturation (`[0.005, 0.250] s`, jump-clean)

| `ICI_next` Band | Buzzes / Quintuples | `α_prev` (`+/−`, `p_tag`) | `α_next` (`+/−`, `p_tag`) | `α_asym` (`+/−`) | `dur_mean` (dB) |
| --- | --- | --- | --- | --- | --- |
| **Short (`5–20 ms`)** | `2,174` / `710,828` | `−3.0209` (`1/27`, `0.0001`) | **`+3.1406`** (`22/6`, `0.0004`) | `+6.1614` (`25/3`) | `+6.2523` |
| **Med (`20–40 ms`)** | `3,560` / `1,114,461` | `−1.8399` (`0/28`, `0.0001`) | **`+3.6628`** (`26/2`, `0.0001`) | `+5.5027` (`28/0`) | `+5.8485` |
| **Long (`40–250 ms`)** | `2,139` / `110,407` | **`+0.1198`** (`13/15`, **`0.5723`**) | **`+2.0831`** (`25/3`, `0.0001`) | `+1.9633` (`24/4`) | `+5.9014` |

- **Paired within-tag contrasts (`28/28` tags):** `Δα_next_sl` (Short − Long) `= +1.0575 [−0.5885, +2.5821]` (`16/28` pos, `p_tag = 0.2085`, `p_date = 0.1790`); `Δα_next_sm = −0.5222` (`p_tag = 0.5551`); `Δα_next_ml = +1.5797 [+0.4426, +2.8212]` (`19/28` pos, `p_tag = 0.0155`, `p_date = 0.0156`).
- Because `α_next` remains strongly positive at `40–250 ms` (`+2.0831`, `66.3%` of Short, failing the frozen `< 50%` and `p_tag <= 0.01` saturation rules), the frozen verdict is **`SCALE_INVARIANT_DURATION_COUPLING`** rather than `WINDOW_CENSORING_CONFIRMED`. Notably, **`α_prev` vanishes completely at `40–250 ms`** (`−3.02 → −1.84 → +0.12, p = 0.572`), showing that short-range backward `ICI_prev` coupling decays away above `40 ms` while forward `ICI_next` coupling persists across the full buzz range.

### Guards `G1` & `G2` (Part 1A)

- **`G1` `pre-SON` (`2,542`b / `28`t):** `α_prev = −2.3066`, `α_next = +2.8288`, `α_asym = +5.1354`, `α_ppeak = −0.4718` (all `p_tag = p_date = 0.0001`). Orthogonal `tw_est_p = +9.5251`, `g_sum_p = +3.2754` (`p_tag = 0.0178, p_date = 0.0504`); `tw_est_d = +8.3579`, `g_sum_d = +2.3650` (`p_tag = 0.1397`).
- **`G2` `filtBool1 == TRUE` (`1,884`b / `28`t):** `α_prev = −3.2128`, `α_next = +4.0471`, `α_asym = +7.2599`, `α_ppeak = −0.5463` (all `p_tag = p_date = 0.0001`).
- **`G2` by `buzztype` (`filtBool1 == TRUE`):**
  - `shallow-sparse` (`703`b / `27`t): `α_next = +4.0564`, `α_asym = +6.9866` (`p = 0.0001`); `tw_est_p = +11.186`, `g_sum_p = +2.782` (`p = 0.065`); `tw_est_d = +9.804`, `g_sum_d = +2.059` (`p = 0.231`).
  - `mid-active` (`488`b / `24`t): `α_next = +1.4301` (`p_tag = 0.0115`), `α_asym = +4.8421` (`p = 0.0001`); `tw_est_p = +8.694`, `g_sum_p = −0.837` (`p = 0.546`); **`g_sum_d = −4.3841 [−7.0363, −1.8256]` (`5/24` pos, `p_tag = 0.0030`, `p_date = 0.0070`)** — flips negative!
  - `deep` (`557`b / `22`t): `α_next = +5.1288`, `α_asym = +7.9191` (`p = 0.0001`); `tw_est_p = +12.125`, `g_sum_p = +4.976` (`p_tag = 0.0103`); `tw_est_d = +10.041`, `g_sum_d = +3.855` (`p = 0.127`).
  - `deep-descent` (`136`b / `13`t): `α_next = +3.8615` (`p_tag = 0.0037`), `α_asym = +6.5955` (`p_tag = 0.0005`); `tw_est_p = +16.519`, `tw_est_d = +12.526`; `g_sum_p` / `g_sum_d` null (`p > 0.73`).

## Part 2 — Amplitude/Energy-Controlled Audit of `T-2513` (`T2513_MIXED_OR_INCONCLUSIVE`)

Exact reproduction of [`T-2513`](buzz-phase-continuity.md) on stored row order (`2,064,818` marks, `14,287` run cuts, `10,275` short runs, `78,350` edge marks, `66,210` tail marks, `8` level/clipping, `3,614` gap-gate → **`51,474` windows, `3,968` runs, `23` days, `6` years**): `score_raw = +0.03068324`, sign counts `[−1: 9,269, 0: 31,277, +1: 10,928]`, `T-2513` year-bootstrap CI `[+0.020302, +0.055972]` (exact match to published `+0.03068324`, `[+0.02030, +0.05597]`).

### Test 2A · Disjoint-Half Mark-Level Amplitude & Energy Parity (`±0.05 dB`, `51,474`w / `23`d)

| Series | Score [95% day CI] | Days (`+/−`) | `p_flip_upper` | `LOYO` range |
| --- | --- | --- | --- | --- |
| **`ppeak` parity** | **`+0.031446` `[+0.016873, +0.050700]`** | `18 / 5` | **`0.001`** | `[+0.02360, +0.03952]` |
| **`sel90` parity** | **`+0.032332` `[+0.015453, +0.055326]`** | `20 / 3` | **`0.001`** | `[+0.02461, +0.04175]` |
| `dur_proxy` parity | `+0.011388` `[+0.002972, +0.020017]` | `17 / 6` | `0.065` | `[+0.01074, +0.01262]` |

Disjoint-half alternation in raw `ppeak` (`+0.03145`) and `sel90` (`+0.03233`) is slightly **stronger** than `T-2513`'s timing agreement (`+0.03068`).

### Test 2B & `G3` · Within-Half OLS Residualization

| Subset | Estimator | Windows / Days | Mean [95% day CI] | `p_flip_upper` (`p_2s`) | Days (`+/−`) | `LODO` / `LOYO` |
| --- | --- | --- | --- | --- | --- | --- |
| **Primary** | `score_raw` | `51,474` / `23` | **`+0.030683`** `[+0.016611, +0.046801]` | `0.001` (`0.001`) | `20 / 3` | `[+0.02440, +0.03382]` / `[+0.02440, +0.03461]` |
| **Primary** | `score_resid_ppeak` | `51,474` / `23` | `+0.021164` `[+0.004184, +0.047413]` (`−31.0%`) | `0.003` (`0.003`) | `18 / 5` | `[+0.01024, +0.02373]` / `[+0.01063, +0.02591]` |
| **Primary** | `score_resid_both` | `51,474` / `23` | **`+0.018845`** `[+0.004038, +0.041890]` (`−38.6%`) | **`0.003`** (`0.005`) | `17 / 6` | `[+0.00924, +0.02155]` / `[+0.00952, +0.02211]` |
| **Primary** | `Δ_ppeak` | `51,474` / `23` | `−0.009519` `[−0.037511, +0.026534]` | `0.757` (`0.453`) | `8 / 15` | `[−0.02357, −0.00067]` / `[−0.02383, −0.00067]` |
| **Primary** | `Δ_both` | `51,474` / `23` | `−0.011838` `[−0.039124, +0.022052]` | `0.814` (`0.375`) | `5 / 18` | `[−0.02457, −0.00285]` / `[−0.02493, −0.00285]` |
| `G3` `omit_clean` | `score_raw` | `51,187` / `23` | `+0.030067` `[+0.016372, +0.045398]` | `0.001` (`0.001`) | `20 / 3` | `[+0.02419, +0.03313]` / `[+0.02419, +0.03371]` |
| `G3` `omit_clean` | `score_resid_both` | `51,187` / `23` | `+0.018849` `[+0.004155, +0.041952]` (`−37.3%`) | `0.003` (`0.003`) | `18 / 5` | `[+0.00923, +0.02155]` / `[+0.00926, +0.02251]` |
| `G3` `level_balanced` | `score_raw` | `25,591` / `22` | `+0.035152` `[+0.011345, +0.060782]` | `0.001` (`0.001`) | `14 / 8` | `[+0.02590, +0.03862]` / `[+0.02590, +0.04387]` |
| `G3` `level_balanced` | `score_resid_ppeak` | `25,591` / `22` | `+0.013891` `[+0.001334, +0.028662]` (`−60.5%`) | `0.011` (`0.027`) | `16 / 6` | `[+0.00862, +0.01638]` / `[+0.00966, +0.01681]` |
| **`G3` `level_balanced`** | **`score_resid_both`** | `25,591` / `22` | **`+0.014025`** `[+0.000941, +0.026656]` (**`−60.1%`**) | `0.005` (`0.008`) | `14 / 8` | `[+0.01135, +0.01741]` / `[+0.01205, +0.01741]` |
| **`G3` `level_balanced`** | **`Δ_both`** | `25,591` / `22` | **`−0.021127`** `[−0.052710, +0.005445]` | `0.989` (**`0.016`**) | `7 / 15` | `[−0.02615, −0.00849]` / `[−0.03116, −0.00849]` |

- **Why `T2513_MIXED_OR_INCONCLUSIVE`:** Residualizing endpoint `ppeak` and `sel90` cuts `score_raw` by **`−38.6%`** (`+0.03068 → +0.01884`), placing it just below our frozen `+0.020` `SURVIVES` threshold yet still strictly above zero (`95% CI [+0.00404, +0.04189]`, `p_up = 0.003`, `min LOYO = +0.00952`), with a non-significant full-sample paired drop (`Δ_both = −0.01184, p_2s = 0.375`). On `T-2513`'s own `level_balanced` subset (`25,591`w, `22`d), linear control cuts the score by **`−60.1%`** (`+0.03515 → +0.01403`, **`Δ_both = −0.02113, p_2s = 0.016`**), yet `score_resid_both` remains positive (`p_up = 0.005`).
- **Numerical conditioning note:** Uncentered dB predictors (`~180 dB`) caused `cond(XtX) >= 1e10` on `80,916 / 102,948` half-windows (`ppeak`) and `99,020 / 102,948` (`both`), routing them cleanly to our SVD `np.linalg.lstsq` fallback (verified to `3.469e-18` against independent `check.py`).

### `G4` · Synthetic Calibration (`2,000` sequences per case, `SEED = 20261226`)

| Plant | Valid | `score_raw` | `score_resid_ppeak` | `score_resid_both` |
| --- | --- | --- | --- | --- |
| `true_alt_indep_amp` (`exp(±0.12)` + indep. `ppeak`/`sel90`) | `2,000` | `+1.0000` | `+1.0000` | **`+1.0000`** (`PASS >= 0.70`) |
| `pure_ppeak_timewalk` (`5 ms / 10 dB`, zero timing alt.) | `2,000` | `+1.0000` | **`0.0000`** | **`0.0000`** |

### Test 2C · Within-Half `d_gap` vs `d_p` / `d_s` / `d_dur` Correlation & Post-Hoc Tag Diagnostic

- **Pooled (`102,948` half-windows):** `r_gap_p = −0.2637` (H1 `−0.2830`, H2 `−0.2444`), `r_gap_s = −0.2739`, `r_gap_d = +0.1305`.
- **Equal-tag summary (`28` tags):** `r_gap_p` mean **`+0.0645`**, median **`+0.2498`** (**`18/28` pos**, `10/28` neg); `r_gap_s` mean `+0.0471`, median `+0.2142` (`18/28` pos); `r_gap_d` mean `−0.0236`, median `−0.0599` (`11/28` pos).
- **Post-hoc diagnostic (run after scoring `results.json` to explain the pooled-vs-tag sign flip):** The negative pooled correlation is driven by a small cluster of high-variance negative-`r` tags where loud clicks sit on the *short* gap (consistent with interleaved direct pulses + echoes or doublet interference):
  - `sw09_153a` (`n = 991`, **`r = −0.8794`**, `sd_dg = 0.1373`, `sd_dp = 2.9762 dB`)
  - `sw16_136a` (`n = 1,557`, **`r = −0.8688`**, `sd_dg = 0.0989`, `sd_dp = 2.0109 dB`)
  - `sw09_142a` (`n = 944`, **`r = −0.7172`**, `sd_dg = 0.0619`, `sd_dp = 1.0463 dB`)
  - `sw09_160a` (`n = 2,361`, **`r = −0.4739`**, `sd_dg = 0.0576`, `sd_dp = 1.3428 dB`)
  - In contrast, high-window smooth tags (e.g., `sw17_179a` `r = +0.3931`, `sw17_184a` `+0.3337`, `sw17_188a` `+0.3543`, `sw17_182a` `+0.4583`; `sd_dp = 0.34–0.46 dB`) show the opposite positive sign expected from forward recharge or trigger-early time-walk.

## Verification & Reproduction

- `test_score.py`: `4/4 OK` (`0.455s`).
- Independent `check.py` (zero imports from `score.py`, `np.partition` rolling median, `np.linalg.lstsq`): **`MAX ABS DIFF: 3.419e-14`** across all 9 checks (`n_windows` `0.000e+00`, `score_raw` `6.939e-18`, `score_resid_ppeak` `0.000e+00`, `score_resid_both` `3.469e-18`, `r_gap_p` `1.221e-15`, `a_prev` `3.997e-15`, `a_next` `3.419e-14`, `a_next_short` `2.176e-14`, `a_next_long` `2.043e-14`).

```sh
cd experiments/norway-sel90-window-censoring && python3 -m unittest -v test_score.py
python3 -I experiments/norway-sel90-window-censoring/score.py \
  --s243c-dir S243C_DIR --s2648r EXPERIMENT_CLEAN_RDATA \
  --out experiments/norway-sel90-window-censoring/results.json
python3 -I experiments/norway-sel90-window-censoring/check.py \
  --s243c-dir S243C_DIR --results experiments/norway-sel90-window-censoring/results.json
```

## Next Step

Audit the four post-hoc high-variance negative-`r` echo/doublet candidate tags (`sw09_153a`, `sw16_136a`, `sw09_142a`, `sw09_160a`) against smooth 2017 tags using paired-period delay stability, `dur_proxy` alternation, and (where obtainable) stereo waveforms to test whether interleaved direct pulses + echoes account for both `T-2513`'s residual `+0.0188` score and `S243C`'s short-range `α_prev` drop.
