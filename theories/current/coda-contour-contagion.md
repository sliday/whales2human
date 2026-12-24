# T-2434 · Within-coda tempo slope gain is not distinguishable from coda-type carryover or bout drift

**Exploratory (reused Dominica dates; gain absorbed by coda type and sensitive to date-mapping rule).** Under the frozen `M0` baseline (which did not control `A`'s coda type) and a modal-date-per-tag mapping (`tag_dates`), adding an intervening non-wearer coda's internal log-ICI slope (`s_A`) reduced equal-date LODO MSE by **+6.44%** (`0.144323 -> 0.135023`, `ΔMSE = +0.009301`, 95% CI +2.13% to +18.43%, exact date sign-flip *p* = .0122) across **409 cross-tag-deduplicated triples on 12 Dominica dates** (`beta_A > 0` in 12/12 folds; MSE fell on **10 of 12 dates**; *p*_shift = .0020; past +7.11% vs future +2.50%, paired *p* = .0154).

**Why this does not establish within-coda contour contagion (post hoc checks committed in `score.py`):**
1. **Coda type absorbs the gain:** Adding the training-fold mean slope of `A`'s `guy_coda_type` to `M0` gives **+5.11% (*p* = .0037)** by itself; beyond that type term, `s_A` adds only **+0.98% (*p* = .315)** overall and **−1.59% (*p* = .993)** inside the 326 same-type triples. The apparent contour gain is therefore **not distinguishable from type-level carryover or bout drift**.
2. **Unstated modal-date rule:** `plan.md` specifies mapping `codaNUM2018` to `S01` `Date`, whereas `score.py` assigned each tag its modal `S01` date (`tag_dates`), retaining 155 rows that lack an `S01` date. Under the literal per-row mapping (dropping undated rows), **371 triples** remain with **+4.97% (*p* = .0425)**, missing the `.025` primary gate, and the IPI-distinct subset drops from `+17.20%` to **−1.08% (*p* = .638)**.
3. **Single-date fragility & future placebo on distinct callers:** Four of 12 single-date deletions give *p* > .025, same-type (`p = .094`) and same-click-count (`p = .060`) subsets miss `.025`, and on IPI-distinct callers (`|med_IPI(A) - med_IPI(B_next)| >= 0.30` ms) the future-`A` placebo nearly matches past `A` (`+0.01750` vs `+0.02106`; excluding the `65535` IPI sentinel: `+0.02172` vs `+0.02259`).

2026-12-24 · exploratory (reused Dominica dates) · @kviz781 with Antigravity (Gemini) · [#2434](https://github.com/DenisSergeevitch/whales2human/pull/2434) · [frozen plan](../../experiments/coda-contour-contagion/plan.md) committed before scoring in [`c99ffaa7c`](https://github.com/kviz781/whales2human/commit/c99ffaa7c23c1f2afa00243379725e82324689d0) · [scorer](../../experiments/coda-contour-contagion/score.py) · [independent stdlib checker](../../experiments/coda-contour-contagion/check.py) · [replay](../../experiments/README.md#t-2434--within-coda-tempo-slope-contagion).

## Primary frozen result (modal-date-per-tag rule)

On [S19A](../../SOURCES.md#s19a-retagged-deployment) (excluding `sw133b`), 660 valid-slope rows were flagged as cross-tag duplicates (same date, same `nClicks`, every `ICI` within `<= 2` ms on another tag). Removing triples with any flagged row leaves **409 strictly causal triples** (`TsTo(A) + sum(ICI_A) <= TsTo(B_next)`) across **12 dates** (483 triples on 13 dates unscreened).

| Test | Triples (dates) | M0 MSE | M1 MSE | Equal-date ΔMSE (rel %) | Exact *p* | Positive β_A folds |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Primary (clean, LODO, modal tag date)** | 409 (12) | 0.144323 | 0.135023 | **+0.009301 (+6.44%)** | **.0122** | 12 / 12 (10/12 ΔMSE > 0) |
| Within-date shifted `A` null (1,000 perms) | 409 (12) | — | — | median +0.000811 (p95 +0.004265) | *p*_shift = .0020 | — |
| Same click count (`n_prev == n_next`) | 324 (12) | — | — | +0.003811 (+3.69%) | .0596 | 12 / 12 |
| Same coda type (`guy_coda_type`) | 326 (12) | 0.01494 | — | +0.000669 (+4.47%) | .0942 | 12 / 12 |
| Unscreened (incl. cross-tag duplicates) | 483 (13) | — | — | +0.005511 (+6.49%) | .0829 | 13 / 13 |
| Matched future-`A` subset: **past `A`** | 368 (12) | — | — | +0.009656 (+7.11%) | .0134 | 12 / 12 |
| Matched future-`A` subset: **future `A` placebo** | 368 (12) | — | — | +0.003396 (+2.50%) | .2302 | 12 / 12 |

## Date breakdown (primary clean pool)

| Date | Triples | M0 MSE | M1 MSE | ΔMSE | β_A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 27 | 0.11015 | 0.08562 | +0.02452 | +0.06607 |
| 2014-04-24 | 12 | 0.00334 | 0.00188 | +0.00146 | +0.07925 |
| 2015-03-02 | 163 | 0.26296 | 0.25762 | +0.00534 | +0.07891 |
| 2015-03-19 | 32 | 0.03552 | 0.02979 | +0.00573 | +0.07868 |
| 2015-03-26 | 83 | 0.04666 | 0.05823 | −0.01157 | +0.10385 |
| 2015-03-31 | 19 | 0.01020 | 0.01078 | −0.00058 | +0.08075 |
| 2015-04-01 | 8 | 0.80607 | 0.78768 | +0.01839 | +0.07898 |
| 2015-04-07 | 8 | 0.04905 | 0.04345 | +0.00561 | +0.07892 |
| 2015-04-10 | 31 | 0.23310 | 0.22236 | +0.01075 | +0.07549 |
| 2016-04-12 | 14 | 0.14400 | 0.10209 | +0.04191 | +0.06969 |
| 2016-05-12 | 6 | 0.02540 | 0.01683 | +0.00857 | +0.07928 |
| 2016-05-13 | 6 | 0.00542 | 0.00394 | +0.00148 | +0.07942 |

MSE fell on **10 of 12 dates** (`2015-03-26` and `2015-03-31` worsened). Leave-one-date-out relative gains stay positive across all 12 deletions (+4.05% to +8.91%), **but 4 of 12 single-date deletions give *p* > .025** (including dropping the largest date `2015-03-02`, +7.09%, *p* = .0664).

## Post hoc controls and attacks (committed in `score.py`)

| Post hoc check | Triples (dates) | Equal-date ΔMSE / rel % | Exact *p* |
| --- | --- | ---: | ---: |
| **Coda-type baseline alone** (`M0 -> M0 + type_mean(A)`) | 409 (12) | **+5.11%** | **.0037** |
| **`s_A` beyond coda type** (`M0 + type_mean(A) -> + s_A`, all) | 409 (12) | **+0.98%** | **.3149** |
| **`s_A` beyond coda type** (same-type triples only) | 326 (12) | **−1.59%** | **.9932** |
| **Literal per-row `S01` date** (dropping 155 undated rows) | 371 (12) | **+4.97%** | **.0425** |
| **Literal per-row `S01` date, IPI-distinct** | 136 (10) | **−1.08%** | **.6377** |
| Paired `ΔMSE(A_past) − ΔMSE(A_future)` across dates | 368 (12) | +0.006260 (9/12 dates pos) | .0154 |
| Type-switch triples (`same_type == 0`) | 83 (10) | +15.20% | .0654 |
| IPI-distinct callers (`med(IPI1..40 > 0)`, `>= 0.30` ms; modal date) | 147 (10) | +17.20% | .0068 |
| IPI-distinct matched past vs. future (all positive IPIs) | 134 (10) | +0.02106 vs +0.01750 | — |
| IPI-distinct matched past vs. future (excl. `65535` sentinel) | 132 (10) | +0.02259 vs +0.02172 | — |

Here `med_IPI` is defined as the median of positive `IPI1..IPI40` values in milliseconds (with a sentinel-filtered sensitivity excluding `IPI >= 100` ms such as `65535`).

## Independent verification

An independent pure-Python stdlib checker ([`check.py`](../../experiments/coda-contour-contagion/check.py), zero shared code, solving ridge normal equations by Gaussian elimination without NumPy/pandas) reproduced the 409 clean triples (483 unscreened), `ΔMSE = +0.00930059`, exact *p* = `0.012207`, and `12/12` positive `beta_A` folds to `< 1e-9`.

## What would settle it

Any future test of within-coda contour contagion must include `A`'s coda-type mean slope in the baseline model, use an explicitly documented per-row date mapping, and test on **untouched, independently localized multi-whale exchanges** requiring `ΔMSE(A_past) > ΔMSE(A_future)` beyond coda type.

## Sources

- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag, Gero, Paradise & Diamant (2026) / DSWP (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605...`).
- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024) / Project CETI / DSWP (`DominicaCodas.csv`, SHA-256 `53dd44fb...`, dates only).
