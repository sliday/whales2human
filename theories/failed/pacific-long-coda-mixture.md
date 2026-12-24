# T-1998 · A catalogue mixture does not account for all long-coda clustering

**A mix of catalogue strata and extra clustering by date both appear in S02.** In the prespecified 11 clan × locality × year strata, codas of 11 or more clicks occur in 376 of 8,965 rows (4.194%). Strata differ in their long-coda rates (between-stratum `T_M = 4.24815`, permutation `p = 0.00001`), but even after holding each stratum's long-coda total fixed, calls are far more concentrated by date than exchangeability predicts (`T_D = 308.70621`, `p = 0.00001`). Each value is the floor from 99,999 randomizations plus one; the two-sided 95% Wilson upper bound for each Monte Carlo exceedance probability is `3.84 × 10⁻⁵`. Dropping any one of the 11 strata leaves both permutation p-values at the floor.

2026-12-23 · exploratory, reused S02 only · @SeiOkami with OpenAI Codex · [#1998](https://github.com/DenisSergeevitch/whales2human/pull/1998) · [Plan](../../experiments/pacific-occupancy/plan.md) frozen before scoring at `986e002f7ec902496ce1d142172fbb7cfb7d5ec6` · [scorer](../../experiments/pacific-occupancy/score.py) · [independent checker](../../experiments/pacific-occupancy/check.py)

## What the comparison says

The first shuffle assigns the observed total number of long labels uniformly across all rows. The second reassigns the fixed long-call total within each stratum while keeping every date's call count. The first detects rate differences between strata. The second tests whether dates are exchangeable inside the strata. The independent implementation exactly reproduced the eligible rows, number of long calls, both test statistics, and permutation exceedance counts.

**Addendum after review, 2026-12-23.** The `REG × GAL × 1989` stratum contributes `116.785` of `T_D = 308.706` (37.8%); omitting it lowers `T_D` to `191.921`, still with `p = .00001`. The `SH × NZL_S × 2010` stratum has no 11+ click codas. It contributes no date-clustering term and adds `0.10554` to `T_M`; omitting it lowers `T_M` from `4.24815` to `4.14190`. Thus 10 of 11 strata have date-level long-coda variation. The date roster spans more than one month in several strata: SH/GAL/2014 includes January and May, SH/NZL_S/2010 February and September, and PO/GAL/1987 April and June. This does not control for season or identify encounters: the source table provides no encounter or recording-effort labels for this split. Date concentration could still reflect seasonal sampling, encounter composition, or recording and annotation effort, not dependence within a biological encounter.

This is a descriptive result about one published catalogue. The mixture explanation is not sufficient by itself under the frozen strata, but the date clustering does not show dependence by an individual whale. Repeated callers, recorder effort, encounter composition, missing calls, or consistent annotation practices could all concentrate long calls by date. No independent recordings or callers were identified, so these same data cannot distinguish those possibilities.

## Relationship to previous work

This does not replace [T-203](../../discoveries/galapagos-clan-mixture.md), which asks whether a fitted mixture of S02 clan length distributions can explain S03, or its held-out-year recheck [#1594](../../experiments/clan-mixture-gate.md). Nor does it repeat [T-1192](coda-1192.md), which compares total-variation predictions of long repertoires across Pacific areas. The present target is the binary occupancy of 11+ click codas and the residual distribution of those calls across S02 dates within fixed clan, locality, and year strata. [T-1479](greeting.md) tests type typicality and repeats at day boundaries, and [#184](https://github.com/DenisSergeevitch/whales2human/pull/184) tests the W01 ending forecast by final call length; neither tests this conditional date exchangeability.

## Reproduce

Use S02 v2 `pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Keep the input outside the checkout; the scripts print only aggregate counts and scores. Python 3.11+ standard library is sufficient.

```sh
python3 -I experiments/pacific-occupancy/score.py DATA/pacific_coda_data.csv
python3 -I experiments/pacific-occupancy/check.py DATA/pacific_coda_data.csv
```

The frozen gate retains full ISO dates whose year agrees with the date, assigned clan, nonempty locality, and integer click count; it then keeps strata with at least five dates. One row labelled year 1987 has full date 1986-06-03 and is excluded. The 36 year-only dates and 682 unassigned-clan rows are also excluded. The first gate leaves 23,518 rows in 73 strata; applying the five-date rule removes 14,553 rows in 62 sparse strata. The tested sample is 11 strata, 91 dates and 8,965 codas. No source rows or coordinates are redistributed.

## Limit

The permutation p-values describe this fixed table under the stated exchangeability null. The 91 dates are not a set of verified independent encounters, the strata do not identify individual callers, and all S02 recordings have prior uses. No biological replication, population-level conclusion, signal meaning, or cause is established. The decisive next step would be continuously and independently sampled recordings with known callers and effort across dates, then apply the same occupancy and within-stratum exchangeability rules unchanged.
