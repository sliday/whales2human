# Removing a common shift loses about ten points of complete assignments

[Plan 0d288ee8a](id-paircenter-plan.md) · [Code](id_paircenter.py) · [Screen](id-paircenter-support.csv) · [Cells](id-paircenter-cells.csv) · [Days and omissions](id-paircenter-summary.csv) · [Label controls](id-paircenter-permutations.csv) · [Exact tails](id-paircenter.txt) · [Original twelve](id-paircenter-diagnostic.csv)

**Directed differences recover both names in 14.39% versus 24.30% for summed squared distance**, with equal dates. The deficit is 6.92–11.62 percentage points after dropping any evaluation date with predictions fixed. The difference rule gives 1.368 wrong names per pair versus 1.203, including 0.914 versus 0.750 outside the two actual labels. Every pair receives two distinct names.

| Unit | Dates | Distinct calls | Pair cells | Absolute | Difference | Wrong per pair, absolute / difference |
|---|---:|---:|---:|---:|---:|---:|
| F |2|93|2|4.50%|5.45%|1.588 / 1.592|
| J |4|213|8|25.71%|8.99%|1.217 / 1.504|
| U |3|140|13|35.61%|27.54%|0.929 / 1.038|

Of 242 date/unit/type/count strata, 176 have fewer than three prior names and 53 others lack two returning names. The remaining 13 yield 23 name-pair cells, ten distinct pairs and 4,976 combinations of 446 calls. Only one supported date falls after 2010. The comparison for J on April 10, 2015 uses separate tags. Neither common recording nor independent attribution is assured. Reused calls and earlier templates prevent independent-trial interpretation.

## Fixed controls

Permuting entire returning-name bundles within dates and identical participating strata gives 4,608 combinations. Average complete accuracy is 13.11% for differences and 19.47% for absolute costs. The numbers at least as high as observed are 821 and 322. For the difference rule's gain, 4,159 assignments do at least as well. This is a conditional label diagnostic. Two dates permit six permutations each and seven permit two. Historical labels and fitted predictions stay fixed. Different representation rates, shared histories and recording conditions weaken exchangeability.

On the excluded pairday panel alone, using the original earlier histories, differences recover 1/12 versus 0/12. The lone success is component 197 with overlapping mark windows. Errors number 15 versus 16 out of 24. Both methods yield 0/6 complete and nine wrong individual choices on the six with separate windows.

## Method

The primary [S01](../SOURCES.md#s01-dominica-dialogues) analysis excludes February 2, 3, 7 and 17 of 2005 from history and testing. Paircoverage screens within-day copies, supplied unit, count and type, timing and four-digit names. Exclude 9999. The gallery averages daily means of normalized gap shares across all strictly earlier qualifying dates. The scorer receives two anonymous calls. Both labels are guaranteed present by evaluation design.

For each ordered candidate pair minimize the squared difference between the observed and template contrast vectors. This equals twice the summed squared cost after fitting the same additive shift to both templates. The baseline uses zero shift. The replay verifies the identity and query reversal. Uniform ties within 1e−12. Average across all combinations per pair cell, then across cells per day and finally over dates. The comparison gives no support for this proposed correction.

Run with paircoverage, [mark sets](id-pairday.md), pairday and pairroster 16c654105. The temporary replay uses the small lead-runs, locator and sequence inputs in this repository.

```sh
python3 -IB experiments/id_paircenter.py ../inputs experiments/id_paircoverage.py ../inputs/id-markambiguity-sets.csv experiments/id-pairday-historical.csv experiments/id_pairroster.py | diff - experiments/id-paircenter.txt
git diff --exit-code -- 'experiments/id-paircenter-*.csv'
```
