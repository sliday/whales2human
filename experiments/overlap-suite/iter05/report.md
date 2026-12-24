# Report: Iteration 05 (`body-roll`) — Overlapping companion codas do not predict a larger 5-second body roll change

**Verdict: FAILED (retire prediction).**

Under the frozen Iteration 05 plan (`plan.md`), adding `overlap_entry` (`[+0.010 s, +1.000 s]` after a wearer coda start `t_B1`) to an 11-feature causal baseline **degrades** out-of-date prediction of the wearer's subsequent 5-second circular body roll change `Y_roll = ln(1 + roll_deg(t_pred, t_pred + 5.0))` on the seven primary development dates (`N = 427`, `cue=1`: 121, `cue=0`: 306): equal-date LODO MSE worsens from `1.123958` to `1.152049` (`gain = -0.028091`, `-2.50%`). All seven delete-one-date jackknife refits remain negative (`[-0.045863, -0.006097]`), the 1,000-draw within-tag cyclic rotation control yields `p_rot = 0.8432`, and the pre-cue roll placebo (`+0.003414`) exceeds the post-cue gain (`-0.028091`). Every planned development sensitivity—including the 5-second peak roll excursion target (`gain = -0.023001`, ruling out a roll-and-return maneuver missed by the 5 s endpoint), alternate tags, settled-roll wearers, IPI-verified distinct callers, unspaced anchors, and `lambda in {1, 10, 50}`—also yields negative development MSE gain.

## Gate summary

| Criterion | Threshold | Observed | Status |
|---|---|---|---|
| Support floor | `>= 4` mixed dev dates (`>= 3` each), `>= 30` `cue=1`, `>= 30` `cue=0` | `5/7` mixed dates, `cue=1`: 121, `cue=0`: 306 (`N = 427`) | **PASS** |
| Gate 1 (gain) | `gain >= +0.005` AND rel `>= +1.0%` | `gain = -0.028091` (`-2.50%`) | **FAIL** |
| Gate 2 (sign) | `beta_cue > 0` in `>= 5/7` folds AND full fit `> 0` | `5/7` folds positive, full `beta_cue = +0.032073` | **PASS** |
| Gate 3 (jackknife) | Delete-one-date jackknife `min > 0` | `[-0.045863, -0.006097]` (0/7 positive) | **FAIL** |
| Gate 4 (rotation) | 1,000-draw within-tag cyclic `p_rot < 0.05` | `p_rot = 0.8432` (`rot_mean = -0.007691`, `p95 = +0.029615`) | **FAIL** |
| Gate 5a (placebo) | Pre-cue roll placebo gain `<` primary gain | `placebo_gain = +0.003414 > -0.028091` | **FAIL** |
| Gate 5b (later) | Frozen dev model later-date `gain > 0` (if floor met) | `later_floor = True` (`6` mixed dates, `28` `cue=1`), `later_gain = +0.008457` (`+0.75%`) | **PASS** |

## Sample construction, exclusions, and S01 cross-check

Loaded `3,933` `S19A` rows; cross-tag credit dispute screening flagged `102` rows across simultaneous same-date tags (`2014-04-29` `sw119a-sw119b`: 37 matches; `2015-03-31` `sw090a-sw090b`: 8 matches; `2015-04-01` `sw091a-sw091b`: 6 matches). All 21 `S06` `.mat` files passed pinned SHA-256 verification and radian range assertions (`|pitch| <= pi/2 + 0.15`, `|head| <= pi + 0.15`, `|roll| <= pi + 0.15`).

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

- **`S01` focal-role cross-check (dev):** `427 / 427` retained wearer anchors match `S01` with `Whale = 1` (`0` mismatches); `121 / 121` overlapping companion entries (`cue = 1`) match `S01` with `Whale != 1` (`0` mismatches).
- **Descriptive raw circular roll summaries (dev):**
  - `cue = 1` (`n = 121`): `pre_5s = 15.53 deg` (median `10.14`), `during_1s = 5.34 deg`, `post_5s = 12.45 deg` (median `8.27`), `excursion_5s = 14.97 deg` (median `10.16`), `cos(mean_roll) = +0.338`.
  - `cue = 0` (`n = 306`): `pre_5s = 18.68 deg` (median `11.44`), `during_1s = 5.68 deg`, `post_5s = 18.11 deg` (median `11.69`), `excursion_5s = 20.72 deg` (median `13.37`), `cos(mean_roll) = +0.351`.
  - Raw post-cue roll changes are actually *smaller* for overlapping entries (`12.45 deg`) than non-overlapping codas (`18.11 deg`), mirroring a similar pre-cue difference (`15.53` vs `18.68 deg`).

## Primary development LODO CV (`Y_roll`, `lambda = 10.0`)

| Date | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain | Fold `beta_cue` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `2014-04-16` | 6 | 3 | 3 | 0.572038 | 0.617750 | `-0.045712` | `+0.14904` |
| `2014-04-24` | 8 | 2 | 6 | 0.637272 | 0.639456 | `-0.002184` | `-0.01092` |
| `2014-04-29` | 5 | 2 | 3 | 2.471221 | 2.589230 | `-0.118009` | `-0.20618` |
| `2015-03-02` | 208 | 59 | 149 | 1.149724 | 1.148511 | `+0.001214` | `+0.02088` |
| `2015-03-19` | 39 | 8 | 31 | 1.192025 | 1.189076 | `+0.002949` | `+0.03451` |
| `2015-03-26` | 98 | 34 | 64 | 0.913958 | 0.940484 | `-0.026527` | `+0.12796` |
| `2015-03-31` | 63 | 13 | 50 | 0.931469 | 0.939834 | `-0.008365` | `+0.08148` |
| **Equal-date** | **427** | **121** | **306** | **1.123958** | **1.152049** | **`-0.028091` (`-2.50%`)** | **Full `+0.032073`** |

- Equal-date raw-degree MAE worsens from `11.4333 deg` (baseline) to `11.5933 deg` (cue), saving `-0.1600 deg`.
- Fold `beta_cue` is unstable across dates (`-0.20618` to `+0.14904`) because small early dates (`n = 5` to `8`) carry equal training weight to larger dates (`n = 208`), driving out-of-fold variance inflation.

## Delete-one-date jackknife, cyclic rotation, and pre-cue placebo

- **Delete-one-date jackknife (refitting completely without each omitted date):**
  - Omit `2014-04-16`: `-0.032416`
  - Omit `2014-04-24`: `-0.043443`
  - Omit `2014-04-29`: `-0.006097`
  - Omit `2015-03-02`: `-0.045863`
  - Omit `2015-03-19`: `-0.025460`
  - Omit `2015-03-26`: `-0.028702`
  - Omit `2015-03-31`: `-0.045045`
  - Range: `[-0.045863, -0.006097]` — negative under every omission (0/7 positive).
- **Within-tag cyclic rotation control (`1,000` draws, runtime `0.48 s`):**
  - Observed `eq_gain = -0.028091`, rotation mean `-0.007691`, 95th percentile `+0.029615`, one-sided `p_rot = 0.8432`.
- **Pre-cue roll placebo (target = `prior_roll_5s` before `t_B1`, using 8 non-roll-change features + `cue`):**
  - `MSE_base = 1.012973`, `MSE_cue = 1.009560`, `eq_gain = +0.003414` (`+0.34%`), full `beta_cue = -0.330615` (negative in 7/7 folds: `-0.43960` to `-0.14043`).
  - Before the overlapping coda even begins, `overlap_entry = 1` anchors are already associated with slightly *less* prior rolling (`beta_cue = -0.331`), consistent with a shared bout/posture state rather than a post-cue lateral banking response.

## Held-out later-date transfer (frozen 7-date dev model, scored once)

`sw133b` had `157 / 157` blank `Focal` rows and contributed `0` anchors; the remaining six later primary tags retained `N = 93` anchors (`cue=1`: 28, `cue=0`: 65).

| Date | Tag | N | Cue1 | Cue0 | MSE_base | MSE_cue | Gain |
|---|---|---:|---:|---:|---:|---:|---:|
| `2015-04-01` | `sw091b` | 23 | 9 | 14 | 0.653516 | 0.650585 | `+0.002931` |
| `2015-04-07` | `sw097a` | 7 | 2 | 5 | 0.692309 | 0.680218 | `+0.012091` |
| `2015-04-10` | `sw100b` | 28 | 6 | 22 | 0.998428 | 0.992946 | `+0.005481` |
| `2016-04-12` | `sw103a` | 24 | 8 | 16 | 1.142890 | 1.138627 | `+0.004263` |
| `2016-04-24` | `sw115b` | 4 | 1 | 3 | 1.589537 | 1.562255 | `+0.027283` |
| `2016-05-13` | `sw134a` | 7 | 2 | 5 | 1.720560 | 1.721865 | `-0.001305` |
| **Equal-date** | — | **93** | **28** | **65** | **1.132873** | **1.124416** | **`+0.008457` (`+0.75%`)** |

Although the frozen dev model shows a small positive transfer (`+0.008457`, `+0.75%`) on later primary dates, it is below the `+1%` threshold, disappears completely on the 5 s roll peak excursion target (`-0.000243`), and cannot rescue a primary hypothesis that fails dev LODO (`-0.028091`), jackknife (`max = -0.006097`), cyclic rotation (`p = 0.8432`), and pre-cue placebo (`+0.003414`).

## Planned sensitivities

| Sensitivity | N (Cue1) | MSE_base | MSE_cue | Gain | Full `beta_cue` |
|---|---:|---:|---:|---:|---:|
| Alternate dev tags (`DEV_ALT`) | 355 (108) | 0.861270 | 0.875393 | `-0.014123` | `+0.01251` |
| Alternate later tags (`LATER_ALT`, frozen dev) | 85 (25) | 1.111681 | 1.107338 | `+0.004342` | — |
| Secondary target: 5 s roll peak excursion (dev) | 427 (121) | 0.591669 | 0.614670 | `-0.023001` | `-0.00391` (`p_rot=0.9321`) |
| Secondary target: 5 s roll peak excursion (later) | 93 (28) | 0.527622 | 0.527865 | `-0.000243` | — |
| Settled-roll subset (`prior_roll_path <= 15 deg`) | 234 (70) | 0.660207 | 0.671078 | `-0.010872` | `-0.01329` |
| IPI-verified distinct callers (`\|dIPI\| >= 0.15 ms`) | 363 (57) | 1.218345 | 1.241478 | `-0.023132` | `+0.26677` |
| Unspaced dev anchors | 686 (217) | 0.985235 | 1.031867 | `-0.046632` | `-0.16579` |
| Ridge `lambda = 1.0` | 427 (121) | 1.144545 | 1.173124 | `-0.028579` | `+0.02284` |
| Ridge `lambda = 10.0` (primary) | 427 (121) | 1.123958 | 1.152049 | `-0.028091` | `+0.03207` |
| Ridge `lambda = 50.0` | 427 (121) | 1.081868 | 1.108225 | `-0.026357` | `+0.05119` |
| Pre-B1 baseline (drop `during_roll_1s`) | 427 (121) | 1.147274 | 1.175929 | `-0.028655` | `+0.03213` |
| Immediate roll target `[t_B1, t_pred]` | 427 (121) | 0.360438 | 0.363363 | `-0.002925` | `+0.00027` |
| Strict clean entry (`prior_a_clicking = 0`) | 286 (112) | 0.782653 | 0.818719 | `-0.036065` | `+0.00808` |

## Largest counterexamples (`S19A` row locators)

- **Largest misses (where adding `cue` hurt squared error most):**
  - `2015-03-26` `sw085a` `row=1910` (`cue=1`, `A_row=1911`): `pre=21.2 deg`, `post=0.2 deg` (`exc=3.2 deg`), `pred_base=10.6`, `pred_cue=11.5`, `dSE=-0.36286`.
  - `2015-03-26` `sw085a` `row=1880` (`cue=1`, `A_row=1881`): `pre=9.9 deg`, `post=0.5 deg` (`exc=7.3 deg`), `pred_base=9.0`, `pred_cue=9.7`, `dSE=-0.29047`.
  - `2014-04-29` `sw119a` `row=3538` (`cue=1`, `A_row=3539`): `pre=28.6 deg`, `post=59.5 deg` (`exc=59.5 deg`), `pred_base=18.5`, `pred_cue=16.4`, `dSE=-0.26915` (negative fold `beta_cue` on `2014-04-29` pushed prediction downward on a true large roll).
  - `2015-03-26` `sw085a` `row=1808` (`cue=1`, `A_row=1809`): `pre=1.7 deg`, `post=0.0 deg` (`exc=1.5 deg`), `pred_base=6.5`, `pred_cue=7.0`, `dSE=-0.24506`.
- **Largest wins (where adding `cue` helped squared error most):**
  - `2015-03-26` `sw085a` `row=1810` (`cue=0`): `pre=0.9 deg`, `post=0.5 deg`, `pred_base=6.4`, `pred_cue=5.8`, `dSE=+0.23440`.
  - `2015-03-26` `sw085a` `row=1791` (`cue=0`): `pre=10.6 deg`, `post=1.9 deg`, `pred_base=8.3`, `pred_cue=7.6`, `dSE=+0.16494`.
  - `2015-03-26` `sw085a` `row=1884` (`cue=1`, `A_row=1885`): `pre=2.9 deg`, `post=22.9 deg`, `pred_base=8.6`, `pred_cue=9.4`, `dSE=+0.13961`.

## Independent verification and parity

1. **`score.py --selftest`:** Passed all 6 checks (linear solver max err `4.44e-16`, `+-pi` circular wraparound `175 -> -175 deg = 10.000000 deg`, bit-for-bit zero future sensor leakage, Schur-complement fast LODO exact parity `0.00e+00`, synthetic `+10 deg` planted recovery `gain=+0.10123`, `p_rot=0.0050`, and shared-state null `gain=-0.00040`, `p_rot=0.3881`).
2. **`check.py` (independent MAT v5 reader, `Decimal` timestamps, Cholesky `L L^T` solver, zero shared imports):** Passed all `42 / 42` parity assertions against `score.py`—exact integer equality on all counts (`3,933`, `102`, `427`, `121`, `306`, `93`, `28`, `65`, and all sensitivity subsets) and max float discrepancy `4.75e-07 < 1e-6` against 6-decimal-place reference scores.

```sh
python3 -I experiments/overlap-suite/iter05/score.py --selftest
python3 -I experiments/overlap-suite/iter05/score.py "$D" --details
python3 -I experiments/overlap-suite/iter05/check.py "$D"
```

## Claim limits

- This negative result retires the tested prediction that a companion coda overlapping within `[+0.010 s, +1.000 s]` predicts a larger 5-second circular body roll change (or 5-second peak roll excursion) by the tag wearer across these Dominica DTAG deployments.
- It does not rule out finer-scale lateral banking responses at shorter sub-second latencies, signed roll direction toward/away from the companion's bearing (which DTAG orientation alone without companion localization cannot measure), or roll responses conditional on specific coda types or social roles.
