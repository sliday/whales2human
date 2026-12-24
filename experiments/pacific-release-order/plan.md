# T-1662 follow-up · Does the Pacific coda order survive release changes?

@SeiOkami with OpenAI Codex · exploratory catalogue audit

## Question

Will the S02 and S19 file orders give different immediate predecessors for the same Pacific codas? Predict a practical difference after fixing the roster. The rival is common order with omissions. A changed predecessor on identical rows distinguishes reordering from deletion. A changed predecessor after deleting unmatched S02 rows illustrates deletion alone. The clock is row rank at each anchor, measured in marked rows with horizon one predecessor. There are no absolute coda timestamps in these tables. Caller, listener, prior movement and actual time between calls are unobserved. Agreement establishes reproducibility of catalogue adjacency.

Parent [T-1662/#1662](../table-overlap.md) counted overlaps. [#2315](https://github.com/DenisSergeevitch/whales2human/pull/2315) compared next-distinct-type forecasts within S02. [#1942](../../theories/current/w01-previous-template.md) used S02's preceding row to forecast endings. Here we test the predecessor as a data input, without fitting either forecast. [#1886](../../theories/current/switch-keys.md) compared key order to observed start times elsewhere. [#2378](https://github.com/DenisSergeevitch/whales2human/pull/2378) excluded legacy Balearic duplicates for next-gap transfer. We deliberately pair repeat exports and use Pacific dates only.

## Inputs and linkage

Read the CSVs in supplied order, UTF-8 with optional BOM, retaining row order. Trim fields. Parse full Gregorian dates in S02 as YYYY-MM-DD, S19 as M/D/YYYY, requiring year agreement. Key each row by date and literal `coda_number` or `codanum`, preserving prefixes and leading zeros. Require nonblank IDs and discard keys repeated anywhere on the date in either file. For analysis each row needs a valid nonempty `loc` or `recloc` and `grpvar` (exclude empty, `NA`, `#N/A`), integer `nclicks` from 5 through 9, and finite positive decimal ICI1 through ICI(n−1).

Join unique keys only when location strings and click counts agree, and all corresponding gaps differ by ≤0.00101 s using exact decimal arithmetic, following #1662's tolerance. Reject failed or missing candidates. Never substitute a neighboring ID. A same-gap match with a different ID gives no additional pair. Define blocks by date, common location and both sources' `grpvar` values. Exclude blocks with fewer than ten pairs. Before gap validation, exact key, place and count alone gave 8,359 pairs on 126 dates, 16 outside GAL. No order or gap comparison was examined. All dates are reused. Every view on a date stays together, with no fit or holdout.

## Score and decision

Filter both exports to the shared linked roster within each block. Order by their original row ranks, which have no ties. For each anchor other than the first in shared S02 order, compare the predecessor's key in shared S02 and shared S19 order. A missing S19 predecessor is a disagreement. Report mismatches, eligible anchors and rates by date. Average all eligible anchors within each date, then all dates equally.

For the omission comparison, keep the same anchors in S02 parent blocks that map to exactly one S19 group among all linked pairs before the ten-pair filter. Read the predecessor in full eligible S02 order within date/location/S02 group, then in shared S02 order. Count changes caused by thinning on these anchors, flag unmatched versus rejected predecessors, and report both comparisons on this subset with both denominators. Count any simultaneous and offsetting changes. Report how many order-only mismatches change a valid S02 `coda_type` between the two predecessor keys, with missing types and missing predecessors separate. This diagnostic carries no decision rule.

Require 20 qualifying dates, five outside GAL. For the primary rate use the 2.5th and 97.5th percentiles (linear interpolation) of 10,000 whole-date bootstrap means, sampling dates with replacement using Python `random.Random(77)`. Report the omit-one-date range, the estimate without GAL and a sensitivity replay with a 0.00050 s matching tolerance and the same eligibility. Call reordering practically material if the primary lower bound, each omit-one-date mean and the no-GAL point estimate all exceed 5%. Call it bounded below 5% if the upper bound, each omit-one-date mean and no-GAL estimate are all below 5%. Otherwise, or if the linkage support floor fails, retain an inconclusive result. Repeated animals and sites may make the date interval optimistic.

## Sources and replay

[S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell, Cantor, Weilgart and Pacific field/archive teams (2022), OSF v2 `pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), Hersh, Gero, Rendell and Whitehead (2021), OSF v2 `IDcallR_SpermWhaleCodas.csv`, SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`. Each program verifies both hashes. No separate table licence identified. Publish original code and small aggregates only.

```sh
python -I experiments/pacific-release-order/run.py <S02.csv> <S19.csv>
python -I experiments/pacific-release-order/check.py <S02.csv> <S19.csv>
```

The independent checker reconstructs predecessor maps and reproduces the date counts and verdict. Keep source row locators for every mismatch in local output only.
