# Matching a recording across pulse estimators weakened on distant marks

[T-2134](https://github.com/DenisSergeevitch/whales2human/pull/2134) · [Plan f14e5fbaf](id-protocolshift-plan.md) · [Date scores](id-protocolshift-days.csv) · [Exclusions and omissions](id-protocolshift-results.txt)

**Retire the general file-linking rule.** Two estimators on the same
16 marks linked recordings with 86–90% balanced success across panels.
On the final 16 distinct marks, three of four panels fell below the
planned 60% minimum. In later systematic recordings performance fell
from 86.21% to 52.01%. This is file pairing, with no animal identity
or behavior observed.

## Two-way assignment

Exploratory follow-up to [#2132](https://github.com/DenisSergeevitch/whales2human/pull/2132).
Take two different files on the same sheet, day and protocol. At
recording end, match their first 16 phase (P) values to the two final
blocks of 16 autocorrelation (A) or cepstral (C) values. Each block
is sorted. The lower sum of mean absolute distances wins. A tie gets
half. The first and last blocks are separated by at least one second.
Compare the same estimator across blocks (PP), a median-only match
and both estimators on the first block itself.

| Panel | Files / pairs / dates | PA | PC | PP | Median PA | Same marks PA | PA date omission |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2015–16 first clicks |33 / 47 / 10|76.33%|69.17%|62.33%|65.50%|87.17%|73.70–81.85%|
| 2015–16 systematic |68 / 190 / 13|58.57%|58.57%|49.36%|55.02%|90.30%|55.12–63.45%|
| 2022–23 first clicks |80 / 189 / 20|56.42%|43.92%|75.21%|57.02%|88.11%|54.13–59.39%|
| 2022–23 systematic |119 / 219 / 29|52.01%|54.66%|60.23%|47.82%|86.21%|50.30–53.87%|

Pairs share files. Average pairs within dates and then dates equally.
Dates can recur across protocols. On July 6, 2022 the only systematic
pair matched under PP and same-mark PA but swapped under disjoint PA.
Only 22.87% of later systematic first-block A estimates agreed with P
within 0.10 ms (inclusive with 1e-12 rounding tolerance, weighted by
file then date). Strong relative matching can coexist with poor
absolute agreement. No estimator is an independent truth standard.

## Shared marks and repeated files

[Diagnostic plan b291bd578](id-protocolshift-repeat-plan.md) · [Counts](id-protocolshift-repeat.txt)

Before scoring we removed all eight repeated workbook names and all
within-file tied times. After scoring, across 1,138 same-date file
pairs including singletons, only one shared a single exact TOA.
None shared four times or a four-mark gap string at millisecond
resolution. A missing match cannot exclude clock shifts or reprocessing.

Using each file only once in lexical pairs left PA scores of 76.67%,
48.72%, 46.00% and 58.62% in the table's order. In later systematic
files, pairing interleaved eight-mark subsets locally reached 82.39%
across all pairs versus 57.30% for distant subsets of the same size.
Local conditions may persist briefly without transferring through the
recording. Changing source mix, signal quality or propagation can
also explain this. Independently localized simultaneous measurements
would be needed to isolate an estimator effect.

## Replay

Credit Mevorach et al. [S120](../SOURCES.md#s120-dominica-pulse-intervals),
Project CETI and DSWP. Gero and Mevorach collected observations. The
authors combined automated detection with manual marks where needed.
Use the linked workbook revision 547f93d4 as ../inputs/IPI_dataset.xlsx.
Separate workbook terms unclear. Only aggregate comparisons distributed.
The script checks SHA-256. Tested on Python 3.11 with openpyxl 3.1.5.

~~~sh
python3 -IB experiments/id_protocolshift.py ../inputs | cmp - experiments/id-protocolshift-results.txt
git diff --exit-code -- experiments/id-protocolshift-days.csv
python3 -IB experiments/id_protocolshift_repeat.py ../inputs | cmp - experiments/id-protocolshift-repeat.txt
~~~

[Separate aggregation](id-protocolshift-check.txt) reweights the daily
scores and recalculates the date omission ranges.

~~~sh
python3 -IB experiments/id_protocolshift_check.py | cmp - experiments/id-protocolshift-check.txt
~~~
