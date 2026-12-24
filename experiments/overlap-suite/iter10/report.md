# Report (Iteration 10 — `matched-overlap`): Causal Rhythm-Matched Overlapping Entry vs 5-Second Body Turn

- **Verdict:** **`INCONCLUSIVE (underpowered)`** under the frozen support floor (`2/7` mixed dev dates vs `>= 4` required; `24` `matched_overlap = 1` anchors vs `>= 25` required). Moreover, **every predictive gate fails**: adding `matched_overlap` worsens equal-date MSE on development primary (`-0.006020`, `-1.54%`), on all 7 delete-one-date jackknife refits (`[-0.015726, -0.006017]`), on held-out later primary dates (`-0.011400`, `-2.31%`), in the baseline-only comparison (`-0.004958`), within `m >= 2` overlaps only (`-0.011484`), and across **every** sensitivity—including higher-support unspaced anchors (`m1 = 48`, `-0.003494`) and the non-causal retrospective `guy_coda_type` exact-match diagnostic (`m1 = 58`, `-0.005724` dev, `-0.013930` later).
- **Independent parity:** `check.py` (zero shared code, independent MAT v5 parser with `A` norm verification, exact `Decimal` timestamps + exact `Fraction` rational rhythm checks, Cholesky ridge solver) matched all counts and all 29 numerical scores to 6 decimal places (`max diff = 4.98e-7 < 1e-6`).

## 1. Sample Support and Causal Overlap Breakdown

Across the 7 primary development tags (`N = 427` spaced anchors, `306` non-overlap, `121` clean overlapping entries), **over half of all overlapping entries (`62/121 = 51.2%`) have fewer than 2 inter-click intervals observed for the entering companion A by `t_pred = t_B1 + 1.0 s`** (`b_lt2 = 0`, `a_lt2 = 60`, `both_lt2 = 2`). Among the `59` overlapping entries with `m >= 2` observed gaps on both whales, `24` satisfy the causal rhythm-match criterion (`L1 <= 0.15` and `tempo_rel <= 0.25`) and `35` are unmatched (`unmatched_ge2`).

### Development primary (7 dates)

| Tag | Date | All rows | Wearer rows | Kept (`N`) | `overlap_entry=1` | `matched_overlap=1` | `unmatched_ge2` | `unmatched_lt2` | `no_overlap` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `sw106a` | 2014-04-16 | 105 | 50 | 6 | 3 | 0 | 3 | 0 | 3 |
| `sw114b` | 2014-04-24 | 50 | 28 | 8 | 2 | 0 | 0 | 2 | 6 |
| `sw119a` | 2014-04-29 | 95 | 59 | 5 | 2 | 1 | 0 | 1 | 3 |
| `sw061b` | 2015-03-02 | 1270 | 407 | 208 | 59 | 14 | 17 | 28 | 149 |
| `sw078a` | 2015-03-19 | 182 | 70 | 39 | 8 | 2 | 2 | 4 | 31 |
| `sw085a` | 2015-03-26 | 427 | 199 | 98 | 34 | 6 | 9 | 19 | 64 |
| `sw090a` | 2015-03-31 | 333 | 142 | 63 | 13 | 1 | 4 | 8 | 50 |
| **TOTAL** | **7 dates** | **2462** | **955** | **427** | **121** | **24** | **35** | **62** | **306** |

- **Support floor check:** Only `2/7` development dates (`2015-03-02` with `14/194`, `2015-03-26` with `6/92`) have `>= 3` `matched_overlap = 1` and `>= 3` `matched_overlap = 0` (floor requires `>= 4`), and total `matched_overlap = 1` is `24` (floor requires `>= 25`).
- **Held-out later primary (`N = 93` across 6 active dates; `sw133b` has 0 kept anchors):** `no_overlap = 65`, `overlap_entry = 28`, of which `matched_overlap = 15`, `unmatched_ge2 = 8`, `unmatched_lt2 = 5` (`b_lt2 = 0`, `a_lt2 = 5`, `both_lt2 = 0`). Meets the later-date transfer floor (`4` mixed dates, `15` `matched_overlap = 1`).

### Descriptive raw body turns (degrees)

| Group | Dev `n` | Dev `pre_5s` mean (med) | Dev `dur_1s` mean | Dev `post_5s` mean (med) | Later `n` | Later `pre_5s` mean (med) | Later `post_5s` mean (med) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `matched_overlap = 1` | 24 | 8.45 (4.52) | 2.97 | 7.17 (6.60) | 15 | 4.06 (4.23) | 3.63 (3.33) |
| `unmatched_ov (m >= 2)` | 35 | 6.59 (6.02) | 2.98 | 6.83 (4.51) | 8 | 7.82 (8.53) | 6.26 (4.72) |
| `unmatched_ov (m < 2)` | 62 | 6.46 (5.01) | 3.62 | 7.11 (4.54) | 5 | 4.38 (4.18) | 5.89 (4.71) |
| `all unmatched_ov` | 97 | 6.51 (5.07) | 3.39 | 7.01 (4.51) | 13 | 6.50 (4.55) | 6.12 (4.71) |
| `no_overlap` | 306 | 9.34 (6.60) | 3.66 | 8.27 (6.20) | 65 | 8.69 (6.29) | 6.56 (5.34) |

Raw post-cue turns for `matched_overlap = 1` are nearly indistinguishable from unmatched overlaps on development dates (mean `7.17°` vs `7.01°`) and **smaller** than both unmatched overlaps (`6.12°`) and non-overlaps (`6.56°`) on held-out later dates (`3.63°`, tracking an already lower pre-cue turn of `4.06°`).

## 2. Primary Test: `(Base10 + overlap_entry)` vs `+ matched_overlap`

Date-equal-weighted standardized ridge regression (`lambda = 10.0`), 7-date LODO CV on development primary (`N = 427`, `matched_overlap = 24`, `0 = 403`).

| Held-out date | `N` | `Cue1` | `Cue0` | `MSE_base` | `MSE_cue` | `Gain` | Fold `beta_matched` |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 6 | 0 | 6 | 0.289987 | 0.288217 | +0.001770 | +0.01733 |
| 2014-04-24 | 8 | 0 | 8 | 0.262488 | 0.258936 | +0.003552 | +0.12893 |
| 2014-04-29 | 5 | 1 | 4 | 0.629015 | 0.629020 | -0.000005 | +0.19205 |
| 2015-03-02 | 208 | 14 | 194 | 0.434179 | 0.441369 | -0.007190 | +0.21857 |
| 2015-03-19 | 39 | 2 | 37 | 0.226746 | 0.268982 | -0.042236 | +0.36670 |
| 2015-03-26 | 98 | 6 | 92 | 0.454486 | 0.450989 | +0.003497 | +0.04759 |
| 2015-03-31 | 63 | 1 | 62 | 0.438602 | 0.440133 | -0.001531 | +0.17297 |
| **Equal-date mean** | **427** | **24** | **403** | **0.390786** | **0.396806** | **-0.006020 (-1.54%)** | **Full fit: +0.160993** |

- **Raw-degree MAE (equal-date):** `base = 3.7672°`, `cue = 3.7947°`, saving = `-0.0275°`.
- **Fold signs:** `7/7` positive (`full_beta = +0.160993`), driven by training shrinkage when `matched_overlap` is entered alongside `overlap_entry`, yet harming held-out MSE on `4/7` dates (including the largest date `2015-03-02` at `-0.007190` and `2015-03-19` at `-0.042236`).
- **Delete-one-date jackknife (all 7 omissions negative):** range `[-0.015726, -0.006017]` (`omit 2014-04-16: -0.007440`, `2014-04-24: -0.009173`, `2014-04-29: -0.006204`, `2015-03-02: -0.015726`, `2015-03-19: -0.006017`, `2015-03-26: -0.008162`, `2015-03-31: -0.008033`).
- **Within-tag cyclic rotation (1,000 draws):**
  - Primary within-overlap rotation (preserving `matched_overlap <= overlap_entry`): observed `-0.006020`, null mean `-0.005471`, 95th percentile `-0.002022`, one-sided **`p_rot = 0.5904`**.
  - All-anchor diagnostic rotation: null mean `+0.000087`, 95th percentile `+0.022490`, one-sided **`p_rot = 0.6943`**.
- **Pre-cue placebo (`target = prior_turn_5s`, base includes `overlap_entry`):** `base = 0.380636`, `cue = 0.385923`, **`gain = -0.005287 (-1.39%)`**, `full_beta = -0.146136` (exceeds primary post-cue gain `-0.006020`, so Gate 5a fails).
- **Held-out later primary dates (frozen 7-date dev model, `N = 93`, `m1 = 15`, 6 active dates):** `base = 0.492482`, `cue = 0.503882`, **`gain = -0.011400 (-2.31%)`** (gains by date: `2015-04-01: -0.003030`, `2015-04-07: +0.006329`, `2015-04-10: -0.019576`, `2016-04-12: +0.009685`, `2016-04-24: -0.053300`, `2016-05-13: -0.008505`).

### Frozen gate ledger (Primary test)

| Gate | Requirement | Observed | Status |
|---|---|---|---|
| Support floor | `>= 4` mixed dev dates (`>= 3` each), `>= 25` `matched=1` | `2/7` mixed dates, `24` `matched=1`, `403` `matched=0` | **FAIL (underpowered)** |
| Gate 1 (gain) | `eq_gain >= +0.005` AND `rel_gain >= +1.0%` | `-0.006020` (`-1.54%`) | **FAIL** |
| Gate 2 (sign) | `beta_matched > 0` in `>= 5/7` folds & full fit | `7/7` positive, full `+0.160993` | PASS |
| Gate 3 (jackknife) | `min_jk_gain > 0` | `[-0.015726, -0.006017]` | **FAIL** |
| Gate 4 (rotation) | `p_rot < 0.05` (1,000 draws) | `p_rot = 0.5904` (within-ov), `0.6943` (all) | **FAIL** |
| Gate 5a (placebo) | `placebo_gain < primary_gain` | `-0.005287 > -0.006020` | **FAIL** |
| Gate 5b (later) | `later_gain > 0` when transfer floor met | Floor met (`4` mixed, `15` `m1`), `later_gain = -0.011400` | **FAIL** |

## 3. Companion Tests (Baseline-Only and Within-Overlaps-Only)

| Test | Sample | `N` (`m1` / `m0`) | Dev `MSE_base` | Dev `MSE_cue` | Dev `Gain` (`%`) | Fold signs (`+`) | Full `beta` | Jackknife range | `p_rot` | Placebo gain | Later `Gain` |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **Baseline-only** (`Base10 + matched_overlap`) | All dev primary | 427 (24 / 403) | 0.385220 | 0.390178 | **-0.004958 (-1.29%)** | 6/7 | +0.061882 | `[-0.013449, -0.004830]` | 0.5794 | +0.001607 | -0.003465 |
| **Secondary** (within `overlap_entry=1` & `m >= 2`) | Comparable overlaps only (6 dev dates) | 59 (24 / 35) | 0.488578 | 0.500062 | **-0.011484 (-2.35%)** | 1/6 | **-0.124567** | `[-0.068064, -0.000883]` | 0.3047 | -0.003442 | -0.017298 (`N=23, m1=15`) |

Notice a key diagnostic: when restricted strictly to comparable `m >= 2` overlapping entries (`N = 59`, excluding `no_overlap` and late-starting `m < 2` overlaps), the fitted coefficient **flips sign to negative** (`beta = -0.124567`, only `1/6` folds positive) and still worsens out-of-sample MSE both on development (`-0.011484`) and on held-out later `m >= 2` overlaps (`-0.017298`). Thus the positive `beta = +0.161` in the full-sample primary fit is not a stable rhythm-matching reorientation signal—it is an artifact of contrasting `matched_overlap` against the pooled non-matched / late-entry (`m < 2`) overlap rows under ridge collinearity with `overlap_entry`.

## 4. Planned Sensitivities (Primary Specification: `Base10 + overlap_entry + cue`)

| Sensitivity | Dev `N` (`m1`) | Dev `MSE_base` | Dev `MSE_cue` | Dev `Gain` (`%`) | Full `beta` | Later `Gain` (`m1`) |
|---|---:|---:|---:|---:|---:|---:|
| 1a. Alternate dev tags (`DEV_ALT`) | 355 (24) | 0.442564 | 0.459173 | -0.016609 (-3.75%) | -0.03673 | — |
| 1b. Alternate later tags (`LATER_ALT`, frozen primary model) | — | — | — | — | — | -0.010247 (`N=85, m1=12`) |
| 2. Looser rhythm threshold (`L1 <= 0.25`, `tempo <= 0.25`) | 427 (24) | 0.390786 | 0.396806 | -0.006020 (-1.54%) | +0.16099 | -0.010057 (`m1=16`) |
| 3. **[NON-CAUSAL RETROSPECTIVE]** `guy_coda_type` exact match | 427 (58) | 0.390786 | 0.396510 | -0.005724 (-1.46%) | +0.17683 | -0.013930 (`m1=14`) |
| 4. Unspaced dev anchors (no 5 s spacing) | 686 (48) | 0.354515 | 0.358009 | -0.003494 (-0.99%) | +0.03829 | — |
| 5a. Ridge `lambda = 1.0` | 427 (24) | 0.397073 | 0.403787 | -0.006714 (-1.69%) | +0.17423 | — |
| 5b. Ridge `lambda = 10.0` (primary) | 427 (24) | 0.390786 | 0.396806 | -0.006020 (-1.54%) | +0.16099 | -0.011400 (`m1=15`) |
| 5c. Ridge `lambda = 50.0` | 427 (24) | 0.378235 | 0.382836 | -0.004601 (-1.22%) | +0.11879 | — |

Every sensitivity produces negative out-of-sample gain. Crucially, even in the **non-causal retrospective diagnostic** using full `S19A` `guy_coda_type` exact match (which uses clicks after `t_pred` and more than doubles development matched overlaps from `24` to `58`), adding matched-type overlap still degrades LODO MSE (`-0.005724` dev, `-0.013930` later). Likewise, on `DEV_ALT` (`N = 355, m1 = 24`), `beta_matched` flips negative (`-0.03673`) with gain `-0.016609`.

## 5. Notable Counterexamples (Primary LODO)

- **Largest misses (`matched_overlap` hurt most):**
  - `2015-03-19` `sw078a` `S19A` row `1394` (`ov=1, m=1`, companion row `1395`, `gaps=2`, `L1=0.109`, `tempo=0.120`): wearer turned only `1.4°` post-cue (`pre=5.6°`), while adding `matched_overlap` pushed prediction upward from `7.2°` to `10.2°` (`dSE = -0.86753`, single-handedly accounting for much of `2015-03-19`'s `-0.042236` loss).
  - `2015-03-02` `sw061b` `S19A` row `354` (`ov=1, m=1`, companion row `355`, `gaps=3`, `L1=0.098`, `tempo=0.164`): `post=0.8°` (`pre=8.1°`), `pred_b=2.6°` vs `pred_c=3.2°` (`dSE = -0.22201`).
  - `2015-03-02` `sw061b` `S19A` row `586` (`ov=1, m=0`, companion row `587`, `gaps=3`, `L1=0.261`, `tempo=0.175`): unmatched overlap still followed by a large `12.5°` turn (`pred_b=2.3°` vs `pred_c=2.1°`, `dSE = -0.20911`).
- **Largest wins (`matched_overlap` helped most):**
  - `2015-03-02` `sw061b` `S19A` rows `721` (`post=12.5°`, `dSE=+0.29621`), `613` (`post=3.7°`, `dSE=+0.20487`), `855` (`post=15.4°`, `dSE=+0.20155`), and `2015-03-31` `sw090a` row `2139` (`post=13.6°`, `dSE=+0.15669`), where matched overlaps happened to precede moderate turns on two dates—not enough to outweigh the misses even on `2015-03-02` (`gain = -0.007190`) or across dates.

## 6. Verification & Claim Limits

- **Self-tests (`score.py --selftest`):** All 6 checks passed before reading real data: linear solver accuracy (`4.44e-16`), exact `Decimal` rhythm-match boundary checks, bit-for-bit zero future sensor & click leakage, fast rotation solver parity (`2.78e-17`), synthetic planted `+10°` recovery (`gain = +0.03775`, `7/7` folds, `p_rot = 0.0050`), and shared-state + generic-overlap null (`gain = -0.00031`, `p_rot = 0.6716`).
- **Independent checker (`check.py`):** Zero shared code; verified SHA-256 on S19A and all 21 S06 `.mat` files, verified `A` norm in `[0.85, 1.15]` and radian orientation ranges on all tags, used `Decimal` + exact `Fraction` + Cholesky decomposition, and matched all counts and all 29 score benchmarks (`max diff = 4.98e-7`).
- **Claim limits:**
  1. Strictly under the frozen plan, causal `matched_overlap` is **underpowered** on the 7 development dates (`24` matched events across only `2/7` mixed dates) because `51.2%` of overlapping companion entries do not complete 3 clicks before `t_pred = t_B1 + 1.0 s`. Thus we cannot rule out a subtle effect that might only appear in a much larger multi-whale dataset or at a later prediction horizon after the companion's coda finishes.
  2. However, the uniform negative gains across all 7 jackknife omissions, held-out later dates (`N = 93, m1 = 15, gain = -0.011400`), within-overlap `m >= 2` comparisons (`gain = -0.011484`, flipped sign `beta = -0.125`), unspaced anchors (`m1 = 48`), and even non-causal full-coda-type matching (`m1 = 58, gain = -0.005724` dev / `-0.013930` later) show zero empirical support for a 5-second body-turn reorientation response specifically triggered by rhythm-matched overlapping codas in these Dominica recordings.

## Reproducible Commands

```sh
python3 -I experiments/overlap-suite/iter10/score.py --selftest
python3 -I experiments/overlap-suite/iter10/score.py "$D" --details
python3 -I experiments/overlap-suite/iter10/check.py "$D"
```
