# T02 · Does an entry length-bias the next-gap residual?

**Original shift-null summary corrected after review.** On 13 previously examined S01 date groups, the observed entry-minus-no-entry residual remains **−21.604 ms**. The corrected 9,999-shift null median is **−19.413 ms**, p95 **−13.026 ms**, and upper-tail p **.7155**. The observed excess over the null median is **−2.191 ms**. The previously reported median −19.217 ms and p .7366 were produced by treating a date with no entry/no-entry contrast in a shift as zero; those null summaries are superseded.

@SeiOkami with Codex · [#1911](https://github.com/DenisSergeevitch/whales2human/pull/1911) ·
[frozen plan](../../experiments/entry-exposure-plan.md) ·
[scorer and independent checker](../../experiments/entry_exposure.py)

## Question and comparison

Does any other local role's click inside B's gap predict a positive signed residual in B's following gap (`following gap - host gap`) beyond the longer time available for entries in longer gaps? The strongest null is that B's cadence persists and longer host gaps both make an entry more likely and tend to precede longer gaps.

The closest result is [#1690](entry-context.md): its first-versus-continuing comparison matched the host-gap duration within 10% and mark phase within 0.20, and the proposed larger change failed. [#231](within-gap-phase.md) tested an ongoing click inside regular 30–300 ms gaps and used within-excerpt rotations. This audit compares any entry with no entry, with a seeded circular shift of the other-role click train while B's complete click sequence stays fixed. #1889 concerns motion masking a missing search click, a different question.

## Data and rules

Use only Sharma et al./DSWP S01 `sperm-whale-dialogues.csv`, pinned repository version `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. To avoid repeated same-encounter views, retain one pre-existing S01 tag per date: 106a, 114b, 119a, 061b, 078a, 085a, 090a, 091b, 097a, 100b, 115b, 133a and 134a. Exclude other tags and S19A reannotations. Group all retained REC excerpts by date. The views are reused exploratory data; no date is held out.

Convert each source `TsTo` and ICI separately to integer nanoseconds with decimal round-half-even, then accumulate the rounded gaps. A unit is one B gap x and its same-row following gap y. An entry is at least one click in any differently labeled row strictly inside x; multiple clicks count once and endpoint ties are nonentries. The outcome is `y - x` in milliseconds. A row with missing/noninteger `Whale`, an invalid role, or a missing or nonpositive required ICI makes its entire REC ineligible so an unknown click is not treated as no entry. Missing following gaps are counted separately and are not treated as silence.

The date statistic is the mean signed residual among entry gaps minus the mean among no-entry gaps, computed within each date and then averaged equally across dates with both classes. The null has 9,999 shifts, seed 26122304. Within each REC and focal local role, shift all other-role clicks by one uniformly sampled nonzero integer-nanosecond offset from 1 through T−1, with T equal to the earliest-to-latest click span, and wrap modulo T relative to the earliest click. This leaves all B gaps and their cadence fixed. The upper-tail p-value is `(1 + number of null statistics >= observed) / 10000`; quantiles use nearest rank.

## Results

The pinned file has 3,840 rows. The 13 chosen views account for 2,977 rows; 863 rows from other same-date tag views were excluded. Four REC excerpts containing 12 rows with missing role labels were excluded in full (236 rows total). No exact duplicate REC/role/timing source rows were found among the chosen views. The retained 2,741 rows yield 9,755 scored gap pairs across 13 estimable dates. The entry group contains 2,538 pairs and the no-entry group 7,217. Their pooled mean residuals are −61.590 and −28.249 ms; the date-equal contrast is −21.604 ms.

| Date | Entry | No entry | Difference (ms) |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 64 | 439 | −22.413 |
| 2014-04-24 | 37 | 114 | −38.705 |
| 2014-04-29 | 13 | 201 | −37.183 |
| 2015-03-02 | 1,117 | 2,936 | −33.194 |
| 2015-03-19 | 86 | 308 | −26.162 |
| 2015-03-26 | 519 | 1,077 | −48.345 |
| 2015-03-31 | 322 | 849 | −27.208 |
| 2015-04-01 | 76 | 334 | −11.368 |
| 2015-04-07 | 23 | 127 | +2.344 |
| 2015-04-10 | 193 | 434 | −25.769 |
| 2016-04-24 | 17 | 122 | −12.436 |
| 2016-05-12 | 36 | 126 | +19.091 |
| 2016-05-13 | 35 | 150 | −19.504 |

The corrected null median is −19.413 ms, its 95th percentile is −13.026 ms, and 7,154 of 9,999 shifts are at least as large as the observed statistic. The observed excess is −2.191 ms. The prior summary (median −19.217 ms, p95 −12.957 ms, 7,365 exceedances, p .7366) is preserved here as a superseded calculation: it imputed zero when a shifted date lacked both classes. The corrected calculation averages only dates estimable in each replicate, as specified by the plan. There were 2,737 terminal host gaps with no same-row following gap; these were not scored and do not imply silence. Deleting any one date leaves the equal-date difference negative (−25.0 to −19.4 ms, rounded).

## Reproduction and limits

Save the pinned S01 CSV at `$D/S01/sperm-whale-dialogues.csv` and run from the repository root with Python 3.11 or newer:

```sh
python3 -I experiments/entry_exposure.py --s01 "$D/S01/sperm-whale-dialogues.csv" --shifts 9999 --seed 26122304 --details
python3 -I experiments/entry_exposure_check.py --s01 "$D/S01/sperm-whale-dialogues.csv" --shifts 9999 --seed 26122304
```

Both implementations agree exactly on checksum, 2,741 retained rows, four excluded RECs (236 rows total, including 12 invalid-label rows), 9,755 scored gaps, date values, observed statistic and corrected null summary. `--details` prints every scored source locator and the full null distribution; it does not reproduce source rows.

This is an audit of a timing association on old, reused annotations, not a biological replication. `Whale` labels are local retrospective roles; S01 does not localize these events or show that B heard an entry. A circular shift cannot represent unrecorded calls, audibility, changing source distance or every possible shared context. S01 reuse terms are described in [the source ledger](../../SOURCES.md#s01-dominica-dialogues); no source table or audio is redistributed.

## Corrected original shift null (2026-12-23; post-score audit)

This correction follows [second owner review 6474661810](https://github.com/DenisSergeevitch/whales2human/pull/1911#pullrequestreview-6474661810), which the coordinator read after the original score. The review comment’s creation time relative to that score is unknown. The correction is post-score in the work sequence.

The original scorer and its independent checker had counted a date with no entry and no-entry cases after a shift as a zero contribution. This did not match the plan's equal-date statistic over estimable dates. Both implementations now recompute the estimable date set inside every shift. The observed result is unchanged; the original null median and p-value above are superseded. In 1,254 date-replicate instances across 9,999 full null draws, a date lacked both classes and was omitted for that draw.

| Panel | Dates | Observed O (ms) | Null median M (ms) | Excess E=O−M (ms) | Null p95 (ms) | Upper p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All eligible dates | 13 | −21.604 | −19.413 | −2.191 | −13.026 | .7155 |
| Original development | 7 | −33.316 | −29.908 | −3.408 | −20.839 | .7418 |
| Later dates from April 1 | 6 | −7.941 | −6.686 | −1.254 | +1.544 | .5907 |

A raw-positive gate requires an excess over the full null median of about +19.413 ms; exceeding the full null's 95th percentile requires about +6.387 ms. Neither criterion is met. Development and later results are separate views of the same reused S01 source, not independent confirmation. Whole-REC shifts disrupt cross-role turn-taking and do not isolate a local interruption.

## Owner-review exploratory correction (2026-12-23)

The coordinator read [owner review 6474426120](https://github.com/DenisSergeevitch/whales2human/pull/1911#pullrequestreview-6474426120) after the original analysis had been scored; the review comment’s authoring time relative to that score is not established here. The correction below was therefore a post-result step in this work sequence and is exploratory. It preserves the original score and reuses the same S01 release; it is not a confirmation or a causal test.

### Source and duplicate audit

The complete pinned file has 3,840 rows and 13,988 possible same-row adjacent gap pairs before analytic eligibility. Twenty-two rows in five RECs have local `Whale` labels outside 1–5; excluding each entire affected REC removes 260 rows and 986 possible gap pairs, leaving 3,580 role-valid rows and 13,002 available pairs. The affected REC groups are sw061b001_7071 (35 rows, 106 pairs, 3 invalid labels), sw061b002_14375 (110, 439, 1), sw078a001_3209 (66, 294, 6), sw119a001_3559 (25, 75, 2), and sw119b001_1690 (24, 72, 10). This is broader than the original 13-tag analysis, which encountered four invalid RECs containing 12 rows because sw119b was outside that preselected view set.

A counts-only same-day full-source diagnostic found 375 candidate edges, 317 safely collapsed components (317 later-copy rows), and 13 ambiguous components containing 62 rows. Under the strict analytic rule, ambiguous rows are excluded, not labeled as copies. Across all 3,840 source rows, the strict rule would remove 379 rows and 1,223 potential pairs. Within the 3,580 role-valid analytic rows, it removes 293 safe later copies plus 62 ambiguous rows (355 total), leaving 3,225 rows and 11,859 pairs. The 13 ambiguous components are retained only in the all-rows sensitivity. Removing a row never joins neighboring rows or changes adjacency within another source row.

### Local matched comparison

The primary match pairs an entry gap with a no-entry gap in the same REC, local role and gap ordinal, with host durations within 10%; no future gap length is used to match. Pair-label swaps leave recorded turn timing intact. Fixed panels are the original seven development dates and six previously examined later dates.

| Panel | Pairs | O (ms) | Null median M (ms) | Excess E=O−M (ms) | Upper p | +1 ms floor |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Development (7 dates) | 1,675 | −1.649 | −0.009 | −1.639 | .8647 | Fails |
| Later (6 dates) | 461 | −1.977 | −0.010 | −1.967 | .9642 | Fails |

The later dates remain exploratory. The all-rows sensitivity, retaining ambiguous components, gives 1,848 development pairs (O −1.694, M +0.009, E −1.703 ms, p .8980) and 518 later pairs (O −2.180, M −0.030, E −2.150 ms, p .9801). It does not change the direction of the excess.

| Panel | Date | Matched pairs | Mean residual difference (ms) |
| --- | --- | ---: | ---: |
| Development | 2014-04-16 | 77 | +1.708 |
| Development | 2014-04-24 | 27 | +0.588 |
| Development | 2014-04-29 | 10 | −5.122 |
| Development | 2015-03-02 | 869 | −1.378 |
| Development | 2015-03-19 | 91 | −2.385 |
| Development | 2015-03-26 | 338 | −3.089 |
| Development | 2015-03-31 | 263 | −1.862 |
| Later | 2015-04-01 | 84 | +2.102 |
| Later | 2015-04-07 | 19 | −2.036 |
| Later | 2015-04-10 | 191 | −4.228 |
| Later | 2016-04-24 | 17 | +2.469 |
| Later | 2016-05-12 | 122 | −6.076 |
| Later | 2016-05-13 | 28 | −4.095 |

### Whole-REC sensitivity

A whole-REC circular shift is included only as a sensitivity. It breaks observed cross-role turn-taking and cannot isolate a local interruption effect. Each panel requires valid entry and no-entry observations on every fixed date; invalid complete draws are rejected without using the statistic. Both panels obtained 9,999 valid draws before the fixed 9,990,000-attempt cap.

| Panel | O (ms) | M (ms) | E (ms) | Upper p | Attempts (rejected) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development (7 dates) | −35.706 | −34.409 | −1.297 | .6026 | 10,005 (6) |
| Later (6 dates) | −15.541 | −15.877 | +0.336 | .4713 | 10,375 (376) |

The local matched excess misses the +1 ms useful-effect floor in both panels, and neither panel has an upper-tail result. No evidence supports a positive next-gap excess after an entry under these comparisons. The data remain retrospective and unlocalized; the label-swap association is not evidence that a whale heard or responded to another.

Replay with the pinned source CSV:

```sh
python3 -I experiments/entry_exposure_source_duplicate_audit.py --s01 "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/entry_exposure_review.py --s01 "$D/S01/sperm-whale-dialogues.csv" --shifts 9999 --seed 26122304
python3 -I experiments/entry_exposure_review_check.py --s01 "$D/S01/sperm-whale-dialogues.csv" --shifts 9999 --seed 26122304
```
