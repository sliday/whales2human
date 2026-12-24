# Report: Iteration 02 (`turn-horizons`) — Fast (2 s) and Sustained (15 s) Body-Axis Turn Horizons

## Verdict

**OVERALL VERDICT: FAILED (retire larger-turn prediction at both 2 s and 15 s horizons; exploratory wave).**

- **Short horizon (`H = 2.0 s`, fast reflex):** **FAILED** (support floor passed; failed **all 5** pass gates).
- **Long horizon (`H = 15.0 s`, sustained reorientation):** **FAILED** (support floor passed; passed Gates 1, 3, 4, 5a, and 5b, but **failed Gate 2 (sign)** with `0/7` positive folds and `full_beta_cue = -0.464146` — strictly opposite to the planned positive turn-increase hypothesis).

Both scripts (`score.py` and independent `check.py` using an independent MAT v5 parser, `Decimal` timestamps, and Cholesky ridge solver) ran cleanly on verified external inputs (`$D`), verifying all SHA-256 digests, radian bounds, and accelerometer gravity norms (`median(||A||) in [0.9962, 1.0031]`), and agreed across all counts, scores, coefficients, jackknife bounds, placebos, later-date transfers, and sensitivities (`max_abs_diff = 4.69e-07 < 1e-6`).

---

## Executive Summary Table

| Metric | `H = 2.0 s` (fast reflex) | `H = 15.0 s` (sustained reorientation) |
|---|---:|---:|
| Dev primary retained `N` (`cue=1` / `cue=0`) | `683` (`216` / `467`) | `227` (`63` / `164`) |
| Mixed dev dates (`>= 3` each class) | `6 / 7` (PASS, need `>= 4`) | `4 / 7` (PASS, need `>= 4`) |
| S01 role check (anchors `Whale=1`; cue=1 `Whale!=1`) | `683/683`; `216/216` | `227/227`; `63/63` |
| Raw `cue=1` turn mean (med): `pre` / `post` | `4.09° (3.19°)` / `4.02° (2.93°)` | `16.15° (12.54°)` / `12.50° (9.91°)` |
| Raw `cue=0` turn mean (med): `pre` / `post` | `5.10° (4.11°)` / `5.04° (4.26°)` | `18.35° (13.44°)` / `17.89° (15.13°)` |
| Dev LODO equal-date MSE: `base` / `cue` | `0.276364` / `0.275090` | `0.690539` / `0.646162` |
| **Dev LODO gain (rel %)** | **`+0.001274` (`+0.46%`)** — FAIL | **`+0.044376` (`+6.43%`)** — PASS |
| Equal-date raw-degree MAE: `base` / `cue` (`saving`) | `2.3107°` / `2.2974°` (`+0.0133°`) | `8.5159°` / `8.2479°` (`+0.2680°`) |
| **Fold signs (`beta_cue > 0`) / full-fit `beta_cue`** | **`0/7` / `-0.199572`** — FAIL | **`0/7` / `-0.464146`** — FAIL |
| **Delete-one-date jackknife range** | **`[-0.003211, +0.008864]`** — FAIL | **`[+0.024209, +0.071639]`** — PASS |
| **Cyclic rotation (1,000 draws): `p_rot` (`mean`, `p95`)** | **`0.0939`** (`-0.002440`, `+0.002876`) — FAIL | **`0.0040`** (`-0.006910`, `+0.017864`) — PASS |
| **Pre-cue placebo gain (`beta_cue`)** | **`+0.004659`** (`-0.201407`) — FAIL | **`-0.002532`** (`-0.181338`) — PASS |
| Held-out later primary `N` (`cue=1` / `cue=0`) | `146` (`49` / `97`; `6` mixed dates) | `51` (`16` / `35`; `5` mixed dates) |
| **Held-out later MSE: `base` / `cue` / `gain`** | `0.285195` / `0.287594` / **`-0.002399`** — FAIL | `1.112685` / `1.061890` / **`+0.050795`** — PASS |
| **Horizon Verdict** | **FAILED** | **FAILED** |

---

## Horizon 1: Short Horizon (`H = 2.0 s`, fast reflex)

### Development Exclusion Counts (`N = 683`, `cue=1: 216`, `cue=0: 467`)

S19A contains `3,933` rows across all tags (`102` cross-tag disputed wearer rows: `37` pairs on `2014-04-29:sw119a-sw119b`, `8` pairs on `2015-03-31:sw090a-sw090b`, `6` pairs on `2015-04-01:sw091a-sw091b`).

| Tag | All | BlkF | Wear | Short | Disp | Cov | NoEx | Amb | Spac | Kept | Cue1 | Cue0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `sw106a` | 105 | 0 | 50 | 0 | 0 | 25 | 14 | 1 | 0 | 10 | 5 | 5 |
| `sw114b` | 50 | 0 | 28 | 0 | 0 | 0 | 13 | 0 | 0 | 15 | 5 | 10 |
| `sw119a` | 95 | 0 | 59 | 0 | 37 | 0 | 14 | 0 | 0 | 8 | 2 | 6 |
| `sw061b` | 1270 | 0 | 407 | 2 | 0 | 0 | 52 | 3 | 1 | 349 | 107 | 242 |
| `sw078a` | 182 | 0 | 70 | 0 | 0 | 0 | 11 | 1 | 0 | 58 | 13 | 45 |
| `sw085a` | 427 | 0 | 199 | 0 | 0 | 0 | 41 | 2 | 2 | 154 | 60 | 94 |
| `sw090a` | 333 | 0 | 142 | 0 | 8 | 0 | 43 | 2 | 0 | 89 | 24 | 65 |
| **TOTAL** | **2462** | **0** | **955** | **2** | **45** | **25** | **188** | **9** | **3** | **683** | **216** | **467** |

### Per-Date LODO CV (`H = 2.0 s`, `lambda = 10.0`)

| Date | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain | Beta_cue |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 10 | 5 | 5 | 0.269816 | 0.295697 | -0.025881 | -0.25766 |
| 2014-04-24 | 15 | 5 | 10 | 0.371149 | 0.350512 | +0.020638 | -0.05463 |
| 2014-04-29 | 8 | 2 | 6 | 0.109700 | 0.101967 | +0.007733 | -0.20397 |
| 2015-03-02 | 349 | 107 | 242 | 0.271842 | 0.279801 | -0.007958 | -0.22768 |
| 2015-03-19 | 58 | 13 | 45 | 0.267926 | 0.263267 | +0.004658 | -0.20959 |
| 2015-03-26 | 154 | 60 | 94 | 0.318499 | 0.305773 | +0.012726 | -0.19378 |
| 2015-03-31 | 89 | 24 | 65 | 0.325617 | 0.328612 | -0.002995 | -0.22081 |
| **Equal-date mean** | **683** | **216** | **467** | **0.276364** | **0.275090** | **+0.001274 (+0.46%)** | **-0.19957 (full)** |

- **Jackknife (delete-one-date refits):** `[-0.003211, +0.008864]` (negative when omitting `2014-04-24`, `2014-04-29`, `2015-03-19`, or `2015-03-26`).
- **Cyclic rotation (1,000 draws):** `p_rot = 0.0939` (`rot_mean = -0.002440`, `rot_p95 = +0.002876`).
- **Pre-cue placebo (`Y_pre_2s`):** `base = 0.442330`, `cue = 0.437671`, `gain = +0.004659 (+1.05%)`, `full_beta = -0.201407` — **3.7x larger** than the post-cue gain, directly confirming shared behavioral state rather than a post-cue reflex.
- **Held-out later primary dates (`N = 146`, `cue=1: 49`, `sw133b` had `157/157` blank `Focal` -> `0` kept):** `base = 0.285195`, `cue = 0.287594`, `gain = -0.002399 (-0.84%)` (`sw091b: -0.011257`, `sw097a: -0.024122`, `sw100b: +0.003087`, `sw103a: -0.006167`, `sw115b: +0.037334`, `sw134a: -0.013270`).

### Sensitivities (`H = 2.0 s`)

| Sensitivity | N (Cue1) | MSE_base | MSE_cue | Gain | Full `beta_cue` |
|---|---:|---:|---:|---:|---:|
| Alternate dev tags (`DEV_ALT`) | 581 (191) | 0.525564 | 0.540584 | -0.015020 | -0.09865 |
| Alternate later tags (`LATER_ALT`, frozen dev model) | 135 (42) | 0.234968 | 0.250257 | -0.015289 | — |
| Settled wearers (`prior_path_5s <= 15°`) | 583 (196) | 0.282625 | 0.279452 | +0.003174 | -0.24012 |
| Unspaced dev anchors | 686 (217) | 0.277939 | 0.276986 | +0.000953 | -0.19617 |
| Ridge `lambda = 1.0` | 683 (216) | 0.277536 | 0.276322 | +0.001214 | -0.20322 |
| Ridge `lambda = 10.0` (primary) | 683 (216) | 0.276364 | 0.275090 | +0.001274 | -0.19957 |
| Ridge `lambda = 50.0` | 683 (216) | 0.274460 | 0.272764 | +0.001696 | -0.18603 |

### Counterexamples (`H = 2.0 s`, S19A row locators)

- **Largest misses (cue hurt most):** `2015-03-02 sw061b row=50` (`cue=0`, post `0.7°`, pred base `3.4°` vs cue `4.6°`, `dSE=-0.51999`), `2015-03-02 sw061b row=860` (`cue=1`, `A_row=861`, post `17.9°`, pred `6.2°` vs `4.9°`, `dSE=-0.44329`), `2015-03-31 sw090a row=1972` (`cue=1`, `A_row=1973`, post `18.0°`, pred `5.9°` vs `4.8°`, `dSE=-0.37203`).
- **Largest wins (cue helped most):** `2015-03-02 sw061b row=415` (`cue=1`, `A_row=416`, post `0.9°`, pred `5.9°` vs `4.7°`, `dSE=+0.48250`), `2015-03-31 sw090a row=2080` (`cue=0`, post `7.4°`, pred `1.6°` vs `2.1°`, `dSE=+0.36900`), `2015-03-26 sw085a row=1848` (`cue=1`, `A_row=1849`, post `0.1°`, pred `4.1°` vs `3.5°`, `dSE=+0.35391`).

---

## Horizon 2: Long Horizon (`H = 15.0 s`, sustained reorientation)

### Development Exclusion Counts (`N = 227`, `cue=1: 63`, `cue=0: 164`)

| Tag | All | BlkF | Wear | Short | Disp | Cov | NoEx | Amb | Spac | Kept | Cue1 | Cue0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `sw106a` | 105 | 0 | 50 | 0 | 0 | 26 | 13 | 1 | 6 | 4 | 2 | 2 |
| `sw114b` | 50 | 0 | 28 | 0 | 0 | 0 | 13 | 0 | 11 | 4 | 2 | 2 |
| `sw119a` | 95 | 0 | 59 | 0 | 37 | 0 | 14 | 0 | 5 | 3 | 1 | 2 |
| `sw061b` | 1270 | 0 | 407 | 2 | 0 | 0 | 52 | 3 | 241 | 109 | 30 | 79 |
| `sw078a` | 182 | 0 | 70 | 0 | 0 | 0 | 11 | 1 | 36 | 22 | 5 | 17 |
| `sw085a` | 427 | 0 | 199 | 0 | 0 | 0 | 41 | 2 | 102 | 54 | 15 | 39 |
| `sw090a` | 333 | 0 | 142 | 0 | 8 | 0 | 43 | 2 | 58 | 31 | 8 | 23 |
| **TOTAL** | **2462** | **0** | **955** | **2** | **45** | **26** | **187** | **9** | **459** | **227** | **63** | **164** |

### Per-Date LODO CV (`H = 15.0 s`, `lambda = 10.0`)

| Date | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain | Beta_cue |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 4 | 2 | 2 | 1.153137 | 1.046778 | +0.106360 | -0.38029 |
| 2014-04-24 | 4 | 2 | 2 | 0.604629 | 0.591311 | +0.013318 | -0.52397 |
| 2014-04-29 | 3 | 1 | 2 | 0.628567 | 0.586682 | +0.041885 | -0.44997 |
| 2015-03-02 | 109 | 30 | 79 | 0.678804 | 0.636811 | +0.041993 | -0.40511 |
| 2015-03-19 | 22 | 5 | 17 | 0.595121 | 0.537878 | +0.057243 | -0.42042 |
| 2015-03-26 | 54 | 15 | 39 | 0.728773 | 0.713943 | +0.014830 | -0.47596 |
| 2015-03-31 | 31 | 8 | 23 | 0.444739 | 0.409732 | +0.035007 | -0.48139 |
| **Equal-date mean** | **227** | **63** | **164** | **0.690539** | **0.646162** | **+0.044376 (+6.43%)** | **-0.46415 (full)** |

- **Jackknife (delete-one-date refits):** `[+0.024209, +0.071639]` (all 7 refits strictly positive: omit `2014-04-16`: `+0.029745`, `2014-04-24`: `+0.053704`, `2014-04-29`: `+0.025638`, `2015-03-02`: `+0.024209`, `2015-03-19`: `+0.034161`, `2015-03-26`: `+0.051753`, `2015-03-31`: `+0.071639`).
- **Cyclic rotation (1,000 draws):** `p_rot = 0.0040` (`rot_mean = -0.006910`, `rot_p95 = +0.017864`; also `< 0.025` Bonferroni).
- **Pre-cue placebo (`Y_pre_15s`):** `base = 0.677054`, `cue = 0.679586`, `gain = -0.002532 (-0.37%)`, `full_beta = -0.181338`.
- **Held-out later primary dates (`N = 51`, `cue=1: 16`, `cue=0: 35`; `sw133b` `0` kept due to `157/157` blank `Focal`):**

| Date | Tag | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain |
|---|---|---:|---:|---:|---:|---:|---:|
| 2015-04-01 | `sw091b` | 14 | 6 | 8 | 0.584930 | 0.622549 | -0.037618 |
| 2015-04-07 | `sw097a` | 4 | 1 | 3 | 0.254811 | 0.123533 | +0.131278 |
| 2015-04-10 | `sw100b` | 15 | 5 | 10 | 0.459905 | 0.516465 | -0.056560 |
| 2016-04-12 | `sw103a` | 12 | 3 | 9 | 0.648391 | 0.577348 | +0.071043 |
| 2016-04-24 | `sw115b` | 2 | 0 | 2 | 4.479184 | 4.297143 | +0.182041 |
| 2016-05-13 | `sw134a` | 4 | 1 | 3 | 0.248889 | 0.234301 | +0.014588 |
| **Equal-date mean** | — | **51** | **16** | **35** | **1.112685** | **1.061890** | **+0.050795 (+4.57%)** |

### Sensitivities (`H = 15.0 s`)

| Sensitivity | N (Cue1) | MSE_base | MSE_cue | Gain | Full `beta_cue` |
|---|---:|---:|---:|---:|---:|
| **Alternate dev tags (`DEV_ALT`)** | **188 (55)** | **0.663559** | **0.668543** | **-0.004985** | **+0.03653** |
| Alternate later tags (`LATER_ALT`, frozen dev model) | 45 (10) | 0.958264 | 0.931779 | +0.026485 | — |
| Settled wearers (`prior_path_5s <= 15°`) | 193 (58) | 0.739945 | 0.674429 | +0.065517 | -0.44465 |
| Unspaced dev anchors | 686 (217) | 0.475006 | 0.447924 | +0.027082 | -0.36899 |
| Ridge `lambda = 1.0` | 227 (63) | 0.705890 | 0.657267 | +0.048623 | -0.56095 |
| Ridge `lambda = 10.0` (primary) | 227 (63) | 0.690539 | 0.646162 | +0.044376 | -0.46415 |
| Ridge `lambda = 50.0` | 227 (63) | 0.662980 | 0.644161 | +0.018819 | -0.29267 |

### Counterexamples (`H = 15.0 s`, S19A row locators)

- **Largest misses (cue hurt most):** `2015-03-31 sw090a row=2254` (`cue=0`, post `6.7°`, pred base `13.8°` vs cue `24.0°`, `dSE=-0.96213`), `2015-03-26 sw085a row=1683` (`cue=0`, post `1.0°`, pred `10.4°` vs `13.4°`, `dSE=-0.86275`), `2015-03-02 sw061b row=957` (`cue=1`, `A_row=958`, post `17.8°`, pred `5.2°` vs `3.5°`, `dSE=-0.83633`).
- **Largest wins (cue helped most):** `2015-03-19 sw078a row=1392` (`cue=1`, `A_row=1393`, post `1.1°`, pred `13.3°` vs `9.9°`, `dSE=+0.97173`), `2015-03-02 sw061b row=320` (`cue=0`, post `59.7°`, pred `13.5°` vs `20.1°`, `dSE=+0.93865`), `2015-03-19 sw078a row=1353` (`cue=1`, `A_row=1354`, post `1.9°`, pred `10.6°` vs `6.8°`, `dSE=+0.93735`).

---

## Interpretation, Post-Hoc Observation, and Claim Limits

1. **Directional larger-turn hypothesis retired:** Across Iteration 01 (`5 s`) and Iteration 02 (`2 s` and `15 s`), there is **zero support** for the hypothesis that an overlapping companion coda predicts a *larger* 3D body-axis turn by the tag wearer. In fact, `beta_cue` is strictly negative in `0/7` positive folds at all three horizons (`2 s`, `5 s`, `15 s`).
2. **Post-hoc observation at `H = 15.0 s` (opposite sign — course steadiness / reduced turning):** On the primary development tags, `overlap_entry` strongly predicts a **smaller** 15 s turn (`full_beta_cue = -0.464146`, `7/7` negative folds, `7/7` positive fold MSE gains, `eq_gain = +0.044376` / `+6.43%`, jackknife `[+0.024209, +0.071639]`, `p_rot = 0.0040`, pre-cue placebo `-0.002532`, unspaced `+0.027082`, settled `+0.065517`, and held-out later primary `+0.050795`). Descriptively, `cue=1` whales turn less over the next 15 s (`12.50°` mean / `9.91°` median) than `cue=0` whales (`17.89°` mean / `15.13°` median), despite similar prior 15 s turns (`16.15°` vs `18.35°`).
3. **Major caveats against over-interpreting the `H = 15.0 s` negative signal:**
   - **Opposite to planned sign:** Flipping the sign after seeing outcomes is invalid; this observation is strictly hypothesis-generating, not a positive result.
   - **Fails completely on alternate dev tags (`DEV_ALT`):** Swapping the four multi-tag dev whales (`sw106b`, `sw119b`, `sw078c`, `sw090b`; `N = 188`, `cue=1: 55`) collapses the gain to `-0.004985` and flips the sign to `beta_cue = +0.03653`.
   - **Fragile later-date transfer structure:** Although equal-date later gain is `+0.050795`, the two largest later primary tags (`sw091b` `N=14`, `sw100b` `N=15`) both show **negative** transfer gain (`-0.037618` and `-0.056560`), while the positive average is heavily lifted by `sw115b` (`N=2`, `Cue1=0`, `Gain=+0.182041`) and `sw097a` (`N=4`, `Cue1=1`, `Gain=+0.131278`).
   - **Small-N date leverage under 15 s spacing:** Three of the seven primary dev dates have only `N = 3–4` spaced anchors (`2014-04-16`, `2014-04-24`, `2014-04-29`), each receiving `1/7` weight in equal-date averaging.
   - **Reused recordings:** All Dominica recordings (`S19A`, `S06`) are reused across iterations and cannot supply independent biological replication.

## Repeatable Commands

```sh
python3 -I experiments/overlap-suite/iter02/score.py --selftest
python3 -I experiments/overlap-suite/iter02/score.py "$D" --details
python3 -I experiments/overlap-suite/iter02/check.py "$D"
```
