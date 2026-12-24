# T-2466 · No coupling detected between spectral peak frequency, spectral stability, and coda tempo in 2023 Galápagos codas (S03)

**Verdict:** **Failed biomechanical-coupling prediction (no coupling detected).** Out of `685` eligible 2023 Galápagos codas (`S03`), the two primary tests use **`364` codas in `30` `(date, nClicks) >= 8` cells across `19` dates** and detect no statistically significant correlation between coda tempo `mean(ln ICI)` and either first spectral peak frequency (`mean_pk1`) or within-coda spectral mismatch (`mismatchpct`):
- **`mean_pk1` vs. `tempo` (primary: 364 codas, 30 cells, 19 dates):** `mean rho = −0.0851` (`95% CI [−0.2291, +0.0633]`, `p = .290`, 9 pos / 10 neg dates); at `>= 5` (495 codas, 52 cells, 22 dates): `−0.0648` (`p = .358`, 12/10).
- **`mismatchpct` vs. `tempo` (primary: 364 codas, 30 cells, 19 dates):** `mean rho = +0.0347` (`95% CI [−0.0844, +0.1497]`, `p = .575`, 10 pos / 9 neg dates); at `>= 5` (489 codas, 51 cells, 22 dates): `+0.0262` (`p = .653`, 10/12).
- **`mean_pk2` vs. `tempo` (`>= 5`, 343 codas, 21 dates):** `−0.0077` (`95% CI [−0.1539, +0.1344]`, `p = .926`).
- **`mean_pk1` vs. `nClicks` within date (`>= 10`, 677 codas, 22 dates):** `+0.0149` (`95% CI [−0.0884, +0.1205]`, `p = .784`, 11 pos / 11 neg).

**Precision bounds and plan note:** For `mean_pk1` vs. `tempo`, the 95% CI is `[−0.2291, +0.0633]`, so **negative couplings down to about `−0.23` remain possible** (the frozen plan's remark about ruling out `|rho| > ~0.20` was **not** met for `mean_pk1`; within-vowel intervals are wider still). For `mismatchpct` (`[−0.0844, +0.1497]`), `mean_pk2` (`[−0.1539, +0.1344]`), and `mean_pk1` vs. `nClicks` (`[−0.0884, +0.1205]`), the bounds are tighter. Because `S03` pools unidentified callers without depth or orientation controls, this non-significant average shows **no coupling detected** rather than establishing independence within an individual whale.

- **PR:** [#2466](https://github.com/DenisSergeevitch/whales2human/pull/2466) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Frozen plan:** [experiments/s03-spectral-tempo-coupling/plan.md](../../experiments/s03-spectral-tempo-coupling/plan.md)
- **Primary scorer:** [experiments/s03-spectral-tempo-coupling/score.py](../../experiments/s03-spectral-tempo-coupling/score.py)
- **Independent stdlib checker:** [experiments/s03-spectral-tempo-coupling/check.py](../../experiments/s03-spectral-tempo-coupling/check.py) (agrees to `2.776e-17 < 1e-9` across all 6 checks)
- **Stage / scope:** Stage 2 coda acoustic structure on `S03` (no listener claim). `README.md` discovery table and `assets/progress.json` unchanged.

## Primary and guard results (frozen)

Equal-date mean Spearman `rho` with 10,000-flip two-sided date sign-flip `p` and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`):

| Test / Guard | Grouping | Cells (Dates, Codas) | Mean `rho` | 95% CI | `p` (sign-flip) | Pos / Neg dates |
| --- | --- | --- | --- | --- | --- | --- |
| **Primary 1: `mean_pk1` vs `tempo`** | `(date, nClicks) >= 8` | 30 (19, 364) | −0.0851 | [−0.2291, +0.0633] | .2901 | 9 / 10 |
| **Primary 2: `mismatchpct` vs `tempo`** | `(date, nClicks) >= 8` | 30 (19, 364) | +0.0347 | [−0.0844, +0.1497] | .5747 | 10 / 9 |
| **Sensitivity: `mean_pk1` vs `tempo`** | `(date, nClicks) >= 5` | 52 (22, 495) | −0.0648 | [−0.1958, +0.0633] | .3579 | 12 / 10 |
| **Sensitivity: `mismatchpct` vs `tempo`** | `(date, nClicks) >= 5` | 51 (22, 489) | +0.0262 | [−0.0833, +0.1357] | .6534 | 10 / 12 |
| **Guard: `mean_pk2` vs `tempo`** | `(date, nClicks) >= 5` | 41 (21, 343) | −0.0077 | [−0.1539, +0.1344] | .9260 | 12 / 9 |
| **Guard: `mean_pk1` within vowel `a`** | `(date, nClicks) >= 5` | 9 (7, 53) | −0.1268 | [−0.5210, +0.2763] | .5772 | 3 / 4 |
| **Guard: `mean_pk1` within vowel `i`** | `(date, nClicks) >= 5` | 13 (12, 89) | −0.0967 | [−0.3579, +0.1726] | .5123 | 5 / 7 |
| **Guard: `mean_pk1` vs `nClicks`** | `date >= 10` | 22 (22, 677) | +0.0149 | [−0.0884, +0.1205] | .7837 | 11 / 11 |

## Verification and what to preserve

- `score.py --self-test` passed on synthetic independent (`rho = +0.0644`) and coupled (`rho = +0.8339`) series.
- Independent pure-Python stdlib `check.py` verified the `S03` SHA-256 digest, eligible coda count (`685`), cell/date counts, and equal-date mean `rho` across all 6 checks to `max_abs_diff = 2.776e-17 < 1e-9`.
- **What to preserve:** No spectral-tempo coupling was detected on `S03` (`364` primary codas on `19` dates; `685` eligible total), though negative `mean_pk1` correlations down to about `−0.23` remain within the 95% CI. Testing within-whale coupling requires single-caller on-axis calibrated recordings with depth and orientation controlled.
