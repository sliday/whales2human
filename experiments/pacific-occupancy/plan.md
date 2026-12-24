# T-1998 · S02 Pacific long-coda occupancy and exchangeability

Frozen before inspecting long-coda outcomes. Owner @SeiOkami; prepared with OpenAI Codex.

## Question and closest work

Does the pooled frequency of codas with at least 11 clicks mainly reflect different catalogue strata, or is there additional clustering by date inside a stratum? A catalogue mixture predicts different long-coda rates across clan × locality × year strata, with date allocation exchangeable within each stratum. Within-stratum date clustering contradicts that account. This is an occupancy test of the published catalogue, not a call-by-call prediction or a claim about individual callers.

The closest S02 results are [#184](https://github.com/DenisSergeevitch/whales2human/pull/184), which splits W01 forecast success by final call length, [#1479](https://github.com/DenisSergeevitch/whales2human/pull/1479), which tests type typicality and repeats at day boundaries, and [#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459), which shows catalogue order is not a clock across click counts and is nonrandom within count. [#1709](https://github.com/DenisSergeevitch/whales2human/pull/1709) tests cross-length clan accent; [#1685](https://github.com/DenisSergeevitch/whales2human/pull/1685) tests same-length clan resemblance. This test asks whether between-stratum rate variation or residual date concentration accounts for the occupancy of 11+ click codas. All S02 dates have prior uses; this is exploratory and has no independent confirmation set.

## Source and fixed sample

Use S02 v2 `pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` (SOURCES.md, S02). Keep the source outside the repository; publish aggregate results only. Its metadata lists no separate dataset license. No coordinates, raw rows, or source file will be redistributed.

One row is one catalogue coda. Define `long = 1` when integer `nclicks >= 11`, otherwise `0`. The threshold separates calls outside the supplied 3–10 click type classification and was fixed from the source schema before scoring. Include a row only if `date` is a valid full `YYYY-MM-DD` calendar date, `year` equals the date's four-digit year, `clan_name` is not `#N/A`, `loc` is nonempty, and `nclicks` is an integer. No exclusion uses `coda_type`, `grpvar`, intervals, or outcome value beyond defining `long`.

The stratum is (`clan_name`, `loc`, `year`). Include a stratum if it contains at least five distinct eligible dates; retain every eligible row in each included stratum. A date is the comparison unit; calls within it are clustered observations. Metadata-only inspection before this plan found one full-date/year mismatch (`1986-06-03` labelled 1987), which is excluded by the stated rule. Exactly these 11 eligible strata and date rosters remain (91 dates total, with no date shared across eligible strata):

| Clan | Locality | Year | Dates |
| --- | --- | ---: | --- |
| PALI | GAL | 2013 | 2013-02-11, 2013-02-12, 2013-02-13, 2013-02-14, 2013-02-15, 2013-02-16, 2013-02-17, 2013-02-18 |
| PO | GAL | 1987 | 1987-04-16, 1987-04-17, 1987-04-18, 1987-04-19, 1987-04-20, 1987-04-28, 1987-06-03, 1987-06-04, 1987-06-17 |
| REG | GAL | 1985 | 1985-02-23, 1985-02-24, 1985-03-08, 1985-03-09, 1985-03-10, 1985-03-21, 1985-03-23, 1985-03-24, 1985-03-29, 1985-03-30, 1985-03-31, 1985-04-12, 1985-04-14, 1985-04-17 |
| REG | GAL | 1987 | 1987-01-06, 1987-01-07, 1987-01-09, 1987-01-23, 1987-01-24, 1987-02-07, 1987-02-11, 1987-02-13, 1987-03-22, 1987-05-02, 1987-05-12, 1987-05-13 |
| REG | GAL | 1989 | 1989-04-27, 1989-04-29, 1989-04-30, 1989-05-01, 1989-05-02, 1989-05-04, 1989-05-05 |
| REG | GAL | 1995 | 1995-04-27, 1995-04-28, 1995-05-28, 1995-05-30, 1995-06-01, 1995-06-02 |
| RI | JPN_Ku | 2007 | 2007-04-29, 2007-05-04, 2007-05-07, 2007-05-21, 2007-05-24, 2007-05-26 |
| SH | GAL | 2014 | 2014-01-19, 2014-05-08, 2014-05-11, 2014-05-12, 2014-05-14, 2014-05-15, 2014-05-16, 2014-05-17, 2014-05-18 |
| SH | JPN_Og | 2008 | 2008-09-20, 2008-09-21, 2008-09-22, 2008-09-23, 2008-09-25 |
| SH | NZL_S | 2010 | 2010-02-02, 2010-02-04, 2010-09-11, 2010-09-12, 2010-09-16 |
| SI | GAL | 1999 | 1999-03-10, 1999-03-13, 1999-03-14, 1999-03-15, 1999-03-16, 1999-03-18, 1999-03-19, 1999-03-20, 1999-03-28, 1999-04-06 |

There is no held-out set: this S02 table and these dates have been examined in prior work. Partial-year dates, including rows whose `date` is only `1992`, and unassigned clans are excluded by the rule above.

## Scores and nulls

Report the overall long-coda fraction and each stratum's count, rate, and date-level rates. Compute two prespecified one-sided Monte Carlo randomization tests, 99,999 permutations each, Python `random.Random(4412026)` and `random.Random(4412027)`, with p-value `(1 + number of permuted statistics >= observed)/(100000)`. The familywise threshold is .025 for each test (Bonferroni across the two tests).

1. **Between-stratum mixture statistic.** For stratum `s`, let `N_s` be its coda rows and `K_s` its long rows; let `p = sum(K_s) / sum(N_s)`. Use `T_M = sum_s N_s * (K_s/N_s - p)^2`. Its null shuffles the fixed total number of long labels uniformly over all eligible rows. A small p-value shows strata differ in long-coda rate, consistent with mixture; this test alone does not identify a causal catalogue mechanism.
2. **Residual date-clustering statistic.** Within each stratum, let `n_sd` and `x_sd` be all and long rows on date `d`, and `p_s = K_s/N_s`. Use `T_D = sum_(s,d) (x_sd - n_sd*p_s)^2 / [n_sd*p_s*(1-p_s)*(N_s-n_sd)/(N_s-1)]`, omitting only zero-variance terms. Its null permutes the `K_s` long labels uniformly among rows within each stratum, preserving each stratum's long total and each date's call total. A small p-value shows date concentration beyond the mixture-only exchangeability model.

Both randomizations use the full fixed sample and no fitted thresholds. Report a two-sided 95% Wilson interval for each Monte Carlo exceedance probability (based on 99,999 draws) alongside the plus-one p-value. Also report the 11 leave-one-stratum-out recomputations of both statistics and p-values to expose a dominant stratum. If any stratum has (K_s=0) or (K_s=N_s), the within-stratum term has zero variance; retain it and state that it contributes no test information. If the entire eligible sample has zero or all long calls, stop with the test structurally uninformative. Report all 91 date-level numerators and denominators in the private output; public materials show aggregates only.

Interpretation is fixed: significant mixture and non-significant residual clustering is consistent with mixture accounting for the pattern, not proof that dependence is absent. Significant residual clustering indicates within-stratum date nonexchangeability; it does not establish caller identity or biological dependence. Both significant means both patterns are present; neither significant is inconclusive. A result driven by one stratum is reported as such. Repeated callers, recorder effort, encounter composition, source annotation practices, and date-level non-independence remain alternatives. These are catalogue occupancy statistics, not biological replication.

## Replay and independent check

Implementation and a separate checker will be added only after this plan commit and before scoring. From the repository root with Python 3.11+ and the original source placed at `DATA/pacific_coda_data.csv`, the frozen commands are:

```sh
python3 -I experiments/pacific-occupancy/score.py DATA/pacific_coda_data.csv
python3 -I experiments/pacific-occupancy/check.py DATA/pacific_coda_data.csv
```

The scorer must verify the pinned SHA, print exact sample exclusions, stratum/date totals, all date-level rates, the two observed statistics and permutation p-values, plus leave-one-stratum-out results. The checker must independently reconstruct inclusion and counts from the CSV and confirm the key statistics; it must not reuse the scorer's functions. Expected structural guard before outcomes: 11 strata, 91 non-overlapping dates, and the exact roster above. Any mismatch stops scoring for correction to the data interpretation, not the thresholds.

**2026-12-23 output note, after scoring.** To keep the committed replay aggregate-only, `score.py` prints the 91 date numerator/denominator pairs only with `--details`. The two commands above still reproduce the inclusion counts, statistics and p-values. The private date-level report used for review is produced with `python3 -I experiments/pacific-occupancy/score.py --details DATA/pacific_coda_data.csv`. This changes display only; no eligibility, statistic, null, seed, permutation count or threshold changed.
