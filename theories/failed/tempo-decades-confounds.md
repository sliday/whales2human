# Pacific −4%/decade tempo trend is not shown within `GAL` (too few repeat visits elsewhere); Dominica within-unit trend not shown over 2005–2016

**Verdict:** Not shown / inconclusive (extends [T-1421](../current/tempo-decades.md)'s stated limits; retires no T-1421 claim). [T-1421](../current/tempo-decades.md) judged multi-decade tempo creep "Not shown" overall (`p = .14`) while noting a `−4.4%/decade` (`p = .037`) Pacific lead across 60 clan-years and flagging two confounds: Pacific clans were sampled in different regions in different decades, and Dominica year-to-year swings mix different social units. On [S02](../../SOURCES.md#s02-pacific-codas), all 106 qualifying `(clan, loc, coda_type)` panels (`400` of `1,530` panel-years) and all 5 `(clan, loc)` panels (`22` clan-years) come from a **single location (`GAL`)**, with too few repeat visits elsewhere. Within `GAL`, shortening is not shown (`+1.28%/decade`, `p = 0.295` on 106 panels; `p = 0.715`, OLS 95% CI `−5.17%` to `+8.18%` [t-interval `−5.7%` to `+8.8%`] on the 5 clan-place panels, which does not exclude `−4%`), and leaving `loc` out on those same `GAL` rows gives the identical `+1.28%/decade` — so the sign difference relative to the full Pacific reflects restricting to `GAL` (400 of 1,530 panel-years) rather than controlling across multiple regions. Within known social `Unit`s in [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (`8,106` kept codas, `2005–2016`), shortening is also **not shown / inconclusive** (`1+1+3` `+13.28%/decade`, 95% CI `[−5.91%, +36.38%]`, `p = 0.184`, 22 unit-years; `(Unit, CodaType)` `+13.27%/decade`, 43 panels, 165 panel-years).

2026-12-23 · exploratory (reanalysis on reused S02 and S01) · @lebedevilya · [#1854](https://github.com/DenisSergeevitch/whales2human/pull/1854) · [Plan](../../experiments/tempo-decades-confounds/plan.md) frozen in `6b6cab0b7` before scoring · [Score](../../experiments/tempo-decades-confounds/score.py) · [Check](../../experiments/tempo-decades-confounds/check.py)

## Test A · Pacific `S02` (`21,686` kept codas, `min >= 3` years and `>= 5`-year span)

| Panel definition | Panels | Panel-years | Years | Mean `% / decade` [OLS 95% CI] (perm `p`) | Median `% / decade` (perm `p`) | Leave-one-clan-out range |
| --- | ---: | ---: | --- | --- | --- | --- |
| `(clan)` | 7 | 60 | 1978–2017 | `−4.51%` `[−9.26%, +0.48%]` (`0.062`) | `−2.50%` (`0.411`) | `[−6.75%, −2.29%]` |
| `(clan, coda_type)` | 277 | 1,530 | 1978–2017 | `−3.04%` `[−4.31%, −1.75%]` (`0.001`) | `−2.91%` (`0.001`) | `[−3.54%, −2.47%]` |
| `(clan, loc)` (**`GAL` only**) | 5 | 22 | 1978–2014 | **`+1.28%`** `[−5.17%, +8.18%]` (`0.715`) | `+3.09%` (`0.556`) | `[−0.66%, +5.27%]` |
| **`(clan, loc, coda_type)` (`GAL` only)** | **106** | **400** | **1978–2014** | **`+1.28%` `[−0.78%, +3.38%]` (`0.295`)** | **`+1.31%` (`0.303`)** | **`[+0.11%, +5.73%]`** |
| Same `GAL` rows without `loc`: `(clan, coda_type)` | 106 | 400 | 1978–2014 | `+1.28%` `[−0.78%, +3.38%]` (`0.295`) | `+1.31%` (`0.303`) | `[+0.11%, +5.73%]` |
| Post-2000 `(clan, coda_type)` | 145 | 683 | 2000–2014 | `−4.02%` `[−7.20%, −0.73%]` (`0.011`) | `−3.58%` (`0.036`) | `[−4.58%, −2.17%]` |
| Post-2000 `(clan, loc, coda_type)` | 13 | 39 | 2000–2014 | `−6.99%` `[−19.47%, +7.44%]` (`0.314`) | `−5.93%` (`0.413`) | n/a (1 clan) |

Leave-one-clan-out on `GAL` `(clan, loc, coda_type)`: `FP +0.77%`, `PO +1.35%`, `REG +0.87%`, `RI +0.11%`, `SH +5.73%`. Because every qualifying `(clan, loc)` and `(clan, loc, coda_type)` panel is from `GAL`, the same-row comparison without `loc` is identical (`+1.28%`); `S02` lacks enough repeat multi-year visits outside `GAL` to separate region confounding from `GAL`-specific variation, and the 5 `(clan, loc)` panels (22 clan-years, `t`-interval `−5.7%` to `+8.8%`) do not exclude `−4%/decade`.

## Test B · Dominica `S01/DominicaCodas.csv` (`8,106` kept codas, `min >= 3` years and `>= 4`-year span)

| Panel definition | Panels | Panel-years | Years | Mean `% / decade` [OLS 95% CI] (perm `p`) | Median `% / decade` (perm `p`) | Leave-one-unit-out range |
| --- | ---: | ---: | --- | --- | --- | --- |
| `1+1+3` pooled | 1 | 8 | 2005–2016 | `+10.46%` `[−4.39%, +27.62%]` (`0.227`) | `+17.77%` (`0.238`) | n/a |
| **`(Unit)` on `1+1+3`** | **5** | **22** | **2005–2016** | **`+13.28%` `[−5.91%, +36.38%]` (`0.184`)** | **`+22.48%` (`0.099`)** | **`[+8.68%, +19.39%]`** |
| **`(Unit, CodaType)`** | **43** | **165** | **2005–2016** | **`+13.27%` `[+3.86%, +23.54%]` (`0.005`)** | **`+15.19%` (`0.005`)** | **`[+6.02%, +19.79%]`** |

Leave-one-unit-out on `(Unit)` for `1+1+3`: `A +11.47%`, `F +13.78%`, `J +13.42%`, `N +19.39%`, `U +8.68%`. On `(Unit, CodaType)`: `A +19.79%`, `F +6.02%`, `J +18.75%`, `N +12.48%`, `U +10.64%`.

## Corrected after review

- **Dominica `dd-mm-yyyy` date parsing:** The initial version of `score.py` and `check.py` matched only `dd/mm/yyyy` and silently dropped 1,794 otherwise eligible `DominicaCodas.csv` rows formatted `dd-mm-yyyy` (all from 2014–2016; 1,585 eligible 2015 and 146 eligible 2016 codas used slashes and were kept from the start), yielding 6,312 kept codas, `+12.31%/dec` (`p = 0.237`, 19 unit-years) on `(Unit)` `1+1+3`, and `+21.09%/dec` (`p = 0.007`, 33 panels, 114 panel-years) on `(Unit, CodaType)`. Parsing both `dd/mm/yyyy` and `dd-mm-yyyy` restores all 8,106 codas and gives the corrected figures above.
- **Single Pacific location (`GAL`) & same-row comparison:** The initial write-up attributed the `+1.28%` Pacific slope to "controlling region" across Pacific locations. Review by [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1854) showed all 106 primary panels and all 5 clan-place panels come from `GAL` alone, where leaving `loc` out yields the exact same `+1.28%`. The headline, verdict, and records were narrowed to "not shown within `GAL`; too few repeat visits elsewhere", with 95% CIs added.
- **Post-2000 verification:** Added explicit post-2000 slope assertions to `check.py` as promised in `plan.md`.

## Limits

- **Short span and no exclusion of −4%/decade:** On `DominicaCodas.csv` (`2005–2016`, 11 years — shorter than T-1421's ~20-year requirement), `+13.28%/decade` (`[−5.91%, +36.38%]`, `p = 0.184`) is a nonsignificant test against zero and does **not** exclude a `−4%/decade` shortening.
- **Independent-panel permutation & OLS CIs ignore within-year correlation across coda types:** Permuting years independently per `(clan, coda_type)` or `(Unit, CodaType)` panel (and computing OLS CIs assuming independent panel-years) is anti-conservative when multiple coda types co-vary in the same year. That means Test B's `p = 0.005` on `(Unit, CodaType)` should **not** be read as evidence of a true `+13%/decade` slowing over 11 years.
- **Reused catalogues:** Both `S02` and `S01` have been used across prior analyses here; testing a multi-decade drift still requires long-running digital recordings of the same units/regions, as noted in [T-1421](../current/tempo-decades.md).
