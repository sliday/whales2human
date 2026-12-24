# T-2462 · S03 tempo-rhythm transfer passed frozen zero-null gates but did not exceed the within-cell gap-shuffle null

**Verdict:** **Frozen gates passed against zero, but the primary result does not exceed the post hoc within-cell gap-position shuffle null (no transfer of cross-gap coupling demonstrated).** Under the frozen plan comparing `rho(tempo, SD(ln ICI))` against zero on 2023 Galápagos codas (`S03`, 563 eligible codas, zero date overlap with `S02`), clustering-free `(date, nClicks) >= 8` gave `mean rho = −0.4088` (`95% CI [−0.5632, −0.2511]`, sign-flip `p = .0002`, 14/17 dates negative), `IQR(ln ICI)` gave `−0.3408` (`p = .0029`), and the planned `>= 8` frozen `S02`-GAL template test gave `−0.2564` (**`p = .160`, `95% CI [−0.5574, +0.0728]` including zero**; `−0.3587`, `p = .0060` at `>= 5`). **However, because `tempo` and `spread` are computed from the same log-gaps, even independently permuted gap positions produce a strong negative correlation whenever short gaps pull down the mean and inflate spread.** Under a post hoc 1,000-iteration **within-cell gap-position shuffle null** (committed in `score.py`), the primary observed `−0.4088` does **not** exceed the shuffled null (**`−0.3975 ± 0.0390`**, one-sided `p_shuf = .402`), nor do `IQR` (`−0.3408` vs `−0.3557`, `p_shuf = .646`), `median-vs-IQR` (`−0.2369` vs `−0.2209`, `p_shuf = .385`), or the `S02`-GAL template test (`−0.2564` vs `−0.2541`, `p_shuf = .500`). **Exploratory lead:** restricting to codas with all gaps `> 0.05 s` (`409` codas, 21 cells on 15 dates) gives `−0.3876` against `−0.2603 ± 0.0434` shuffled (`p_shuf = .0010`), which merits a fresh pre-registered test built directly against the gap-shuffle null.

- **PR:** [#2462](https://github.com/DenisSergeevitch/whales2human/pull/2462) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Parent track:** [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459) and [T-1644](../failed/ratios.md)
- **Frozen plan:** [experiments/s03-tempo-rhythm-transfer/plan.md](../../experiments/s03-tempo-rhythm-transfer/plan.md)
- **Primary scorer:** [experiments/s03-tempo-rhythm-transfer/score.py](../../experiments/s03-tempo-rhythm-transfer/score.py)
- **Independent stdlib checker:** [experiments/s03-tempo-rhythm-transfer/check.py](../../experiments/s03-tempo-rhythm-transfer/check.py) (agrees to `5.551e-17 < 1e-9`)
- **Stage / scope:** Stage 2 cross-decade coda production pattern (zero listener claim). `README.md` discovery table and `assets/progress.json` unchanged.

## Question and frozen prediction

In [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459), `S02` Pacific (`−0.2553`, `p = .0001`) and `S782M` Mediterranean (`−0.1674`, `p = .0041`) showed strongly negative within-`(date, coda_type)` `rho(tempo, SD(ln ICI))`. To test whether this negative sign transfers out-of-decade to `S03` (Beguš 2026 Galápagos 2023 codas, `2023-02-15` to `2023-05-04`), we froze a zero-null sign-flip transfer plan on `S03`. Post-review testing showed that testing against zero is confounded by same-gap mathematical coupling (left-skewed log-ICIs), so every reported `S03` test is paired below with a **post hoc 1,000-shuffle within-cell gap-position null** (independently permuting each gap position across codas within each qualifying cell).

## Primary, pre-specified, and post hoc gap-shuffle results

Equal-date mean Spearman `rho(tempo, spread)` with 10,000-flip date sign-flip `p` against zero, 10,000-resample date-cluster bootstrap 95% CI, and **post hoc 1,000-iteration within-cell gap-position shuffle null** (`seed = 20261224`):

| Test / Guard | Grouping & Metric | Cells (Dates, Codas) | Observed `rho` [95% CI] | `p` vs 0 | Pos / Neg d | Post hoc gap-shuffle mean ± SD | `p_shuf` (obs <= shuf) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Primary (`S03`)** | `(date, nClicks) >= 8`, `SD` | 25 (17, 291) | **−0.4088** [−0.5632, −0.2511] | .0002 | 3 / 14 | **−0.3975 ± 0.0390** | **.402** |
| **IQR guard (`S03`)** | `(date, nClicks) >= 8`, `IQR` | 25 (17, 291) | **−0.3408** [−0.5093, −0.1616] | .0029 | 3 / 14 | −0.3557 ± 0.0401 | .646 |
| **Sensitivity (`S03`)** | `(date, nClicks) >= 5`, `SD` | 43 (21, 398) | −0.3568 [−0.4791, −0.2309] | .0002 | 3 / 18 | −0.3316 ± 0.0385 | .256 |
| **Sensitivity (`S03`)** | `(date, nClicks) >= 10`, `SD` | 19 (15, 241) | −0.4004 [−0.5954, −0.1991] | .0041 | 4 / 11 | −0.3869 ± 0.0423 | .386 |
| **Secondary (`S03`)** | Frozen `S02`-GAL template `>= 8`, `SD` | 12 (11, 115) | −0.2564 [−0.5574, +0.0728] | **.160** | 5 / 6 | −0.2541 ± 0.0584 | .500 |
| **Secondary IQR (`S03`)** | Frozen `S02`-GAL template `>= 8`, `IQR` | 12 (11, 115) | −0.2118 [−0.4560, +0.0757] | .168 | 3 / 8 | −0.1227 ± 0.0665 | .088 |
| **Secondary sens. (`S03`)** | Frozen `S02`-GAL template `>= 5`, `SD` | 25 (18, 190) | −0.3587 [−0.5632, −0.1391] | .0060 | 4 / 13 | −0.3060 ± 0.0539 | .166 |
| **Within-vowel guard (`S03`)** | `(date, nClicks, vowel) >= 5`, `SD` | 16 (12, 96) | −0.4175 [−0.6353, −0.1899] | .0090 | 1 / 10 | −0.3460 ± 0.0790 | .186 |
| **Vowel `a` only (`S03`)** | `(date, nClicks) >= 5`, `SD` | 8 (6, 48) | −0.5806 [−0.8258, −0.3329] | .0315 | 0 / 6 | −0.2589 ± 0.1047 | .002 |
| **Vowel `i` only (`S03`)** | `(date, nClicks) >= 5`, `SD` | 8 (8, 48) | −0.3375 [−0.6036, −0.0554] | .1000 | 1 / 6 | −0.4650 ± 0.0940 | .901 |
| **Post hoc `median-vs-IQR`** | `(date, nClicks) >= 8`, `median` vs `IQR` | 25 (17, 291) | −0.2369 [−0.4073, −0.0708] | .0156 | 4 / 13 | −0.2209 ± 0.0513 | .385 |
| **Post hoc exploratory lead** | `min_ICI > 0.05 s`, `(date, nClicks) >= 8`, `SD` | 21 (15, 236) | **−0.3876** [−0.5707, −0.1911] | .0035 | 3 / 12 | **−0.2603 ± 0.0434** | **.001** |
| **Reference (`S02` GAL)** | `(date, nClicks) >= 8`, `SD` | 358 (107, 8,348) | −0.2195 [−0.2833, −0.1513] | .0001 | 28 / 79 | — | — |
| **Reference (`S02` GAL)** | `(date, coda_type) >= 10`, `SD` | 256 (80, 5,272) | −0.2353 [−0.2983, −0.1721] | .0001 | 11 / 69 | — | — |

## Why the gap-shuffle null overturns the zero-null conclusion

1. **Same-gap coupling:** One unusually short gap in a coda simultaneously lowers `mean(ln ICI)` and raises `SD(ln ICI)`, so even when every gap position is shuffled independently across codas within a cell, `mean_rho` averages **−0.3975** (primary) and **−0.3557** (`IQR`). The observed `−0.4088` is therefore completely ordinary under independent gap positions (`p_shuf = .402`).
2. **Planned template test:** Beside the headline, the planned `>= 8` frozen `S02`-GAL template test gave `−0.2564` with `p = .160` and a 95% CI `[−0.5574, +0.0728]` that includes zero, and matched its gap-shuffle null (`−0.2541`, `p_shuf = .500`).
3. **Exploratory lead (`min_ICI > 0.05 s`):** Removing codas with any gap `<= 0.05 s` reduces the left-tail shuffle baseline to `−0.2603 ± 0.0434` while observed `rho` stays `−0.3876` (`p_shuf = .0010`, 15 dates, 236 codas; vowel `a` alone also exceeds its shuffle null at `p_shuf = .002`, though on only 6 dates). Because this cut was chosen post hoc, it is an exploratory lead only.

## Limitations and next step

- Any future test of tempo-rhythm coupling must test against the **within-cell gap-position shuffle null** (not zero) and pre-register a gap-floor cut (e.g., `min_ICI > 0.05 s`) on fresh single-caller Pacific recordings (`>= 10` dates).

## Verification

- `score.py --self-test` verified scale-invariance of `S02`-template assignment and `rho ≈ 0` (`−0.0519`) under synthetic isometric scaling.
- Independent pure-Python stdlib `check.py` verified both SHA-256 digests, eligible counts (`9,979` `S02` GAL, `563` `S03`), cell/date counts, and equal-date mean `rho` across all four primary/secondary/reference checks to `max_abs_diff = 5.551e-17 < 1e-9`.
