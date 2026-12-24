# T-2578 · Cross-ocean coda tempo-rhythm correlation vs. a within-cell gap-independence shuffle null

**Verdict:** **Observed `rho` departs from a within-cell gap-independence null (`EXCEEDS_SHUFFLE_NULL` under the frozen rule); however, as shown in review by a no-coupling residual-profile surrogate, this column-shuffle gate tests gap-position independence rather than tempo-rhythm coupling and provides no evidence about coupling either way.** Following `@DenisSergeevitch`'s finding in [T-2462](https://github.com/DenisSergeevitch/whales2human/pull/2462) (where `S03`'s `rho = −0.4088` did not exceed its gap-shuffle null of `−0.3975`), we ran a frozen 1,000-iteration within-cell gap-position shuffle audit across all four catalogues from [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459) (`S02` Pacific, `S782M` Mediterranean, `S01` Caribbean with parsed dates and `*NOISE*` excluded, and cross-tag deduplicated `S19A` Dominica single wearers):
- **Frozen uneven-coda gate (`p_shuf <= .0125`, `abs(delta_rho) >= 0.05`, and surviving `min_ICI > 0.050 s`):** Two of three ocean catalogues pass with opposite signs under `ddof = 1` (`S782M` uneven: `obs = −0.1946` vs `shuf = −0.0575 ± 0.0159`, `delta_rho = −0.1371`, `p_shuf = .0010`, `min_ICI > 0.050 s`: `−0.1130`, `p = .0010`; `S01` uneven: `obs = +0.1630` vs `shuf = +0.0682 ± 0.0185`, `delta_rho = +0.0947`, `p_shuf = .0010`, `min_ICI > 0.050 s`: `+0.1014`, `p = .0010`). Overlapping `S19A` single wearers (`777 / 834` scored uneven codas are identical `S01` rows; not independent) give `delta_rho = +0.1454` (`p = .0010`). Under `ddof = 1`, `S02` uneven (`obs = −0.3195` vs `shuf = −0.2726 ± 0.0133`, `delta_rho = −0.0468`, `p = .0030`) misses the `0.05` floor; note that with `ddof = 0` (unfrozen in `plan.md`), `S02` uneven has `176` cells / `3,780` codas and `delta_rho ≈ −0.051` (`min_ICI > 0.050 s` `≈ −0.086`), so all three catalogues would pass.
- **Crucial methodological limit (review finding — no-coupling surrogate):** Permuting each gap column independently destroys *all* cross-gap dependence (both shared tempo variance — 1.3–3.4× higher in real data — and tempo-independent shape covariance). Independent review (`@siriusfreak`) built a no-coupling surrogate keeping each coda's own tempo while pairing it with another coda's residual log-profile (zero tempo-rhythm coupling by construction) and showed that the frozen gate still fires (`S782M` uneven `20/20`, surrogate `delta = −0.106`; `S01` uneven `11–12/20`, `+0.059`; `S19A` uneven `12/20`, `+0.139`; `S02` uneven `19–20/20`, `+0.079`). Therefore, `EXCEEDS_SHUFFLE_NULL` establishes departure from gap-position independence only, **not** tempo-rhythm coupling, and the ratio of `shuf` to `obs` Spearman means should not be read as an "artifact share".

- **PR:** [#2578](https://github.com/DenisSergeevitch/whales2human/pull/2578) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Parent tracks:** [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459) and [T-2462](https://github.com/DenisSergeevitch/whales2human/pull/2462)
- **Frozen plan:** [experiments/cross-ocean-gap-shuffle-audit/plan.md](../../experiments/cross-ocean-gap-shuffle-audit/plan.md) committed before scoring in [`95978f5c0`](https://github.com/kviz781/whales2human/commit/95978f5c0)
- **Primary scorer:** [experiments/cross-ocean-gap-shuffle-audit/score.py](../../experiments/cross-ocean-gap-shuffle-audit/score.py)
- **Independent stdlib checker:** [experiments/cross-ocean-gap-shuffle-audit/check.py](../../experiments/cross-ocean-gap-shuffle-audit/check.py) (`max_obs_diff = 5.551e-17 < 1e-9`, `max_shuf_diff = 0.0020 < 0.02` across all 12 cohort/subset checks)
- **Stage / scope:** Exploratory Stage 2 methodological audit on reused coda catalogues (zero listener claim). `README.md` discovery table and `assets/progress.json` unchanged.

## Primary results: observed `rho(tempo, SD(ln ICI))` vs. 1,000 within-cell gap-position shuffles

Inside each qualifying `(date, group_key, coda_type)` cell (`n >= 10`, `*NOISE*` excluded, `S01` dates normalized `/` -> `-`, `S19A` cross-tag `Focal == 1` duplicates removed within `<= 2 ms`), `SD(ln ICI)` uses the sample standard deviation (`ddof = 1`, matching `T-2459`; not explicitly specified in `plan.md`, see `ddof = 0` sensitivity above), and each coda type's even/uneven class (`median SD(ln ICI) < 0.25` vs `>= 0.25`) is fixed once from all eligible codas and held unchanged under the `min_ICI > 0.050 s` guard. Note that the frozen gate is two-sided, so `S782M` (negative) and `S01` (positive) depart from the gap-independence null in opposite directions. Note also that `p_shuf = .0010` is the `1/1001` permutation floor holding dates fixed, and `MIXED_OR_PARTIAL` in `plan.md` has overlapping wording with `EXCEEDS_SHUFFLE_NULL` without explicit precedence.

| Cohort | Subset | Cells (Dates, Codas) | Observed `rho` | Shuffle mean ± SD | Excess `delta_rho` | `p_shuf` (2-sided) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **S02 Pacific** | All | 420 (146, 12,215) | −0.2553 | −0.1612 ± 0.0111 | **−0.0941** | .0010 |
| **S02 Pacific** | Even | 215 (93, 7,689) | −0.1531 | −0.0196 ± 0.0154 | **−0.1335** | **.0010** |
| **S02 Pacific** | Uneven | 205 (90, 4,526) | −0.3195 | −0.2726 ± 0.0133 | −0.0468 | .0030 |
| **S782M Mediterranean** | All | 123 (56, 2,782) | −0.1674 | −0.0560 ± 0.0159 | **−0.1114** | .0010 |
| **S782M Mediterranean** | Even | 28 (15, 521) | −0.1609 | −0.1748 ± 0.0315 | +0.0139 | .6633 |
| **S782M Mediterranean** | **Uneven** | 95 (52, 2,261) | −0.1946 | −0.0575 ± 0.0159 | **−0.1371** | **.0010** |
| **S01 Caribbean** | All | 148 (81, 6,692) | +0.0459 | +0.0474 ± 0.0151 | −0.0015 | .9211 |
| **S01 Caribbean** | Even | 79 (57, 2,745) | −0.0401 | +0.0097 ± 0.0199 | −0.0498 | .0090 |
| **S01 Caribbean** | **Uneven** | 69 (55, 3,947) | +0.1630 | +0.0682 ± 0.0185 | **+0.0947** | **.0010** |
| **S19A Dominica wearers** *(overlaps S01)* | All | 29 (13, 1,122) | +0.1510 | +0.1246 ± 0.0301 | +0.0264 | .3746 |
| **S19A Dominica wearers** *(overlaps S01)* | Even | 13 (9, 288) | +0.1024 | +0.1733 ± 0.0442 | −0.0709 | .1129 |
| **S19A Dominica wearers** *(overlaps S01)* | **Uneven** | 16 (10, 834) | +0.1928 | +0.0474 ± 0.0380 | **+0.1454** | **.0010** |

## Pre-specified guards (`min_ICI > 0.050 s`, `IQR(ln ICI)`, `S01` without `1+1+3`) and post hoc check

| Guard | Cohort & Subset | Cells (Dates, Codas) | Observed `rho` | Shuffle mean ± SD | Excess `delta_rho` | `p_shuf` (2-sided) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **`min_ICI > 0.050 s`** | `S02` Even | 214 (92, 7,650) | −0.1365 | +0.0032 ± 0.0155 | **−0.1396** | **.0010** |
| **`min_ICI > 0.050 s`** | `S02` Uneven | 145 (71, 3,402) | −0.3284 | −0.2534 ± 0.0158 | **−0.0750** | **.0010** |
| **`min_ICI > 0.050 s`** | `S782M` Uneven | 50 (33, 1,363) | −0.3746 | −0.2617 ± 0.0222 | **−0.1130** | **.0010** |
| **`min_ICI > 0.050 s`** | `S01` Uneven | 67 (55, 3,911) | +0.1702 | +0.0688 ± 0.0184 | **+0.1014** | **.0010** |
| **`min_ICI > 0.050 s`** | `S19A` Uneven | 15 (10, 799) | +0.1946 | +0.0431 ± 0.0405 | **+0.1515** | **.0010** |
| **`IQR(ln ICI)`** *(linear quantiles)* | `S02` Even | 215 (93, 7,689) | −0.1388 | −0.0052 ± 0.0164 | **−0.1336** | **.0010** |
| **`IQR(ln ICI)`** *(linear quantiles)* | `S02` Uneven | 205 (90, 4,526) | −0.1998 | −0.1895 ± 0.0148 | −0.0103 | .4855 |
| **`IQR(ln ICI)`** *(linear quantiles)* | `S782M` Uneven | 95 (52, 2,261) | −0.1976 | −0.0405 ± 0.0167 | **−0.1571** | **.0010** |
| **`IQR(ln ICI)`** *(linear quantiles)* | `S01` Uneven | 69 (55, 3,947) | +0.1945 | +0.1375 ± 0.0181 | **+0.0570** | **.0020** |
| **`IQR(ln ICI)`** *(linear quantiles)* | `S19A` Uneven | 16 (10, 834) | +0.2512 | +0.1122 ± 0.0429 | **+0.1390** | **.0010** |
| **Excl. `1+1+3`** | `S01` Uneven | 21 (18, 453) | −0.4737 | −0.3660 ± 0.0335 | −0.1077 | .0040 |
| **Post hoc: Excl. `1+1+3` & `min_ICI > 0.050 s`** | `S01` Uneven | 19 (16, 417) | −0.4448 | −0.3816 ± 0.0371 | −0.0632 | .0919 |

*Note on `IQR`:* `score.py` uses NumPy's default linear quantiles; midpoint quantiles yield smaller differences (`S02` uneven `delta = −0.024, p = .091`; `S01` uneven `< 0.05`).

## What this audit shows and what it does not show

1. **Gap-independence null vs. tempo-rhythm coupling:** Observed `rho(tempo, SD(ln ICI))` departs strongly from a gap-position independence null in `S782M` uneven (`−0.137`), `S01` uneven (`+0.095`), `S19A` uneven (`+0.145`), and `S02` even (`−0.133`), while `S01` uneven excluding `1+1+3` does not hold up under `min_ICI > 0.050 s` (`p = .0919`). However, because column-shuffling destroys shared tempo variance and tempo-independent shape covariance, a no-coupling residual-profile surrogate reproduces similar departures and fires the frozen gate. This audit therefore provides **no evidence about tempo-rhythm coupling either way**.
2. **Next step:** Testing tempo-rhythm coupling directly requires a null that preserves realistic shape covariance while breaking only the tempo-to-shape link (such as pairing each coda's tempo with an independently permuted residual log-profile, whose expected correlation is zero and thus resembles the zero-null test of `T-2459`), or testing leave-one-gap-out elasticity on single localized callers outside Dominica (`>= 10` dates). New single-caller deployments outside Dominica would separate within-whale tempo-shape coupling from multi-caller mixture variance on unseen encounters and avoid the `S01`/`S19A` overlap.

## Verification

- `score.py --self-test` passed: independent skewed log-gaps gave `obs = −0.814` vs `shuf = −0.814` (`p = .990`), while planted cross-gap elasticity gave `obs = −0.986` vs `shuf = −0.764` (`p = .0033`).
- Independent pure-Python stdlib `check.py` (no NumPy/pandas/SciPy) verified all four SHA-256 digests, all eligible coda/cell/date counts, observed `obs_mean_rho` to `max_obs_diff = 5.551e-17 < 1e-9`, and an independent 200-iteration stdlib gap-shuffle null to `max_shuf_diff = 0.0020 < 0.02` across all 12 cohort/subset checks.
