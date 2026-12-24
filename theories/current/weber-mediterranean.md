# Mediterranean coda scatter favours fixed-ms over fixed-% on 4-click codas, but reverses to a tie/fixed-% lean on 5–10 click codas (T-1427 / T-1843 follow-up)

- **Status:** Exploratory cross-ocean follow-up to [T-1427](weber.md) and [T-1843](../failed/weber-all-clans.md) on the Mediterranean catalogue [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, Hersh et al. 2026, OSF `hvj6k`, CC BY-SA 4.0). Measures as-marked catalogue scatter, not a biological clock without sub-millisecond audio re-marking.
- **Plan:** Pre-registered and frozen in [plan.md](../../experiments/weber-mediterranean/plan.md) (`89094ffc6`) before scoring.
- **Owner:** @lebedevilya with Antigravity · 2026-12-23.

## Question

[T-1427](weber.md) found that as-marked click-timing scatter in Dominica (`S01`) and Pacific Regular (`REG`) even codas (~7–9 ms) is closer to fixed milliseconds than a fixed percentage. [T-1843](../failed/weber-all-clans.md) extended that test across all 7 Pacific clans (`S02`, 5–10 clicks) and found fixed-ms reproduced in `REG` (`+0.06165`) while tying fixed-% across the other 6 clans (`+0.00201`, median scatter `19.97 ms`).

Applying the exact leave-one-call-out rhythm-template and leave-one-date-out (LODO) Gaussian NLL model of `T-1843` to the Mediterranean Sea (`S782M`: Balearic `BAL` and Hellenic Trench `HEL`), does as-marked timing scatter favour fixed milliseconds (`M_ms`), fixed percentage (`M_pct`), or tie between them?

## Result (`FIXED_MS` on `4–10` clicks, driven by 4-click codas; reverses on `5–10` clicks)

On the pre-registered primary sample (`ALL_4_10_CLEAN`: `79` dates, `237` groups, `3,426` clean codas), fixed-ms beats fixed-% overall (`delta_nll = +0.23553 [+0.12650, +0.37810]`, `63/79` dates, LODO `beta_fit = +0.3894`, median RMS `19.33 ms`, MAD `14.55 ms`) and in **both** sub-basins (`BAL +0.12411`, `HEL +0.14546`), meeting the pre-registered `FIXED_MS` threshold.

**However, this advantage is driven by 4-click codas (`2,820` of `3,426` calls):** on the exact `T-1843` click-count range (`NC_5_10_CLEAN`, `5–10` clicks, `31` dates, `68` groups, `606` calls), `delta_nll` **reverses to `-0.05795 [-0.13464, +0.02274]`** (`12/31` dates favour fixed-ms, `beta_fit = +0.6019`, and within-group uneven `pos_beta = +1.0006`), echoing `T-1843`'s non-Regular Pacific result.

**Added after scoring (review of [#2124](https://github.com/DenisSergeevitch/whales2human/pull/2124), 2026-12-24):** the frozen plan had no 4-click subset, so the statement above was not in the record. Scored alone under the same rules, the 4-click codas (`NC_4_CLEAN`, `77` dates, `169` groups, `2,820` calls) give `delta_nll = +0.34815 [+0.21694, +0.53688]` (`66/77` dates, `beta_fit = +0.3560`). One date, 2006-08-09, supplies 22% of that gain, and 72% of its share comes from a single poorly predicted short gap (19.4 ms predicted, 86.7 ms residual). Without that date the result is `+0.27097 [+0.19287, +0.35249]` (`65/76` dates, `beta_fit = +0.3893`). These subsets do not enter the pre-registered verdict.

| Subset | Dates | Groups | Calls | Gaps | `NLL(M_ms)` | `NLL(M_pct)` | `NLL(M_fit)` | `delta_nll` (`pct - ms`) [95% CI] | Equal-date `delta_nll` (dates `> 0`) | LODO `beta_fit` | Median RMS / MAD | Uneven `pos_beta` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| **`ALL_4_10_CLEAN`** (primary) | 79 | 237 | 3,426 | 11,383 | 4.48739 | 4.72292 | 4.41128 | **`+0.23553 [+0.12650, +0.37810]`** | `+0.30668` (`63/79`) | `+0.3894` | `19.33 / 14.55 ms` | `+0.6515` |
| **`NC_5_10_CLEAN`** (`T-1843` range) | 31 | 68 | 606 | 2,923 | 4.60464 | 4.54670 | 4.48702 | **`-0.05795 [-0.13464, +0.02274]`** | `-0.03272` (`12/31`) | `+0.6019` | `19.57 / 16.81 ms` | `+1.0006` |
| `ALL_4_10_WITH_CONTAM` | 81 | 252 | 3,696 | 12,442 | 4.62739 | 4.80538 | 4.53609 | `+0.17799 [+0.08203, +0.31182]` | `+0.24594` (`57/81`) | `+0.4255` | `21.48 / 15.51 ms` | `+0.6537` |
| `BAL_CLEAN` (Balearic) | 43 | 104 | 1,936 | 5,924 | 4.56233 | 4.68643 | 4.54843 | `+0.12411 [+0.07423, +0.17673]` | `+0.10426` (`33/43`) | `+0.2570` | `21.67 / 16.33 ms` | `+0.6455` |
| `HEL_CLEAN` (Hellenic) | 38 | 133 | 1,490 | 5,459 | 4.39258 | 4.53803 | 4.25929 | `+0.14546 [+0.02149, +0.32942]` | `+0.20075` (`22/38`) | `+0.4423` | `17.63 / 13.64 ms` | `+0.6566` |
| `EVEN_CLEAN` (`ratio < 1.3`) | 12 | 17 | 119 | 391 | 4.78687 | 5.11082 | 5.15930 | `+0.32396 [-0.06603, +1.07118]` | `+0.29302` (`5/12`) | `+0.1694` | `18.17 / 12.67 ms` | — |
| `UNEVEN_CLEAN` (`ratio >= 1.3`) | 78 | 220 | 3,307 | 10,992 | 4.48108 | 4.71534 | 4.40322 | `+0.23426 [+0.12887, +0.38475]` | `+0.30134` (`61/78`) | `+0.3907` | `19.35 / 14.62 ms` | `+0.6515` |
| `NC_4_CLEAN` (added after scoring) | 77 | 169 | 2,820 | 8,460 | 4.44172 | 4.78987 | 4.36833 | `+0.34815 [+0.21694, +0.53688]` | `+0.37382` (`66/77`) | `+0.3560` | `18.79 / 14.07 ms` | `+0.5114` |
| `NC_4_CLEAN_NO_2006_08_09` (added after scoring) | 76 | 165 | 2,780 | 8,340 | 4.44000 | 4.71098 | 4.35620 | `+0.27097 [+0.19287, +0.35249]` | `+0.30688` (`65/76`) | `+0.3893` | `18.79 / 14.07 ms` | `+0.5199` |

## Limits & Interpretation

- **Row hygiene (`ALL_4_10_CLEAN`):** `5,291` total rows → `4,375` eligible calls (`412` dropped for `codacontam != clean`, `412` outside `4–10` clicks, `91` within-`(date, loc, nclicks)` `<= 2 ms` duplicates, `1` short/bad gap) → `3,426` calls in `237` groups of `>= 5` calls (`949` calls in smaller groups).
- **Fitted power law beats both extremes:** `NLL(M_fit)` beats both `M_ms` and `M_pct` on `ALL_4_10_CLEAN` (`4.41128` vs `4.48739` / `4.72292`, `beta = 0.3894`) and `NC_5_10_CLEAN` (`4.48702` vs `4.60464` / `4.54670`, `beta = 0.6019`), and within-group uneven `pos_beta` is strongly positive (`+0.65` overall, `+1.00` on `5–10` clicks), showing that scatter grows with gap length at an intermediate exponent (~0.4–0.6) rather than following a pure constant-ms floor.
- **As-marked catalogue scatter only:** Like `T-1427` and `T-1843`, this cannot separate biological timing noise from annotation/marking error without sub-millisecond audio re-marking.
- **Next step:** Separate biological timing variance from click-marking error on raw Mediterranean or multi-sensor audio, and test why 4-click codas show lower `beta_fit` (`0.356`) than 5–10 click codas (`0.602`).

## Reproduce

Python 3.11+, standard library only. Obtain `data_MedSpermWhales_AnalysedCodas.csv` ([S782M](../../SOURCES.md#s782m-mediterranean-dialects), OSF `hvj6k`, CC BY-SA 4.0) separately.

```sh
python3 -I experiments/weber-mediterranean/score.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --out experiments/weber-mediterranean/results.json

python3 -I experiments/weber-mediterranean/check.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv"
```
