# T-2441 · Frozen May 2018 (S04) transfer test of within-coda tempo slope contagion

**Transfer failed.** Freezing the exact ridge models (`M0` and `M1`, `lambda = 1.0`, `beta_A = +0.079031`) fitted on the 409 clean 2014–2016 Dominica triples from [T-2434](https://github.com/DenisSergeevitch/whales2human/pull/2434) (inheriting its modal-date-per-tag training rule) and scoring them **unchanged** on **85 strictly causal triples** across the 27 launch May 2018 ([S04](../../SOURCES.md#s04-may-recordings)) workbooks **increased** forecast error on both dates and all three tags: equal-date MSE rose from `0.097821` to `0.105351` (`ΔMSE = −0.007530`, **−7.70%**; pooled `−0.005422`, **−6.50%**). However, post hoc diagnostics show the loss depends heavily on a single workbook (`sw143a_Coda_7.xls`, 12 triples; without it equal-date MSE is **+7.38%**, pooled **+3.29%**), the within-date workbook bootstrap 95% CI is wide (**−41.09% to +12.51%**), and a within-date association remains (`p_shift = .036`; within-date slopes on `z_A` after M1's frozen base terms are `+0.0804` and `+0.0727`). Thus, **the calibrated frozen rule failed to transfer on these two dates**, while the within-date association is not refuted and coda type remains an unresolved rival.

2026-12-24 · failed transfer · @kviz781 with Antigravity (Gemini) · [#2441](https://github.com/DenisSergeevitch/whales2human/pull/2441) · parent [#2434](https://github.com/DenisSergeevitch/whales2human/pull/2434) · [frozen plan](../../experiments/coda-contour-may-transfer/plan.md) committed before scoring in [`d2c4674c1`](https://github.com/kviz781/whales2human/commit/d2c4674c180a9f3896f2a0a23744a612ecf67cc3) · [scorer](../../experiments/coda-contour-may-transfer/score.py) · [independent checker](../../experiments/coda-contour-may-transfer/check.py) · [replay](../../experiments/README.md#t-2441--may-2018-transfer-of-within-coda-tempo-slope-contagion).

## Primary frozen transfer result

Training used all 409 clean 2014–2016 triples from [S19A](../../SOURCES.md#s19a-retagged-deployment) (`sw133b` excluded, cross-tag duplicates screened, modal `S01` date per tag per `#2434`; using per-row `S01` dates gives 371 training triples and `beta_A = +0.0518`, which also fails in May). Testing used the 27 SHA-256-verified launch workbooks from [S04](../../SOURCES.md#s04-may-recordings) (excluding the 3 launch-excluded workbooks `sw140b_Coda_19`, `21`, `26` per the repo's launch rule), with zero refitting.

| Slice | Triples (dates) | M0 MSE | M1 MSE | Equal-date ΔMSE (rel %) | Pooled ΔMSE (rel %) |
| --- | --- | ---: | ---: | ---: | ---: |
| **Primary (all 27 launch workbooks)** | 85 (2) | 0.097821 | 0.105351 | **−0.007530 (−7.70%)** | **−0.005422 (−6.50%)** |
| Date `2018-05-20` (`sw140a`, `sw140b`) | 58 (1) | 0.058397 | 0.060148 | −0.001752 (−3.00%) | −0.001752 (−3.00%) |
| Date `2018-05-23` (`sw143a`) | 27 (1) | 0.137246 | 0.150554 | −0.013307 (−9.70%) | −0.013307 (−9.70%) |
| Tag `sw140a` | 12 (1) | 0.061549 | 0.068367 | −0.006818 (−11.08%) | −0.006818 (−11.08%) |
| Tag `sw140b` | 46 (1) | 0.057574 | 0.058005 | −0.000430 (−0.75%) | −0.000430 (−0.75%) |
| Tag `sw143a` | 27 (1) | 0.137246 | 0.150554 | −0.013307 (−9.70%) | −0.013307 (−9.70%) |

## Pre-specified controls and sensitivities

| Check | Triples (dates) | Equal-date ΔMSE (rel %) | Pooled ΔMSE (rel %) |
| --- | --- | ---: | ---: |
| Within-date shifted `A` null (1,000 perms) | 85 (2) | median −0.015654 (p95 −0.008391, *p*_shift = .036) | — |
| Same click count (`n_prev == n_next`) | 60 (2) | **−0.016945 (−44.43%)** | −0.013162 (−31.63%) |
| IPI-distinct callers (`\|ΔIPI\| >= 0.30` ms) | 34 (2) | −0.012450 (−7.98%) | −0.006337 (−5.61%) |
| Excluding `sw140a` (1 tag per date) | 73 (2) | −0.006869 (−7.05%) | −0.005193 (−5.97%) |
| Matched reverse-time subset: **past `A`** | 77 (2) | −0.006691 (−6.45%) | −0.005119 (−5.97%) |
| Matched reverse-time subset: **future `A` placebo** | 77 (2) | −0.009187 (−8.86%) | −0.008502 (−9.91%) |

## Post hoc diagnostics (added after review)

1. **Leave-one-workbook-out sensitivity (`score.py`):** The 85 triples come from 15 contributing workbooks, and **9 of 15 workbooks favor `M1`**. A single workbook, `sw143a_Coda_7.xls` (12 triples), drives the overall loss: dropping it flips the result to **+7.38% equal-date (+3.29% pooled)**. Within-date workbook-cluster bootstrap (10,000 resamples, seed `20261224`) gives a 95% CI of **−41.09% to +12.51%**, which includes the 2014–2016 training gain (`+6.44%`), confirming that this 2-date / 15-workbook sample is underpowered.
2. **Calibration failure rather than an over-sized weight:** After subtracting `M1`'s frozen base terms, the within-date OLS slope on standardized `z_A` is **`+0.0804`** on `2018-05-20` and **`+0.0727`** on `2018-05-23` — bracketing the frozen weight `+0.079031`. Together with `p_shift = .036`, this shows the calibrated frozen forecast failed on these two May 2018 dates (due to base-term/offset shift), while a within-date association remains unrefuted.
3. **Slice scope and unresolved rivals:** Loss occurred on the listed aggregate slices above (note that `IPI-distinct` triples on `2018-05-20` alone improved by `+4.64%`). Moreover, `S04` lacks independent caller localization (non-wearer IPIs are noisy) and has no coda-type baseline, so coda-type carryover remains an unresolved rival (as in `#2434`).

## Independent verification

An independent checker ([`check.py`](../../experiments/coda-contour-may-transfer/check.py), Python stdlib + `xlrd` only, no NumPy/pandas, Gaussian-elimination ridge solver) verified all 29 SHA-256 digests (`S19A`, `S01`, and 27 `S04` workbooks) and reproduced the 409 training triples, frozen `beta_A = +0.079031`, 85 May test triples, and equal-date `ΔMSE = −0.00752967` to `< 1e-9`.

## Limits and next step

May 2018 supplies only two dates (`2018-05-20` and `2018-05-23`) and 15 contributing workbooks from the same Dominica population, without independent localization or coda-type labels. This result retires the calibrated frozen 2014–2016 ridge rule on these two dates; any future test needs a coda-type-controlled baseline and independently localized multi-whale exchanges on new encounters.

## Sources

- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag, Gero, Paradise & Diamant (2026) / DSWP (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605...`).
- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024) / Project CETI / DSWP (`DominicaCodas.csv`, SHA-256 `53dd44fb...`, training dates only).
- [S04](../../SOURCES.md#s04-may-recordings): Gubnitsky, Mevorach, Gero, Gruber & Diamant (2025) / DSWP / CETI / Haifa (27 launch May 2018 `.xls` workbooks verified against `experiments/inputs.sha256`; reuse terms unclear).
