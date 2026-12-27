# Out-of-Run Nonlinear & Flat-Amplitude Audit of `T-2513` (`S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-t2513-nonlinear-amp-control`
**Frozen plan commits (before scoring):** `3fcd4dc3c1` + pre-scoring notes `12cf779dde`, `fa0b6b6402` ([plan.md](../../experiments/norway-t2513-nonlinear-amp-control/plan.md))
**Stage:** Stage 3 (within-whale biosonar / detector-timing & nonlinear trigger-walk audit; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Verdicts:** **`VERDICT_NONLINEAR_CONTROL: COLLAPSES_UNDER_NONLINEAR_CONTROL`** · **`VERDICT_FLAT_AMP_SUBSET: FLAT_AMP_NULL`**

## Question

Following [`research/norway-echo-doublet-tag-audit`](https://github.com/sliday/whales2human/tree/research/norway-echo-doublet-tag-audit) (`44fd3ab39c`), after excluding `ECHO_4`, **`OTHER_24` (`24`t, `45,621`w, `19`d)** still retained `mark_ppeak = +0.03417`, `mark_sel90 = +0.03355`, `0/24` tags positive on `Δp_open` (`−0.0942 dB`, trigger-early time-walk polarity), and linear within-half OLS residualized `score_resid_both = +0.02055 (p = 0.005)`.

Here we test [`T-2513`](buzz-phase-continuity.md) using **5-fold run-level cross-validation per tag** (zero run-phase leakage, negligible overfitting `df / n < 0.002`) fitting additive trigger shifts in **milliseconds** (`1000.0 * g @ Q16`, then `g_corr = np.maximum(g - 0.001 * pred_ms, 1e-4)` before `np.log`) — plus a **zero-model, zero-`df` flat-amplitude-parity subset** (`|d_p|, |d_s| <= 0.15 dB` in both disjoint halves).

## Inputs & Checksums

- **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`data_sheet_2.zip` SHA-256 `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): `28` `C_table_*.mat` files (`sfromtot`, `ppeak`, `sel90`, `clipped`).
- Derived summaries only; zero raw rows or source locators redistributed. Exploratory audit on previously studied `S243C` encounters (zero new encounters, zero listener claim).

## Primary Results — 5-Fold Run-CV Controls & Flat-Amplitude Subset

### `OTHER_24` (`45,621`w / `19`d, primary) & `ALL_28` (`51,474`w / `23`d)

| Estimator | `OTHER_24` Mean [95% day CI] | `p_up` (`Δ p_2s`) | `LOYO` range | `ALL_28` Mean [95% day CI] | `p_up` |
| --- | --- | --- | --- | --- | --- |
| **`sc_raw`** (baseline) | **`+0.03067`** `[+0.01466, +0.05222]` | `0.001` (—) | `[+0.02299, +0.03590]` | `+0.03068` `[+0.01661, +0.04680]` | `0.001` |
| **`sc_cv_linear`** (`4`p) | **`+0.01609`** `[−0.01729, +0.04011]` | **`0.061`** (`0.062`) | `[+0.00938, +0.03027]` | `+0.01693` `[−0.01265, +0.03724]` | `0.025` |
| `sc_cv_cubic` (`16`p, hc) | `+0.03333` `[+0.01503, +0.06099]` | `0.001` (`0.828`) | `[+0.02160, +0.04055]` | `+0.03188` `[+0.01554, +0.05565]` | `0.001` |
| **`sc_cv_bin`** (`6×6`, `72`b) | **`+0.01542`** `[−0.00302, +0.03539]` | **`0.042`** (**`0.018`**) | `[+0.00901, +0.02155]` | `+0.01669` `[+0.00137, +0.03221]` | `0.015` |
| **`sc_cv_abs_cubic`** (`16`p, abs) | **`+0.01992`** `[−0.00065, +0.04142]` | `0.011` (**`0.039`**) | `[+0.01349, +0.02725]` | `+0.02225` `[+0.00458, +0.03848]` | `0.003` |
| **`flat_amp_015`** (`<= 0.15 dB`) | **`+0.00324`** `[−0.01414, +0.01748]` (`22,129`w, `18`d) | **`0.331`** (—) | `[+0.00016, +0.00796]` | **`+0.00006`** `[−0.01455, +0.01239]` (`24,896`w, `22`d) | **`0.478`** |
| `flat_amp_025` (`<= 0.25 dB`) | `+0.02117` `[+0.00675, +0.03684]` (`32,329`w, `18`d) | `0.001` (—) | `[+0.01606, +0.02645]` | `+0.01766` `[+0.00480, +0.03008]` (`36,360`w, `22`d) | `0.001` |

On `ECHO_4` (`5,853`w / `4`d): `sc_raw = +0.03075`, `sc_cv_linear = +0.02088`, `sc_cv_cubic = +0.02499`, `sc_cv_bin = +0.02269`, `sc_cv_abs_cubic = +0.03333`, **`flat_amp_015 = −0.01429 [−0.02936, +0.00209]` (`2,767`w, `p_up = 0.866`)**, `flat_amp_025 = +0.00186 (p_up = 0.447)`.

### Post-Hoc Diagnostic · Amplitude-Parity Dose–Response Across `T-2513` Windows

Because `flat_amp_015` collapsed to **`+0.00006`** while `flat_amp_025` jumped to **`+0.01766`** (`+0.02117` in `OTHER_24`), we computed a post-hoc bin check of `max(|d_p1|, |d_p2|, |d_s1|, |d_s2|)` (note: unfiltered bin counts include `24` windows on a day below the `>= 10` runs / `>= 20` windows floor):

| `max(\|d_p\|, \|d_s\|)` Bin | `ALL_28` `n` (`days`) | `ALL_28` `score_raw` (`p_up`) | `signs [−1, 0, +1]` | `sd(d_gap1)` | `OTHER_24` `score_raw` (`p_up`) |
| --- | ---: | ---: | --- | ---: | ---: |
| **`<= 0.15 dB`** | `24,920` (`22`d) | **`+0.00006`** (**`0.478`**) | `[2,892, 18,840, 3,188]` | `0.0142` | **`+0.00324`** (**`0.331`**) |
| `0.15–0.25 dB` | `11,483` (`22`d) | **`+0.04005`** (`0.001`) | `[2,150, 6,797, 2,536]` | `0.0254` | **`+0.04148`** (`0.002`) |
| `0.25–0.50 dB` | `8,916` (`22`d) | **`+0.05188`** (`0.001`) | `[2,263, 3,952, 2,701]` | `0.0426` | **`+0.04431`** (`0.002`) |
| `> 0.50 dB` | `6,155` (`23`d) | **`+0.08592`** (`0.001`) | `[1,964, 1,688, 2,503]` | **`0.1322`** | **`+0.07462`** (`0.001`) |

**Key takeaway:** In the `48.4%` (`24,896` retained / `24,920` total) of `T-2513` windows without alternating amplitude/energy (`max(|d_p|, |d_s|) <= 0.15 dB`), there are **`6,080` non-tie decided windows** and `sd(d_gap1) = 0.0142` (~`3×` the `±0.005` deadzone), yet agreement is **`+0.00006` (`p = 0.478`, `12/22` days positive)**. Every bit of `T-2513`'s `+0.03068` timing agreement lives inside windows where `ppeak` or `sel90` also alternates by `> 0.15 dB`, rising monotonically `+0.000 → +0.040 → +0.052 → +0.086` as `sd(d_gap1)` grows nearly `10×` (`0.0142 → 0.1322`).

### `G4` · Synthetic Calibration (`20` runs × `100` windows = `2,000` per plant, `PASS`)

| Plant | `sc_raw` | `sc_cv_linear` | `sc_cv_cubic` | `sc_cv_bin` (`6×6`) | `sc_cv_abs_cubic` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `true_alt_indep_amp` (`exp(±0.12)` + indep. `p`/`s`) | `+1.0000` | **`+1.0000`** | **`+1.0000`** | **`+1.0000`** | **`+1.0000`** |
| `nonlinear_step_timewalk` (`−3 ms * (p > 180) + jit`) | `+1.0000` | `+0.0770` | `+0.0235` | **`+0.0165`** | `+0.0230` |
| `saturating_sigmoid_timewalk` (`−2.5 ms * tanh + jit`) | `+1.0000` | `+0.1160` | **`+0.0420`** | **`+0.0330`** | `+0.0345` |

## Limits & Interpretation

- **Why `sc_cv_cubic` remained `+0.03333` while `sc_cv_linear` (`+0.01609`), `sc_cv_bin` (`+0.01542`), and `sc_cv_abs_cubic` (`+0.01992`) all crossed zero in `OTHER_24`:** Half-centered cubic polynomial terms on heavy-tailed buzz clicks can slightly overshoot extreme amplitude pairs out-of-run (`p_2s = 0.828` vs raw), whereas the nonparametric `6×6` quantile-bin model (`Δ = −0.01525, p_2s = 0.018`) and absolute-SPL cubic (`Δ = −0.01075, p_2s = 0.039`) both produce statistically significant drops with 95% CIs including zero.
- **What cannot be excluded without waveforms:** `flat_amp_015 = +0.00006` proves `T-2513`'s timing agreement requires alternating amplitude/energy (`> 0.15 dB`), but cannot distinguish (a) **detector trigger time-walk / multi-pulse locking** creating both timing and level alternation from (b) **genuine biological alternating buzz production** that co-modulates click source level and ICI simultaneously (without ever occurring at constant amplitude). Note `T-2513` is already `UNRESOLVED` on Stage 3; neither `README.md` nor `assets/progress.json` changes.

## Verification & Reproduction

- `test_score.py`: `4/4 OK` (`1.010s`).
- Independent dense-matrix `check.py` (zero imports from `score.py`, `72`-col dense one-hot Gram matrix): **`MAX ABS DIFF: 3.469e-18`** across all 8 checks (`6` exact `0.000e+00`, `other24_flat015_score` `8.674e-19`, `other24_cv_linear` `3.469e-18`).

```sh
cd experiments/norway-t2513-nonlinear-amp-control && python3 -m unittest -v test_score.py
python3 -I experiments/norway-t2513-nonlinear-amp-control/score.py \
  --s243c-dir S243C_DIR --out experiments/norway-t2513-nonlinear-amp-control/results.json
python3 -I experiments/norway-t2513-nonlinear-amp-control/check.py \
  --s243c-dir S243C_DIR --results experiments/norway-t2513-nonlinear-amp-control/results.json
```

## Next Step

Obtain raw stereo waveform clips (or multi-pulse `p0`/`p1` peak-timing tables) for high-alternation `S243C` runs (`> 0.50 dB` bin, `score = +0.08592`, e.g., `sw09_153a`, `sw16_136a`, `sw17_179a`) — or pivot to an independent acoustic archive with verified click-vs-echo labeling (e.g. `S-AZORES-ECHO` `sw17_196a`) to test whether `> 0.15 dB` amplitude-coupled alternation exists at the emitted source.
