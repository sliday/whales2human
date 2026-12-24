# T-1922 · Caribbean click patterns ranked recordings alike on 55.41% of date-balanced comparisons

[#1922](https://github.com/DenisSergeevitch/whales2human/pull/1922) · [First plan commit](https://github.com/weals-theater/whales2human/blob/ef053dbefee685668febe3b0d99caf32b34c4533/experiments/caribbean-orders/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · [plan](../../experiments/caribbean-orders/plan.md) · [Mediterranean parent #1882](https://github.com/DenisSergeevitch/whales2human/pull/1882)

**The 2019–20 Caribbean comparison narrowly cleared its descriptive target.** Across 44 dates, if one recording had shorter codas of one pattern, it also had shorter codas of another shared pattern in 55.41% of date-balanced comparisons. The target was 55% and independent random directions would give 50%. Restricting the two patterns to different click counts gave 57.86% on 35 dates. In a shuffle test 161 of 1,999 scores reached or exceeded the main result. This leaves substantial uncertainty about whether recordings really share a tempo across patterns.

## What transferred

The [Mediterranean study](https://github.com/DenisSergeevitch/whales2human/pull/1882) reported 64.35% agreement and [historical Dominica](https://github.com/DenisSergeevitch/whales2human/pull/1899) 58.90%. The new dates come from separate field encounters. Unlike those comparisons, this workbook supplies no usable per-call type code. We tested the same ordering prediction with a new definition of form. [T-1489](../../theories/current/longer-faster-caribbean.md) used this survey for a different question about click count and gap length. These dates have therefore been studied before.

A form is a click count and a sequence of bits. A gap earns a 1 if it is at least 1.5 times the median of the other gaps in that coda. Five clicks with only the last gap marked give `0001`. Stretching every gap by the same factor preserves the pattern. Form assignment uses the relative gaps and never reads total duration.

Compare two recordings within the same reporting date, location and repertoire group. Within each shared form, compare the median span from first to last click, computed by summing gaps per call. A pair of shared forms scores 1 if the same recording has shorter spans in both, 0 if the order reverses and half for a tie in either. Average over form pairs within a recording pair, then recording pairs within a date, then dates. The different-count check uses only pairs of forms with unequal numbers of clicks. The count baseline discards the bits before estimating spans.

## Weights and span estimates

The last three columns give equal weight to each date, each recording pair or each elementary comparison of two forms, respectively. The counts give agreement, reversal and tie totals before weighting. Reused recordings and labels make these comparisons dependent.

| Grouping and span estimate | Dates | Recording pairs | Agree / reverse / tie | Dates equally | Pairs equally | Comparisons equally |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Click count, median | 37 | 265 | 533 / 275 / 0 | 59.44% | 63.30% | 65.97% |
| **Relative pattern, median** | **44** | **363** | **766 / 486 / 0** | **55.41%** | **58.54%** | **61.18%** |
| Different counts, median | 35 | 233 | 574 / 327 / 0 | 57.86% | 61.71% | 63.71% |
| Click count, mean | 37 | 265 | 536 / 272 / 0 | 60.21% | 63.67% | 66.34% |
| Relative pattern, mean | 44 | 363 | 788 / 464 / 0 | 60.19% | 60.42% | 62.94% |
| Different counts, mean | 35 | 233 | 586 / 315 / 0 | 61.68% | 62.19% | 65.04% |

The median result lost 5.77 percentage points when each date got one vote instead of each comparison. Changing the median to the mean gained 4.78 points on the same recording pairs. The count-only and relative-pattern rows have different support, so the gap between them cannot isolate the effect of grouping. Of the 351 elementary comparisons between different patterns of the **same** count, 192 agreed (54.70%, pooled).

The plan required at least ten main dates and five different-count dates, at least 55% main agreement, above 50% for different counts and above 50% in both after omitting any date. All held. Omitting 13 April 2019 brought the main estimate below 55% to 54.37%. The 55% criterion applied to the full sample only.

## How consistent is the ordering?

| Median analysis | Omit one date | Omit one year × FVUnit code | 2019 | 2020 |
| --- | ---: | ---: | ---: | ---: |
| Count | 58.32–61.10% | 57.75–61.10% | 59.17% on 19 dates | 59.74% on 18 |
| Relative pattern | 54.37–56.70% | 53.77–56.70% | 57.51% on 21 | 53.49% on 23 |
| Different counts | 56.62–59.56% | 55.98–59.56% | 60.80% on 18 | 54.75% on 17 |

Main agreement exceeded 50% on 25 dates, equalled it on three and fell short on 16. The two dates with the most pairs were 22 January 2020 (41 pairs, 77.72%) and 13 February 2019 (35 pairs, 41.90%). The 2020 estimate alone missed the main target.

On 10 February 2019 in GRN group 97, five-click patterns `0000` and `0001` ranked recordings `20190210_1607_codas` and `20190210_2059_codas` oppositely. Patterns `0000` and `0011` agreed on those files. Comparing `20190210_2029_codas` with the 20:59 recording, the four-click `000` and five-click `0000` patterns reversed the order.

| Separate median sensitivity checks | Main, dates / pairs | Different counts, dates / pairs |
| --- | ---: | ---: |
| Require the same bits under all interval perturbations up to ±1 ms | 55.20%, 43 / 347 | 56.43%, 34 / 227 |
| Require two or more calls per recording and form | 60.54%, 32 / 143 | 65.79%, 23 / 90 |
| Retain ambiguous recording labels | 57.86%, 46 / 409 | 60.91%, 37 / 268 |

The main comparison used 4,517 calls in 725 recording-by-form cells, including 252 singletons. Requiring repeats discards 220 pairs and changes which dates contribute. The interval perturbation tests the stability of classification only.

For the shuffle test each form kept its participating recordings within each date, location and group. Its vector of medians was independently permuted across those recordings, retaining reuse of a recording across pair comparisons. With seed 1882 the upper-tail fraction including the observation was 162/2,000 = 0.081. Unequal cell sizes can violate exchangeability and survey dates may be correlated. The preset descriptive pass remains exploratory.

## Recording identities and exclusions

Use [S28V](../../SOURCES.md#s28v-caribbean-repertoires), sheet `FULL`, all 6,181 rows in calendar years 2019 and 2020, including the DSWP prefix. Dates run from 10 February to 4 May 2019 and 17 January to 13 March 2020. Exclude the earlier years overlapping other releases. The 6,181 distinct `coda#` keys matched `REC` to `recording` and `FVgrp` to `grpvar` exactly in sheet `csv`. We used that sheet only to check the mapping. The 333 recording labels span 57 reporting dates and 55 repertoire groups. Two groups span two dates each. A group code does not identify a caller. We held date and `LocName` fixed within group, irrespective of row order.

We removed 92 calls outside three to ten clicks and three without valid positive gaps. We rounded each required interval to 0.1 microseconds. No exact gap vector repeated on a reporting date. Among the remaining calls, 203 came from 19 recordings whose embedded date disagreed with the reporting date, 87 from two recordings marked with multiple locations and ten from two names sharing the date and time stem `20190227_1417`. Excluding those recordings left 5,786 calls, 31,852 clicks and 309 recording identifiers in 57 date-location-group combinations. Of 1,148 possible recording pairs, 785 lacked two shared patterns, leaving 363 on 44 dates. Dates with no comparison receive no score.

Distinct recording names may cover overlapping sound. Differences in clock rates, recording conditions, callers or the mix of rhythms within a form could produce agreement. There is no evidence here identifying a listener or establishing a shared biological change. A stronger test would compare independently typed codas from localized callers with recorder clocks checked against an external reference.

## Replay

Felicia Vachon, Taylor A. Hersh, Luke Rendell, Shane Gero and Hal Whitehead (2022) compiled the catalogue and group assignments. Credit the Dominica Sperm Whale Project and Eastern Caribbean field and annotation teams. See the [study](https://doi.org/10.1098/rsos.211737) and [Royal Society acoustic data v1](https://doi.org/10.6084/m9.figshare.19732274.v1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Thanks to @vsem-azamat for identifying the archive in [#28](https://github.com/DenisSergeevitch/whales2human/pull/28). The pattern definitions and comparisons are ours. No workbook rows or audio are distributed.

Save the [workbook](https://ndownloader.figshare.com/files/35056751) outside the checkout as `$D/S28V/S28V.xlsx`. Both scripts verify the [planned SHA-256](../../experiments/caribbean-orders/plan.md). Run from the repository root with Python 3.11 or newer and openpyxl 3.1.5. Tested on Python 3.14.6.

```sh
python3 -I experiments/caribbean-orders/run.py "$D/S28V/S28V.xlsx"
python3 -I experiments/caribbean-orders/check.py "$D/S28V/S28V.xlsx"
```

Append `--cases` to the first command for individual comparisons. Codex planned the adaptation and wrote and ran both programs. The second reads the underlying worksheet XML directly, starts from forms, then builds recording pairs and computes rational scores. It reproduced the main and different-count totals, all three weighted scores and date-deletion ranges to six decimal places in percent, and all 161 shuffle exceedances. Both programs used the same observations.
