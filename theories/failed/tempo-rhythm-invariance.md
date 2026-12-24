# T-2459 · Does a sperm whale coda's relative rhythm stay invariant when made faster?

**Verdict:** **Inconclusive (mixed results across oceans under the frozen plan; exact isometric scaling is not supported in Pacific or Mediterranean, while Caribbean `S01` misses the `.0125` threshold and `S19A` cannot falsify a negative sign).** Relative rhythm spread `SD(ln ICI)` shifts strongly negatively with tempo in the Pacific (`S02`: uneven `−0.3195`, `p = .0001`, 90 d; even `−0.1531`, `p = .0001`, 93 d) and Mediterranean (`S782M`: uneven `−0.1946`, `p = .0037`, 52 d; even `−0.1609`, `p = .092`, 15 d). After excluding all `*-NOISE` labels and normalizing `S01` date separators (`/` vs `-`), Caribbean `S01` uneven codas are `+0.1630` across 55 dates (`p = .0228`, missing the frozen `α = 0.0125` threshold), and its positive sign comes entirely from `1+1+3` (all other `S01` uneven types average **−0.4737** on 18 dates, `p = .0001`). Deduplicated Dominica single tagged wearers (`S19A` `Focal == 1`, which overlap `S01`'s 2014–2016 recordings) give `+0.1928` (`95% CI [−0.1621, +0.5003]`, `p = .2965`, 10 d), which neither confirms nor falsifies a negative sign. Per the frozen plan's rule for mixed cross-ocean / single-wearer results, the verdict is **Inconclusive**.

- **PR:** [#2459](https://github.com/DenisSergeevitch/whales2human/pull/2459) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Parent track:** [T-1644](ratios.md) ("Does the ratio of gaps hold still when one whale makes the same type faster?")
- **Frozen plan:** [experiments/tempo-rhythm-invariance/plan.md](../../experiments/tempo-rhythm-invariance/plan.md)
- **Primary scorer:** [experiments/tempo-rhythm-invariance/score.py](../../experiments/tempo-rhythm-invariance/score.py)
- **Independent stdlib checker:** [experiments/tempo-rhythm-invariance/check.py](../../experiments/tempo-rhythm-invariance/check.py) (agrees to `5.551e-17 < 1e-9` across all 4 cohorts)
- **Stage / status:** Exploratory Stage 2 cross-ocean structural test on reused catalogues (`S02`, `S01`, `S782M`, `S19A`). No listener claim; `README.md` discovery table and `assets/progress.json` unchanged.

## Question and frozen hypotheses

If a whale scales a coda proportionally (`ICI_k -> c * ICI_k`), then `ln(c * ICI_k) = ln(c) + ln(ICI_k)` shifts every log-interval by the same constant, leaving `SD(ln ICI)` mathematically invariant (`rho = 0`). We tested three competing predictions within every `(date, coda_type)` cell (`n >= 10` codas, `4 <= nClicks <= 40`, all `ICI_k > 0.005 s`, excluding all `*NOISE*` labels, with normalized `S01` dates and cross-tag deduplication of shared `Focal == 1` codas in `S19A`), split into **even** (`type median SD(ln ICI) < 0.25`) and **uneven** (`>= 0.25`) types:

1. **Exact isometric scaling (`rho = 0`):** `SD(ln ICI)` does not vary with `tempo = mean(ln ICI)`.
2. **Biomechanical floor (`rho > 0` in uneven types):** Short gaps hit a floor, forcing long gaps to compress disproportionately when codas speed up.
3. **Fixed additive motor/annotation jitter (`rho < 0` in even types):** Constant absolute timing noise inflates relative log-spread at shorter tempos.

The frozen cross-ocean rule required the **same sign** and two-sided date sign-flip `p <= 0.0125` in at least **two of three oceans** (`S02`, `S01`, `S782M`) **AND the same sign in single-wearer `S19A`**, with mixed results classified as **Inconclusive**.

## Primary results (corrected `*-NOISE` exclusion, normalized `S01` dates, deduplicated `S19A`)

Equal-date mean Spearman `rho(tempo, SD(ln ICI))` with 10,000-flip date sign-flip `p` and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`):

| Cohort | Subset | Cells (Dates, Codas) | Mean `rho` (`SD`) | 95% CI | `p` (sign-flip) | Pos / Neg dates | Mean `rho` (`IQR`) | `p` (`IQR`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **S02 Pacific** | All | 420 (146, 12,215) | **−0.2553** | [−0.3080, −0.2030] | **.0001** | 26 / 120 | −0.1802 | .0001 |
| **S02 Pacific** | Even | 215 (93, 7,689) | **−0.1531** | [−0.2176, −0.0862] | **.0001** | 27 / 66 | −0.1388 | .0001 |
| **S02 Pacific** | Uneven | 205 (90, 4,526) | **−0.3195** | [−0.3930, −0.2425] | **.0001** | 16 / 74 | −0.1998 | .0001 |
| **S782M Mediterranean** | All | 123 (56, 2,782) | **−0.1674** | [−0.2766, −0.0584] | **.0041** | 21 / 35 | −0.1740 | .0028 |
| **S782M Mediterranean** | Even | 28 (15, 521) | −0.1609 | [−0.3422, −0.0017] | .0920 | 6 / 9 | −0.1849 | .0606 |
| **S782M Mediterranean** | Uneven | 95 (52, 2,261) | **−0.1946** | [−0.3149, −0.0745] | **.0037** | 19 / 33 | −0.1976 | .0028 |
| **S01 Caribbean** | All | 148 (81, 6,692) | +0.0459 | [−0.0384, +0.1308] | .2784 | 46 / 35 | +0.0489 | .2341 |
| **S01 Caribbean** | Even | 79 (57, 2,745) | −0.0401 | [−0.1197, +0.0381] | .3199 | 25 / 32 | −0.0575 | .1351 |
| **S01 Caribbean** | Uneven | 69 (55, 3,947) | +0.1630 | [+0.0282, +0.2928] | .0228 | 37 / 18 | +0.1945 | .0049 |
| **S19A Dominica wearers (dedup)** | All | 29 (13, 1,122) | +0.1510 | [−0.1069, +0.3882] | .2605 | 8 / 5 | +0.1768 | .0970 |
| **S19A Dominica wearers (dedup)** | Even | 13 (9, 288) | +0.1024 | [−0.1112, +0.3135] | .3872 | 5 / 4 | +0.0579 | .5619 |
| **S19A Dominica wearers (dedup)** | Uneven | 16 (10, 834) | +0.1928 | [−0.1621, +0.5003] | .2965 | 7 / 3 | +0.2512 | .0889 |

### Pre-specified guards and data-hygiene notes

1. **Single-whale verification (`S19A` `Focal == 1`):** `S19A` overlaps `S01`'s 2014–2016 Dominica recordings, and 37 of 57 eligible `sw119a` codas also appeared on `sw119b` as `Focal == 1`. After cross-tag deduplication (counting shared codas once via `<= 2 ms` ICI match within date), `S19A` uneven gives `+0.1928` (`95% CI [−0.1621, +0.5003]`, `p = .2965`), which fails to confirm the Pacific/Mediterranean negative sign **but cannot falsify a negative sign either**, yielding **Inconclusive** under the frozen plan.
2. **Per-clan breakdown in `S02`:** Every Pacific vocal clan with `>= 5` dates had a **negative** uneven mean `rho`: `FP` `−0.5056` (`p = .0001`, 20 d), `SH` `−0.3993` (`p = .0018`, 18 d), `REG` `−0.3699` (4 d; even `−0.2528`, `p = .0001`, 42 d), `PALI` `−0.3604` (`p = .0133`, 11 d), `PO` `−0.1868` (`p = .0121`, 14 d), `RI` `−0.1858` (`p = .141`, 15 d), `SI` `−0.1009` (`p = .364`, 9 d).
3. **Alternative spread metric (`IQR(ln ICI)`):** Matches every cohort's direction (`S02` uneven `−0.1998`, `p = .0001`; `S782M` uneven `−0.1976`, `p = .0028`; `S01` uneven `+0.1945`, `p = .0049`; `S19A` uneven `+0.2512`, `p = .0889`).

## Post hoc mechanism: coda-type-specific gap elasticity

To inspect why Caribbean `S01` uneven codas are positive (`+0.1630`) while Pacific and Mediterranean are negative, we committed two post hoc analyses directly in `score.py`:
- **Excluding `1+1+3` from `S01` uneven codas:** The positive `S01` sign comes entirely from `1+1+3`. Across all other `S01` uneven types (`21` cells, `18` dates, `453` codas), `mean rho = −0.4737` (`95% CI [−0.6058, −0.3233]`, `p = .0001`, 16/18 negative dates).
- **Pooled within-cell gap elasticities `d(ln ICI_k) / d(tempo)`** (equal to `1.000` for every gap under exact isometric scaling):
  - **Mediterranean `47`** (16 cells, 274 codas; median ICIs `[0.029, 0.034, 0.156]` s): `mean_cell_rho = +0.6474`, pooled elasticities `[0.186, 0.683, 2.130]`.
  - **Caribbean `1+1+3`** (48 cells, 3,494 codas in `S01`; 14 cells, 773 codas in `S19A`): `mean_cell_rho = +0.3213` (`S01`) and `+0.2135` (`S19A`), pooled elasticities `[1.318, 1.211, 0.631, 0.839]` (`S01`) and `[1.373, 1.211, 0.562, 0.855]` (`S19A`).
  - **Mediterranean `43`** (21 cells, 760 codas; median ICIs `[0.152, 0.149, 0.305]` s): `mean_cell_rho = −0.8377`, pooled elasticities `[1.308, 1.264, 0.428]`.
  - **Caribbean `4D`** (9 cells, 168 codas; median ICIs `[0.250, 0.159, 0.109]` s): `mean_cell_rho = −0.4960`, pooled elasticities `[0.350, 0.944, 1.706]`.

## Verification and reproducibility

- `score.py --self-test` passed on synthetic isometric (`rho = +0.0324`), biomechanical-floor (`rho = +0.6201`), and additive-jitter (`rho = −0.5693`) series.
- Independent pure-Python stdlib `check.py` (no NumPy/pandas/SciPy) verified all four SHA-256 digests, all eligible coda counts (`19,408` / `8,033` / `4,466` / `1,343`), cell counts, date counts, and equal-date mean `rho` values to `max_abs_diff = 5.551e-17 < 1e-9`.
- **What to preserve:** Exact isometric scaling does not hold in Pacific or Mediterranean catalogues, while Caribbean/Dominica results are mixed and type-dependent (driven by `1+1+3` vs. `−0.47` across other `S01` uneven types). Any future test of gap-specific elasticity should be frozen per coda structure on single localized callers with independent type labels.
