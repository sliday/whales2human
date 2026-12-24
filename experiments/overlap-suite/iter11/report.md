# Report: Iteration 11 (`paired-tag-sync`) — Two-Whale 3D Body-Axis Alignment & Vertical Convergence

- **Verdict (Primary `Y_align`, All-5-date LODO):** **`FAILED (retire prediction)`** — Support floor met (`N = 136`, `38` `cue = 1`, `98` `cue = 0`, `3/5` mixed dates), but adding `overlap_entry` **worsens** out-of-sample MSE (`-0.32%`, `gain = -0.7433 deg²`, `p_rot = 0.4276`, jackknife `[-20.0554, +3.2767]`) and fails the pre-cue convergence placebo (`placebo_gain = +8.0714 deg²` / `+3.02%`, `beta_pre = -5.92 deg` in `5/5` folds).
- **Verdict (Primary `Y_align`, 3-dev-date LODO only):** **`INCONCLUSIVE (below support floor)`** (`N = 89`, `24` `cue = 1 < 25`, `2/3` mixed dates `< 3`; `p_rot = 0.5944`, jackknife `[-27099.04, -295.47]`). Frozen 3-dev transfer to the 2 spent later dates (`2015-04-01`, `2016-05-12`) also fails (`gain = -10.4291 deg²`, `-4.97%`, negative on both dates).
- **Verdict (Secondary `Y_vsep`, 10 s vertical separation change, All-5-date LODO):** **`FAILED (retire prediction)`** (`gain = -0.0955 m²`, `-1.31%`, wrong sign `beta_cue = +0.0414 m`, `1/5` negative folds, `p_rot = 0.7692`, `placebo_gain = +0.3563 m²`).
- **Key biological / methodological finding:** The pre-cue placebo decisively confirms the **competing shared-state / ongoing-convergence explanation**. Paired whales are already aligning *before* an overlapping coda starts (`d_align_pre5 = -5.19 deg` for `cue = 1` vs `-1.48 deg` for `cue = 0`; predicting pre-cue convergence from `cue` yields `+3.02%` MSE gain with negative `beta_cue` in all `5/5` folds) and are already closer vertically at `t_pred` (`vsep = 26.89 m` vs `44.78 m`). Once the overlapping coda has occurred (`t > t_pred`), further 5 s alignment (`-0.48 deg` vs `-0.13 deg`) and 10 s vertical convergence (`+0.13 m` vs `-0.83 m`) disappear. On the 8 confirmed Tag-Y wearer overlaps (all on `2015-04-01`), the pair is already nearly parallel and level at `t_pred` (`align = 15.89 deg`, `vsep = 1.66 m`) and drifts slightly apart afterward (`+2.16 deg`, `+0.07 m`).

---

## 1. Cross-Tag Clock Alignment & Sensor Verification

All 7 same-date multi-tag pairs in `S19A` (3,933 rows, SHA-256 verified) were aligned in exact `Decimal` via the densest 3-second window of cross-tag gap matches (`nClicks >= 3`, all gaps within `2 ms`, `>= 5` matches required). Five pairs synchronize cleanly (matching published `T-244` offsets to `<= 0.01 s`); `sw106a/b` (`0` matches) and `sw100a/b` (`1` match in 3 s window) lack synchronized clocks and are excluded as planned.

| Date | Split | Pair | Gap matches | Densest 3 s | Sync | `offset_AB` (s) | Span (s) | Disputed F1 pairs | Confirmed partner F0 rows |
| :--- | :--- | :--- | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | dev | `sw106a/sw106b` | 0 | 0 | NO | — | — | 0 | 0 |
| `2014-04-29` | dev | `sw119a/sw119b` | 77 | 75 | YES | `-1870.161` | 0.026 | 37 | 24 |
| `2015-03-19` | dev | `sw078a/sw078c` | 9 | 9 | YES | `-2466.838` | 0.059 | 0 | 8 |
| `2015-03-31` | dev | `sw090a/sw090b` | 179 | 176 | YES | `-1449.715` | 0.160 | 8 | 78 |
| `2015-04-01` | later (spent) | `sw091a/sw091b` | 88 | 60 | YES | `-2000.202` | 0.049 | 6 | 52 |
| `2015-04-10` | later (spent) | `sw100a/sw100b` | 2 | 1 | NO | — | — | 0 | 0 |
| `2016-05-12` | later (spent) | `sw133a/sw133b` | 9 | 9 | YES | `-109.238` | 0.140 | 0 | 0 |

All 10 `S06` sensor files (`sw119a/b`, `sw078a/c`, `sw090a/b`, `sw091a/b`, `sw133a` at 10 Hz; `sw133b` at 12.5 Hz) passed SHA-256 verification, radians range checks, W02 release/tail margins, and column-major accelerometer norm checks (`median(||A||) in [0.9985, 1.0002]`). Across all pairs, `102` cross-tag double-`Focal == 1` rows were screened out.

## 2. Eligibility, Exclusions, and Raw Summaries

Pooling directed `Focal == 1` anchors on both tags per pair (with `sw133b` contributing simultaneous 12.5 Hz sensors while `sw133a` contributes `Focal == 1` anchors) and applying greedy `5.0 s` causal pair-clock spacing yields `N = 136` retained anchors (`38` `cue = 1`, `98` `cue = 0`, `8` confirmed Tag-Y wearer overlaps).

| Date | Split | Pair | All rows | Blank F | Wearer | Short | Disp | Cov | NoEx | Amb | Space 5 s | Kept | Cue=1 | Cue=0 | ConfY |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-29` | dev | `sw119a/sw119b` | 189 | 0 | 113 | 0 | 74 | 0 | 20 | 0 | 11 | 8 | 2 | 6 | 0 |
| `2015-03-19` | dev | `sw078a/sw078c` | 240 | 0 | 92 | 0 | 0 | 19 | 22 | 1 | 18 | 32 | 8 | 24 | 0 |
| `2015-03-31` | dev | `sw090a/sw090b` | 628 | 0 | 182 | 0 | 16 | 49 | 38 | 1 | 29 | 49 | 14 | 35 | 0 |
| `2015-04-01` | later | `sw091a/sw091b` | 247 | 0 | 110 | 0 | 12 | 0 | 15 | 1 | 42 | 40 | 12 | 28 | 8 |
| `2016-05-12` | later | `sw133a/sw133b` | 209 | 157 | 31 | 0 | 0 | 0 | 17 | 2 | 5 | 7 | 2 | 5 | 0 |
| **TOTAL** | **all 5** | **5 pairs** | **1513** | **157** | **528** | **0** | **102** | **68** | **112** | **5** | **105** | **136** | **38** | **98** | **8** |

**Raw means across all 5 synchronized dates:**

| Group | N | `align(t_pred)` (deg) | `d_align_pre5` (deg) | `d_align_post5` mean (med) | `vsep(t_pred)` (m) | `d_vsep_post10` mean (med) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `cue = 1` (overlap entry) | 38 | 47.76 | `-5.19` | `-0.48` (`-0.03`) | 26.89 | `+0.13` (`+0.11`) |
| `cue = 0` (non-overlap) | 98 | 47.58 | `-1.48` | `-0.13` (`-0.74`) | 44.78 | `-0.83` (`-0.14`) |
| `cue = 1` confirmed Tag-Y wearer | 8 | 15.89 | `-1.15` | `+2.16` (`+1.41`) | 1.66 | `+0.07` (`+0.10`) |

---

## 3. Primary Target (`Y_align`: 5 s Inter-Whale 3D Body-Axis Angle Change)

### 3.1 All-5-Date LODO (3 dev + 2 spent dates, `lambda = 10.0`)

| Date | Split | N | Cue1 | Cue0 | MSE base | MSE cue | Gain (deg²) | `beta_cue` (deg) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-29` | dev | 8 | 2 | 6 | 265.4855 | 245.4538 | `+20.0317` | `-1.63746` |
| `2015-03-19` | dev | 32 | 8 | 24 | 525.5415 | 526.4825 | `-0.9410` | `+0.11317` |
| `2015-03-31` | dev | 49 | 14 | 35 | 87.8047 | 96.2849 | `-8.4802` | `-4.77594` |
| `2015-04-01` | later (spent) | 40 | 12 | 28 | 37.9371 | 41.6632 | `-3.7261` | `-4.27881` |
| `2016-05-12` | later (spent) | 7 | 2 | 5 | 232.9875 | 243.5886 | `-10.6011` | `-4.67976` |
| **Equal-date mean** | **5 dates** | **136** | **38** | **98** | **229.9513** | **230.6946** | **`-0.7433` (`-0.32%`)** | **Full: `-3.56981`** |

- **Equal-date MAE:** base `10.7052 deg`, cue `10.8191 deg`, saving `-0.1139 deg`.
- **Gate check (All-5-date `Y_align`):**
  - Support floor: **PASS** (`3/5` mixed dates `>=[3,3]`, `cue1 = 38 >= 25`, `cue0 = 98 >= 25`).
  - Gate 1 (`rel_gain >= +1.0%`): **FAIL** (`-0.32%`, `gain = -0.7433`).
  - Gate 2 (`beta_cue < 0` in `>= 3/5` folds & full fit): **PASS** (`4/5` folds, full `-3.56981 deg`).
  - Gate 3 (delete-one-date jackknife `min > 0`): **FAIL** — range `[-20.0554, +3.2767]` (omitting `2014-04-29`: `-9.0899`, `2015-03-19`: `-20.0554`, `2015-03-31`: `+3.2767`, `2015-04-01`: `-2.1740`, `2016-05-12`: `-0.3846`).
  - Gate 4 (1,000-draw within-tag cyclic rotation `p < 0.05`): **FAIL** — `p_rot = 0.4276` (`rot_mean = -1.0785`, `rot_p95 = +16.1963`).
  - Gate 5 (pre-cue convergence placebo `gain < post_gain`): **FAIL** — pre-cue `Y_align_pre = align(t_B1) - align(t_B1 - 5.0)` yields `base = 266.9136`, `cue = 258.8422`, **`placebo_gain = +8.0714` (`+3.02%`)**, `full_beta_cue = -5.91972 deg` (negative in `5/5` folds!).
- **Verdict:** **`FAILED (retire prediction)`**.

### 3.2 3-Dev-Date LODO & Held-Out 2-Later-Date Transfer (`Y_align`)

- **3-Dev-Date LODO (`2014-04-29`, `2015-03-19`, `2015-03-31`):** `N = 89` (`24` `cue = 1`, `65` `cue = 0`, `2/3` mixed dates) -> **below support floor (`INCONCLUSIVE`)**. Because training on only two small/shallow dates (`2014-04-29` `n=8` + `2015-03-31` `n=49`) extrapolates baseline depth/separation onto deep/wide `2015-03-19`, `2015-03-19` baseline MSE explodes (`119010.43`), yielding equal-date `base = 39810.0909`, `cue = 39521.0475`, `gain = +289.0434` (`+0.73%`), `2/3` negative folds (`full_beta = -5.82623 deg`), jackknife `[-27099.0416, -295.4709]`, `p_rot = 0.5944`, `placebo_gain = -119.7857`.
- **Held-out 2-later-date transfer (frozen 3-dev model -> spent dates `2015-04-01`, `2016-05-12`):**

| Date (spent) | N | Cue1 | Cue0 | MSE base | MSE cue | Gain (deg²) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `2015-04-01` | 40 | 12 | 28 | 50.8019 | 54.8211 | `-4.0192` |
| `2016-05-12` | 7 | 2 | 5 | 368.8127 | 385.6516 | `-16.8389` |
| **Equal-date mean** | **47** | **14** | **33** | **209.8073** | **220.2364** | **`-10.4291` (`-4.97%`)** |

---

## 4. Secondary Target (`Y_vsep`: 10 s Vertical Separation Change)

| Split | N (c1/c0) | MSE base (m²) | MSE cue (m²) | Gain (m²) | Rel gain | Full `beta_cue` (m) | Neg folds | Jackknife | `p_rot` | Placebo gain | Verdict |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: | ---: | ---: | :--- |
| All-5-date LODO | 136 (38/98) | 7.3008 | 7.3963 | `-0.0955` | `-1.31%` | `+0.04141` | `1/5` | `[-0.5469, +0.0042]` | `0.7692` | `+0.3563` | **FAILED** |
| 3-dev-date LODO | 89 (24/65) | 23.7742 | 24.4769 | `-0.7027` | `-2.96%` | `+0.18605` | `1/3` | `[-6.6817, +0.4318]` | `0.6414` | — | INCONCLUSIVE |
| 2-later transfer | 47 (14/33) | 51.0154 | 51.0760 | `-0.0606` | `-0.12%` | — | — | — | — | — | Negative |

---

## 5. Planned Sensitivities (All 5 Synchronized Dates)

| Sensitivity | N (c1) | Target | MSE base | MSE cue | Gain | Rel gain | Full `beta_cue` |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: |
| 1a. Confirmed Tag-Y wearer subset (drop unconf `cue=1`) | 106 (8) | `Y_align` | 246.7674 | 248.4180 | `-1.6506` | `-0.67%` | `+2.0467` |
| 1a. Confirmed Tag-Y wearer subset (drop unconf `cue=1`) | 106 (8) | `Y_vsep` | 9.3408 | 9.3957 | `-0.0548` | `-0.59%` | `-0.6752` |
| 1b. Recoded `cue = confirmed_partner_wearer` | 136 (8) | `Y_align` | 229.9513 | 230.5869 | `-0.6356` | `-0.28%` | `+0.6385` |
| 1b. Recoded `cue = confirmed_partner_wearer` | 136 (8) | `Y_vsep` | 7.3008 | 7.3813 | `-0.0805` | `-1.10%` | `-0.3414` |
| 2a. 10 s pair-clock spacing | 92 (32) | `Y_align` | 140.7780 | 139.1523 | `+1.6257` | `+1.15%` | `+4.5903` (wrong sign!) |
| 2a. 10 s pair-clock spacing | 92 (32) | `Y_vsep` | 8.4675 | 8.6878 | `-0.2203` | `-2.60%` | `+0.0965` |
| 2b. Unspaced anchors | 241 (72) | `Y_align` | 303.2369 | 308.1228 | `-4.8859` | `-1.61%` | `+2.1543` |
| 2b. Unspaced anchors | 241 (72) | `Y_vsep` | 4.5366 | 4.5264 | `+0.0102` | `+0.22%` | `+0.1628` |
| 3. Tag A anchors only (5 dates) | 104 (29) | `Y_align` | 548.1 | 579.9 | `-31.8470` | `-5.81%` | `-0.8134` |
| 3. Tag B anchors only (4 dates) | 47 (13) | `Y_align` | 130.2 | 125.0 | `+5.2480` | `+4.03%` | `-3.3774` |
| 4. Immediate 1 s change `[t_B1, t_pred]` | 136 (38) | `d_align_1s` | 337.4272 | 350.7022 | `-13.2749` | `-3.93%` | `-3.7184` |
| 5. Strict clean entry (`prior_a_clicking = 0`) | 94 (35) | `Y_align` | 158.0 | 162.8 | `-4.8036` | `-3.04%` | `+0.8103` |
| 6. Initially misaligned (`align >= 30 deg`) | 75 (20) | `Y_align` | 181.3 | 182.8 | `-1.4506` | `-0.80%` | `-3.9725` |
| 7. Clock jitter `-0.10 s` / `+0.10 s` | 136 (38/36) | `Y_align` | — | — | `+3.6549` / `-5.8339` | `+1.64%` / `-2.62%` | `-4.2323` / `-2.7633` |
| 8. Ridge `lambda = 1.0 / 10.0 / 50.0` | 136 (38) | `Y_align` | 256.43 / 229.95 / 199.50 | 256.25 / 230.69 / 203.45 | `+0.18 / -0.74 / -3.95` | `+0.07% / -0.32% / -1.98%` | `-4.59 / -3.57 / -1.52` |
| 9. Cosine alignment change (expected `beta > 0`) | 136 (38) | `d_cos_5s` | 0.03758 | 0.03795 | `-0.00037` | `-0.97%` | `+0.03975` |

No sensitivity rescues the retired prediction: the small positive gain under 10 s spacing (`+1.15%`) has the **opposite** sign (`beta_cue = +4.59 deg`, i.e., divergence), `lambda = 1.0` is effectively zero (`+0.07%`), clock jitter flips sign across `±0.10 s`, and confirmed Tag-Y wearer overlaps have positive (divergent) `beta_cue` and negative MSE gain.

---

## 6. Counterexamples (Largest Misses & Wins on `Y_align`)

- **Largest misses (cue hurt most):**
  - `2015-03-31 sw090a` `S19A` row `2205` (`cue = 1`, `confY = 0`): `align` diverges `12.1 -> 34.4 deg` (`y = +22.2`), baseline predicts `-0.4`, cue predicts `-3.6` (`dSE = -154.55`).
  - `2015-03-31 sw090a` `S19A` row `2195` (`cue = 0`, `confY = 0`): `align` converges `21.8 -> 1.8 deg` (`y = -20.0`), cue shifts prediction up from `+9.1` to `+11.0` (`dSE = -115.30`).
  - `2016-05-12 sw133a` `S19A` row `3712` (`cue = 1`, `confY = 0`): `align` diverges `26.4 -> 53.0 deg` (`y = +26.6`), cue shifts prediction down from `+10.6` to `+8.1` (`dSE = -87.38`).
  - `2015-04-01 sw091a` `S19A` row `2671` (`cue = 1`, `confY = 1`): confirmed partner-wearer overlap where `align` diverges `9.6 -> 22.2 deg` (`y = +12.6`), cue predicts `+1.1` vs baseline `+4.4` (`dSE = -66.48`).
- **Largest wins (cue helped most):**
  - `2014-04-29 sw119b` `S19A` row `3606` (`cue = 0`): `align` changes `134.7 -> 142.3 deg` (`y = +7.6`), baseline `-29.5` vs cue `-27.6` (`dSE = +134.31`).
  - `2015-03-31 sw090b` `S19A` row `2309` (`cue = 1`): `align` converges `17.8 -> 2.4 deg` (`y = -15.4`), baseline `+2.1` vs cue `-1.0` (`dSE = +100.59`).
  - `2015-03-31 sw090a` `S19A` row `2139` (`cue = 1`): `align` converges `28.8 -> 18.5 deg` (`y = -10.3`), baseline `+3.9` vs cue `+0.8` (`dSE = +77.84`).

---

## 7. Independent Verification & Reproducibility

- **`score.py --selftest`:** All 6 self-tests passed before real-data execution (linear solver `0.00e+00`, clock alignment & `<5` rejection, bit-for-bit zero future leakage on both 10 Hz and 12.5 Hz tags, fast-vs-full LODO parity `1.42e-14`, planted `-12 deg` recovery `+27.08%`, shared-state null rejection).
- **Independent checker (`check.py`):** Written from scratch with zero shared imports, independent MATLAB v5 parser, exact `Decimal` clock/window arithmetic, and Cholesky (`L L^T`) solver. Verified exact integer parity on all counts/offsets (`N = 136`, `cue1 = 38`, `cue0 = 98`, `confY = 8`, `disputed = 102`, all 5 offsets) and machine-precision parity across all continuous scores, betas, jackknife bounds, pre-cue placebos, 3-dev/2-later splits, and 1,000-draw cyclic rotation `p_rot = 0.427572` (maximum discrepancy `4.55e-13`, well below `< 1e-6`).
- **Commands:**
  ```sh
  python3 -I experiments/overlap-suite/iter11/score.py --selftest
  python3 -I experiments/overlap-suite/iter11/score.py "$D" --details
  python3 -I experiments/overlap-suite/iter11/check.py "$D"
  ```

## 8. Claim Limits

1. All 5 synchronized pair dates are reused exploratory Dominica recordings (`2015-04-01` and `2016-05-12` are spent later dates), and the 3 development dates alone fall just short of the planned support floor (`24` vs `25` `cue = 1` anchors, `2/3` mixed dates).
2. In 4 of the 5 pairs, `cue = 1` non-wearer overlaps on Tag X may be produced by a third untagged whale in the social unit rather than Tag Y's wearer; only 8 spaced `cue = 1` anchors (all on `2015-04-01`) are cross-tag confirmed as Tag Y's wearer, so our test has very limited power specifically for *dyad-exclusive* wearer-to-wearer overlaps (though those 8 cases show no post-cue convergence either).
3. What is cleanly ruled out on this dataset is any general forecast gain for 5 s two-whale 3D body-axis convergence or 10 s vertical leveling after an overlapping coda entry: the apparent association is pre-existing convergence *before* the overlap.
