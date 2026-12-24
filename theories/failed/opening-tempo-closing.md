# T-1291 · Opening tempo did not establish a universal closing-slowdown law across Pacific clans

**Retire this forecast.** The frozen universal speed-dependent motor rule failed across [S02](../../SOURCES.md#s02-pacific-codas) (9,250 deduplicated `nClicks >= 6` codas in seven named Pacific clans), and post-hoc review checks show that **neither** the six apparent clan passes **nor** the raw Plus-One (`PO`) sign contrast establishes a closing-slowdown effect or a clan-specific scaling rule:

1. **Denominator scaling explains the six passes:** Even on a strictly disjoint closing ratio (`y_disjoint = log(ICI_last / median(ICI_4..k-2))`, sharing zero gaps with `x_open = log(median(ICI_1..3))`), the interior denominator tracks opening tempo (`IntSlp = +0.551` to `+0.702` in the six non-`PO` clans). Shuffling `ICI_last` within `(clan, date, nClicks)` (199 draws, seed `2026`) reproduces nearly the entire observed gain in every clan (`FP` `+0.02606` vs null mean `+0.02977`, `REG` `+0.01945` vs `+0.02460`, `SH` `+0.02458` vs `+0.03148`, `RI` `+0.06452` vs `+0.06385`, `SI` `+0.03177` vs `+0.03472`, `PALI` `+0.15036` vs `+0.14122`). The six passing clans are therefore **not** evidence of a closing-gap slowdown.
2. **Type mixtures explain the raw `PO` contrast:** Centering within published `coda_type` flips `PO`'s frozen slope from positive to **`−0.2401`** and puts its disjoint slope at **`−0.2780`**, directly inside the other six clans' range (`−0.1869` to `−0.3688`). The raw `PO` difference reflects coda-type composition rather than a clan-level reversal of tempo scaling.

T-1291 · [#1291](https://github.com/DenisSergeevitch/whales2human/pull/1291) · @lebedevilya with Antigravity · [Frozen plan](../../experiments/opening-tempo-closing/plan.md) (commit `c93de58ea`) · [Scorer](../../experiments/opening-tempo-closing/score.py) · [Independent check](../../experiments/opening-tempo-closing/check.py) · [Post-hoc controls](../../experiments/opening-tempo-closing/posthoc_disjoint.py) · Exploratory reanalysis of [S01](../../SOURCES.md#s01-dominica-dialogues) and [S02](../../SOURCES.md#s02-pacific-codas).

## Frozen retrospective length-conditioned results (`S02`)

Eligibility requires `nClicks >= 6`, all `ICI > 0.015 s` (matching [T-719](tempo-scale.md)), valid `YYYY-MM-DD` calendar date, named clan in `S02`, and within-`(clan, date, nClicks)` 2 ms near-copy deduplication (378 `S01 DEV` codas kept, 28 dropped; 9,250 `S02` codas kept, 11 dropped). On `S01 DEV`, OLS (`y ~ 1 + nClicks + x_open`) gave slope `−0.070505` on `x_open`. Because the frozen models condition on final `nClicks` (unknown at click 4) and include `ICI_1..3` inside `median(ICI_1..k-2)`, the frozen table below is a retrospective, length-conditioned association with part-whole coupling; the frozen numbers are preserved verbatim.

| Clan | n | Dates | Years | Mean `y` | Mean LOYO slope | Base MAE (`nClicks`) | Aug MAE (`+x_open`) | Equal-date Gain | Min 1-yr omit | Shuffle `p95` | `S01 -> Clan` Gain | Frozen gates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `FP` | 1098 | 26 | 12 | +1.053 | −0.8450 | 0.46244 | 0.38181 | +0.08063 | +0.05664 | +0.00346 | +0.00568 | PASS |
| `PALI` | 1010 | 15 | 4 | +0.207 | −0.8836 | 0.41742 | 0.24953 | +0.16789 | +0.15576 | +0.05297 | +0.02145 | PASS |
| `PO` | 1230 | 16 | 6 | +0.500 | +0.2785 | 0.22255 | 0.22255 | +0.00001 | −0.00840 | −0.00114 | −0.01777 | FAIL |
| `REG` | 3664 | 50 | 9 | +0.084 | −0.2620 | 0.12700 | 0.09743 | +0.02957 | +0.02418 | +0.01089 | +0.02053 | PASS |
| `RI` | 700 | 19 | 10 | +0.865 | −0.5501 | 0.48979 | 0.36386 | +0.12593 | +0.08334 | +0.09905 | +0.05353 | PASS |
| `SH` | 1169 | 49 | 15 | +0.687 | −0.3915 | 0.40080 | 0.36711 | +0.03368 | +0.02525 | +0.01837 | +0.01979 | PASS |
| `SI` | 379 | 16 | 5 | +0.267 | −0.4062 | 0.19837 | 0.13062 | +0.06775 | +0.05587 | +0.02039 | +0.00850 | PASS |

## Post-hoc review checks: last-gap shuffle null and within-type centering

[posthoc_disjoint.py](../../experiments/opening-tempo-closing/posthoc_disjoint.py) evaluates prefix-only click-4 LOYO forecasts (`~ 1` vs `~ 1 + x_open`, no `nClicks`) on `y_disjoint = log(ICI_last / median(ICI_4..k-2))` against **199 shuffles of `ICI_last` within `(clan, date, nClicks)`** (seed `2026`), preserving the `x_open` → `median(ICI_4..k-2)` denominator slope (`IntSlp`), and computes **within-published-`coda_type` centered slopes**:

| Clan | n | `IntSlp` (`ICI_4..k-2`) | Disjoint LOYO Gain | Last-gap Null Mean (`p95`, tail) | Types | Raw / Within-type Frozen Slope | Raw / Within-type Disjoint Slope |
| --- | ---: | ---: | ---: | --- | ---: | --- | --- |
| `FP` | 1098 | +0.551 | +0.02606 | +0.02977 (+0.03623, 0.830) | 37 | −0.7145 / −0.6636 | −0.4012 / −0.3286 |
| `PALI` | 1010 | +0.556 | +0.15036 | +0.14122 (+0.14993, 0.045) | 31 | −0.9130 / −0.6178 | −0.6974 / −0.3287 |
| `PO` | 1230 | +1.299 | −0.00492 | −0.01806 (−0.01231, 0.005) | 31 | +0.1685 / −0.2401 | −0.0162 / −0.2780 |
| `REG` | 3664 | +0.680 | +0.01945 | +0.02460 (+0.02696, 1.000) | 45 | −0.2689 / −0.2499 | −0.1552 / −0.1869 |
| `RI` | 700 | +0.702 | +0.06452 | +0.06385 (+0.07534, 0.475) | 39 | −0.5250 / −0.4768 | −0.3820 / −0.2306 |
| `SH` | 1169 | +0.667 | +0.02458 | +0.03148 (+0.03782, 0.955) | 44 | −0.4658 / −0.4643 | −0.3276 / −0.2834 |
| `SI` | 379 | +0.556 | +0.03177 | +0.03472 (+0.04618, 0.605) | 33 | −0.4064 / −0.4626 | −0.2507 / −0.3688 |

Because shuffling `ICI_last` reproduces almost all of the disjoint gain (and `PALI` sits right at its shuffled 95th percentile, `+0.15036` vs `+0.14993`), the six clan passes do not isolate a closing-gap slowdown. Within published `coda_type`, `PO` aligns with the other six clans (`−0.2401` frozen, `−0.2780` disjoint), showing that coda-type mixtures drove its raw positive slope.

## Replay and independent check

Standard library only (Python 3.11+, verified on Python 3.12.3). Keep `S01` and `S02` outside the repository.

```sh
python3 -I experiments/opening-tempo-closing/score.py "$D/S01/sperm-whale-dialogues.csv" "$D/S02/pacific_coda_data.csv"
python3 -I experiments/opening-tempo-closing/check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S02/pacific_coda_data.csv"
python3 -I experiments/opening-tempo-closing/posthoc_disjoint.py "$D/S01/sperm-whale-dialogues.csv" "$D/S02/pacific_coda_data.csv"
```

`check.py` re-parses both CSVs without importing `score.py`, solves OLS via Cholesky decomposition, and verifies the frozen retrospective counts, slopes, LOYO gains, and `S01` transfer across all seven Pacific clans and `S01 DEV`.

## Limits and next test

Both `S01` and `S02` are familiar public catalogues; this is an exploratory reanalysis, not independent biological replication. `S02` lacks caller identities, tag motion, and direct-path audio verification, and ratio targets inherit denominator tempo scaling unless tested against a last-gap-preserving null. **Next decisive test:** model the raw closing gap directly (without a tempo-correlated ratio denominator) within matched coda types on unseen recordings with independent caller assignment.
