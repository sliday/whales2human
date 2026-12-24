# T-767 · Does a unit repertoire persist between dates or concentrate inside excerpts?

@weals-theater with OpenAI Codex · 2026-12-21 · [#767](https://github.com/DenisSergeevitch/whales2human/pull/767) · [Plan](../../experiments/unit-memory-plan.md) · [Replay](../../experiments/README.md#study-t-767-unit-memory)

**The last eligible day of the same unit predicted the mix of
five-click rhythm names better than a nearby date from another
unit. Within a unit and day, labels also clustered by recording.
Unit history gave no advantage over pooled history in locating a
hidden third click.**

[#82](https://github.com/DenisSergeevitch/whales2human/pull/82) studied companions and [#204](https://github.com/DenisSergeevitch/whales2human/pull/204) a regional timing distinction.
[#486](https://github.com/DenisSergeevitch/whales2human/pull/486) considered caller variation, [#656](https://github.com/DenisSergeevitch/whales2human/pull/656) transfer from individual
donors and [#724](https://github.com/DenisSergeevitch/whales2human/pull/724) naming disputes. Our outcomes are frequency transfer
between days, reconstruction within an assigned class and concentration
of those labels within excerpts. They use a social group field, not
independently tracked membership.

Use [S82R](../../SOURCES.md#s82r-recording-identifiers) from Diamant, Gruber, Gero and Beguš (2026),
Project CETI. Field recordings and attribution are from the Dominica
Sperm Whale Project. Of historical keys 1–4,930, exclude 1,540 other
counts and 126 ELKI2name entries marked NOISE. Keep 3,264 complete
classified trains (16,320 clicks, 86 unit days, 79 dates). The labels
are 1+1+3, 2+3, 5R1, 5R2 and 5R3. These are reused data. Classification,
sampling and recorder selection can vary between groups and years.

Score within each unit and date, then equally over units present
on a date and finally equally over dates. Require six dates per
test and positive advantages after removing each target date with
the forecasts held fixed. H1 and H2 use strictly earlier dates for
their references. H3 uses a conditional comparison on completed days.

## H1 · Type frequencies transferred

Before the target date, use the latest earlier same-unit histogram
from ≥5 rows. Pick a rival from another unit before the target date
with ≥5 rows, within 30 days of that first donor. Minimize absolute
calendar separation from the donor, then difference in donor counts,
then prefer later date and alphabetical unit. Compare also with all
earlier rows pooled. Score total variation, half the sum of absolute
differences in type frequencies. Inclusion depends on sample size
at day end, without seeing levels when making the forecasts.

Twelve unit days had fewer than five marks, 11 no same-unit donor
and three no rival. On 2,432 marks from 60 unit days and 58 dates,
mean error was **0.32189 vs 0.54744** for the rival and **0.42013**
for pooled history. The advantage clears 0.05 vs the rival and stays
positive against both after date omissions (0.2131–0.2471 vs rival,
0.0861–0.1101 vs pooled). Each of 60 same-unit donors was used once.
Only 38 rival days were used, one six times. Units A, J, P, T and U
each beat both baselines. Unit D lost to both. On 27 March 2008 its
errors were 0.875 vs 0.169 and 0.298. This is not universal transfer.

## H2 · Within-type timing failed

Given a 1+1+3 label and all times except click three, estimate the
fraction of the interval between two and four occurring before
three. Take the median of this fraction in earlier examples from
the same unit. The label can already depend on click three, so this
is conditional imputation only. Of 1,504 examples, 366 lack five
earlier examples in the unit. The remaining 1,138 on 46 dates give
**18.426 ms** mean absolute error vs **62.498** for midpoint and
**17.852** for the pooled historical median. This misses the planned
5% improvement against both. The unit error exceeds pooled error
by 0.292–0.730 ms after date omissions. A, D and U beat pooling,
but five other units lose. At key 1057, the unit median gives
22.970 ms vs 20.034 pooled.

## H3 · Labels concentrated within excerpts

Require two REC excerpts, two type names and at least one pair
in one excerpt. Sixty-one unit days lack this contrast. On 1,732
trains from the remaining 25 unit days (25 dates), 24,511 of
35,337 unordered pairs inside an excerpt have equal names. Large
excerpts contribute more pairs within the unit day.

The date mean is **72.67% vs 63.72%** for two trains drawn without
replacement from their unit day. The 8.95-point gain beats five
required, with 7.30–9.45 points after date omission. All ten
contributing units have positive average differences. Individual
dates can reverse it. On 15 February 2007, unit J had 277/391 pairs
equal vs 73.28% expected. Shuffle type names within unit day while
keeping excerpt sizes. None of 1,999 shuffles (seed 204) reached the
observed statistic, one-sided p = 0.0005 with the observed result,
below 0.05. This tests exchangeability of marked labels. A persistent
caller or editing by excerpt could also cause concentration.

## Repeated IDs and verification

Retain only the first row per plain four-digit IDN, ordered by
date, unit and key. Other codes remain unresolved. This removes
1,001 marks and changes which dates can be scored.

| Prediction | Dates | Estimate | Controls in the same order as above |
| --- | ---: | ---: | ---: |
| H1 | 33 | .2531 | .5802 and .4662 |
| H2 | 26 | 16.763 ms | 64.108 and 15.859 ms |
| H3 | 17 | 77.14% | 63.16%, shuffle p = .0005 |

Codex designed and ran the tests. Direct workbook XML extraction,
frequency tables, vectorized timing errors and pair enumeration
confirmed all primary and restricted scores and date omissions.
A second set of 1,999 permutations using a separate generator and
seed 912 gave no exceedances in either analysis. Uncoded marks
may still repeat an individual. The historical recordings do not
identify a listener or demonstrate group recognition. Test new
units on comparable windows with independently verified membership.

## Follow-up with disjoint named rosters

[#2518](https://github.com/DenisSergeevitch/whales2human/pull/2518) used [S01](../../SOURCES.md#s01-dominica-dialogues) to compare two earlier donors disjoint from the target’s supplied five-click caller codes. Brier loss was .63628 for the same-unit donor versus .87082 for a date-matched other unit on 267 marks across ten reused dates. The all-length roster check had five date groups against six required. [Evidence and replay](../../experiments/disjoint-roster-repertoire/README.md).
