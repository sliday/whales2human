# A global gallery adds five dates but little evidence for detecting new names

**Post-score correction for #2529.** Apply the [2 ms screen](id-newcaller.md#which-recordings-count)
before building any gallery, excluding both sides of each match
including disputed credits. Global templates compare 68 of 952
missing calls with 254 enrolled on the same date, supplied type
and click count. Only 45 of 685 first-date calls qualify, from
seven IDs on six dates. Their shape AUC is .492 by date and .573
by ID pair. Dropping one date gives .401–.530 by date.

## Changing templates versus changing comparisons

Entries show AUC by date / by ordered missing–enrolled ID pair.
Larger distance divided by half the nearest rival separation predicts
a missing template. See the [original protocol](id-newglobal-plan.md)
and [correction](id-newcaller-correction-plan.md).

| Comparison | Dates | ID pairs | Shape | Duration |
|---|---:|---:|---:|---:|
| Local |7|11|.582 / .526|.649 / .572|
| Same queries, local nearest with global rivals |7|11|.596 / .533|.658 / .575|
| Same queries, global nearest |7|11|.567 / .503|.547 / .459|
| Global on local dates |7|12|.532 / .495|.520 / .442|
| Five additional dates |5|8|.611 / .641|.553 / .512|
| All global |12|20|.565 / .554|.534 / .470|
| Global, queries within one unit |10|15|.626 / .565|.565 / .487|
| Global, queries from different units |4|5|.575 / .520|.497 / .418|

On the local comparisons the global nearest shape crosses units
on 18/36 missing and 103/182 enrolled calls. The extra comparison
on local dates is J 5R1 on May 3, 2008 (shape .404). New dates
add 19 missing calls. Same-unit and cross-unit subsets share
queries and dates. Raw global shape scores .657 / .644 overall,
.875 / .800 across units on nine missing calls and .639 / .591
within unit. On the common pairs raw shape goes from .601 / .559
local to .605 / .569 global.

## Sparse later tests

Across 2014–16, 14 missing and 27 enrolled calls meet on three
dates and four ID pairs (.434 / .400 shape vs .483 / .387 duration).
Only five of 386 first-date calls qualify. March 19, 2015 adds
two calls against 5151 (5133 and 6070). April 1 supplies three
5726 calls against 5759 in S 1+1+3. Together first-date shape
scores .329 / .320 and duration .422 / .315. None of the 329
5586 calls has a mixed comparison. Across all years same-unit
first dates have four dates (.566 / .633 shape). For previously
seen names missing this template only 23/267 calls qualify
globally (.638 / .534). Repeated calls and ID pairs are dependent.
First appearance refers to archive availability only.

## Reproduction

Run `python3 -IB experiments/id_newglobal.py ../inputs`.
Uses the Dominica Sperm Whale Project [S01](../SOURCES.md#s01-dominica-dialogues)
catalogue. Of 2,422 calls, 341 lack two global candidates and all
others have valid ratios. The corrected #2333 check gives 61
correct and 163 incorrect offers. The local comparison reproduces
1,163 combinations. See [queries](id-newglobal-queries.csv),
[pair scores](id-newglobal-pairs.csv) and [summaries with omissions](id-newglobal-summary.csv).
Unprefixed metrics use global templates throughout, including
on local support. Blank metrics indicate unavailable comparisons.
