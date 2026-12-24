# Shape distance fails to outperform duration for missing templates

[Original plan](id-newcaller-plan.md) · [Correction plan ac872a5f6](id-newcaller-correction-plan.md) · [Code](id_newcaller.py) · [Coverage](id-newcaller-coverage.csv) · [Query scores](id-newcaller-queries.csv) · [ID pairs](id-newcaller-pairs.csv) · [AUC and omissions](id-newcaller-summary.csv)

**Post-score correction for #2529.** Only **36 of 952** missing-template
queries have an enrolled counterpart in the same competitive cell.
Seven cells on seven dates contain 182 enrolled queries and 11
ordered ID pairs. Shape ranks below duration under both weightings.

## Which recordings count

The original four analyses removed only identical rounded gap
vectors. Following [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/2529)
we applied the [2 ms rule](README.md#which-recordings-count)
to all four. The [shared screen](id_newcaller_screen.py) compares
unrounded decimal gaps before any label, unit, type or duration
filter. On each date, two rows match if they have the same click
count and **every gap differs by strictly less than 2 ms**.
Single clicks have no gap to compare and cannot enter scoring.

S01 lacks a reliable recorder identifier here. Conservatively
exclude both endpoints of every match, even for equal labels or
unlabelled counterparts. No disputed name wins by row order.
The [audit](id-newcaller-screen.csv) finds 498 matches touching
861 of 8,719 rows. Of those matches, 61 involve distinct positive
four-digit labels and touch 115 rows. Some close calls may be
different events. Exclusion avoids assigning either credit.

For example, on April 29, 2014, S 5R1 codaNUM2018 **8517 and
8611** (CSV lines 8365 and 8459) differ by at most 0.025 ms
but carry 6052 and 5759. Both leave the gallery. On April 1,
2015 the S 5R1 cell now has no earlier candidates and loses its
former 756 comparisons. Only S 1+1+3 contributes that day.

The named sample falls from 2,676 to 2,422. All histories and
calibration pools were rebuilt. A first date is the earliest
surviving S01 date across any type, before feature eligibility.
For every retained query this agrees with the unfiltered first
date. Screening uses the whole date. No later date enters a
prediction. Earlier plans and reported checksums describe the
original run. The corrected tables supersede its scores.

## Ranking on the corrected sample

AUC credits larger distance for a missing query than for an
enrolled query, half on ties. The primary score divides distance
to the nearest template by half its nearest-rival separation.
The gallery uses strictly earlier daily means in the same unit,
type and click count. All 1,752 queries with two or more earlier
candidates have defined ratios. Among them 369 first-date and
112 other missing calls remain. None of the 329 calls labelled
5586 on March 2, 2015 supplies a mixed comparison.

| Missing label | Dates | Missing / enrolled calls | Shape by date | Duration by date | Shape by pair | Duration by pair |
|---|---:|---:|---:|---:|---:|---:|
| All |7|36 / 182|.582|.649|.526|.572|
| First recorded S01 day |3|24 / 77|.533|.622|.631|.678|
| Earlier in another cell |4|12 / 105|.619|.669|.466|.512|

Average call comparisons per ordered ID pair in a cell, then
pairs per cell and cells per date. For equal ID pairs average
cells per date, then dates per pair. Omitting May 3, 2008 lowers
shape AUC by pair to .438. Omitting ID 5979 lowers it to .420.
Raw distances give .601 vs .630 by date and .559 vs .548 by
pair. Pooling 1,163 repeated comparisons gives .603 vs .507
for the primary score. May 3 alone supplies 468 combinations
from nine missing calls. These catalogue labels cannot establish
a new animal or identify a physical source.

[Historical scatter](id-newscatter.md) leaves one comparable
missing call. [Global templates](id-newglobal.md) cover 68 missing
calls on 12 dates, with 45 first-date calls scoring .492 by date.
On 1,887 comparable queries the [rolling raw cutoff](id-newreject.md)
removes two errors and one hit from #2333. Neither extra cutoff
changes late decisions on common support.

## Replay

From the repository root with Python 3.11 and Sharma et al. and
the Dominica Sperm Whale Project [S01](../SOURCES.md#s01-dominica-dialogues)
at `../inputs/S01/DominicaCodas.csv`, run the four scripts then the
[independent check](id_newcaller_check.py). It exhaustively compares
integer picoseconds, verifies all four query populations and
reconstructs both balanced AUCs from the individual query scores.

```sh
python3 -IB experiments/id_newcaller.py ../inputs
python3 -IB experiments/id_newscatter.py ../inputs
python3 -IB experiments/id_newglobal.py ../inputs
python3 -IB experiments/id_newreject.py ../inputs
python3 -IB experiments/id_newcaller_check.py ../inputs
```
