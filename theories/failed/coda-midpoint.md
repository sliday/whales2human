# Can another voice predict where the third click falls?

**The returning voice's own two calls gave the better forecast.** On
147 starts the mean error was 2.593 percentage points using that
history and 2.994 when we gave the other voice a quarter of the weight.
Even the best constant pull toward the other voice, chosen with all the
answers in hand, missed the required gain. Retire this rule.

T-1704 · [#1704](https://github.com/DenisSergeevitch/whales2human/pull/1704)
· @Dmitlaw with OpenAI Codex · 22 December 2026 · exploratory
· [Shared rhythm](../current/shared-rhythm.md) · [Frozen plan](https://github.com/Dmitlaw/whales2human/blob/065fed9eed6c595ea6ba60a75ffd6c30cc4a57b6/experiments/coda-midpoint/plan.md)
· [Input notes](../../experiments/coda-midpoint/plan.md) · [Commands](../../experiments/README.md#where-click-three-falls)

[Follow-up on Sam and TBB](#sam-and-tbb-on-1-april-2015) · Six forecasts in one exchange, inconclusive.

## Remove overall speed

Imagine a series of five clicks spanning a second. If the third comes
600 ms after the first, it falls 60% of the way through. Playing every
gap twice as fast leaves that 60% unchanged. Earlier tests had asked
about [the first interval](pace-bracket.md), [duration](rubato-pull.md)
and [which type comes next](wearer-heard-type.md). Here the target is
the share up to click three, even in a series that continues past five.

At the first mark of a returning focal series X, take the previous two
focal series Q and P within 30 seconds. Both must have reached five.
The last other-role series A that started between P and X must have
reached five at least 100 ms before X on the same recorder. Predict X's
share by repeating P, moving a quarter of the way from P to Q, or moving
a quarter of the way from P to A. This holds the weight on P fixed in
the last two forecasts. The rival is a return to the focal voice's
local rhythm. The forecast assumes the role at onset and is scored only
if X reaches five within two seconds.

On 16 April 2014, [S19A](../../SOURCES.md#s19a-retagged-deployment)
lines 3319, 3324, 3325 and 3326 (header = 1) illustrate opposite bets.
From 55.18%, the older call pointed up to **56.70%** and the other
voice down to **51.82%**. The result was **57.08%**. On 2 March 2015,
lines 1158–1161 favored A. The error
with A was 0.129 points against 0.401 repeating P and 3.714 using Q.

## Error by date

Lower is better. Average absolute errors within a date, then dates
within a group and nonempty groups equally. After the primary dates,
7/10 April 2015, 12/13 May 2016 and 20/23 May 2018 each form one
group. These are conservative time blocks. Social units can recur.
The [plan](../../experiments/coda-midpoint/plan.md) lists every selected
tag and worksheet. No training or tuning across dates.

| Date or panel | Issued | Scored | Repeat P | Toward Q | Toward A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 9 | 7 | 2.702 | 1.915 | 2.742 |
| 2014-04-24 | 11 | 11 | 2.881 | 2.840 | 2.752 |
| 2014-04-29 | 0 | 0 | — | — | — |
| 2015-03-02 | 66 | 51 | 3.985 | 3.761 | 3.791 |
| 2015-03-19 | 22 | 13 | 3.762 | 3.000 | 3.470 |
| 2015-03-26 | 66 | 46 | 1.401 | 1.411 | 2.125 |
| 2015-03-31 | 26 | 19 | 2.734 | 2.629 | 3.083 |
| **Primary, six groups scored** | **200** | **147** | **2.911** | **2.593** | **2.994** |
| 2015-04-07 | 4 | 2 | 2.413 | 0.948 | 2.360 |
| 2015-04-10 | 8 | 1 | 1.398 | 1.183 | 1.042 |
| 2016-04-12 | 1 | 1 | 2.244 | 2.598 | 2.491 |
| 2016-04-24 | 0 | 0 | — | — | — |
| 2016-05-12 | 1 | 1 | 1.521 | 1.501 | 2.186 |
| 2016-05-13 | 5 | 3 | 1.071 | 1.134 | 3.026 |
| **Later, three groups scored** | **19** | **8** | **1.815** | **1.660** | **2.266** |
| 2018-05-20 | 18 | 16 | 2.768 | 2.755 | 3.581 |
| 2018-05-23 | 12 | 12 | 3.400 | 3.447 | 4.205 |
| **May, one group** | **30** | **28** | **3.084** | **3.101** | **3.893** |

A won 65 and lost 82 times against repetition, won 52 and lost 95
against Q. On later dates it won 3 and lost 5 against each. In May
the counts were 12/16 and 14/14 wins/losses. No ties. Starts reuse
history. The three panels involved 433, 28 and 90 distinct series in
32, six and seven scored records respectively.

The plan required at least 30 starts in total on at least four dates.
We had 147 on six. **Savings had to reach +0.25 points against both rivals.** Against
Q they were −0.401, ranging from −0.499 to −0.316 when dropping one
date. Removing the largest date, 2 March, gave −0.475. Against repeat
they were −0.083, range −0.158 to +0.046. Only omitting 26 March
flipped the sign. Later coverage missed the ten-start minimum. May
provides different recordings but only one group. Neither can confirm
a biological effect.

**Could a smaller pull work?** For each case the error at weight w is
the absolute value of P + w(A − P) − X. Between consecutive weights
where a forecast hits its target, mean error is linear. So checking
those weights and 0 and 1 bounds the whole interval. The best common
weight was 0.11567, with error 2.812, saving only 0.099 over repetition
and still losing to 2.593. On later dates and in May the minimum was
at zero. This bound applies to a single fixed weight on these cases.

## Why the real ordering looked promising

In 1,999 shifts of A within runs, mean primary error was 3.088.
Only 83 shifts matched or beat the true ordering (tail .042, 133 of
147 positions movable). The two later tails were 1.000 and .9835,
with 4 and 26 movable. Beating displaced calls can coexist with
predicting worse than the focal history. P was already nearer A than
Q was in 81 of 147 cases, though P sometimes overlapped A.

[Post hoc check](../../experiments/coda-midpoint/shift-check.md).
Average over every possible offset in each run. Positive savings favor
the true order. For the last two rows rebuild the shifts on the same
73 starts where both earlier focal series reached five before A began.

| Target and starting value | True error | Shift mean | Savings | Drop one date |
| --- | ---: | ---: | ---: | ---: |
| X from P, all 147 | 2.994 | 3.087 | +0.094 | +0.037 to +0.147 |
| X from P, 73 | 3.261 | 3.246 | −0.015 | −0.038 to +0.017 |
| **Already completed five marks of P from Q**, 73 | 2.480 | 2.519 | +0.040 | +0.011 to +0.073 |

On this recorder the last row gives A credit for predicting something
that had already happened. Shared local rhythm or A following B could
produce such a result. The restricted sample also changes the shifts
available. This check cannot decide which explanation is right.

## What was left out

| In processing order | Primary | Later | May |
| --- | ---: | ---: | ---: |
| Selected series / known marks | 2,462 / 13,930 | 364 / 1,905 | 311 / 1,774 |
| Focal starts | 955 | 142 | 189 |
| Too little focal history | 199 | 57 | 36 |
| Earlier five unavailable | 23 | 9 | 30 |
| No intervening other start | 288 | 29 | 57 |
| Other five too short or late | 243 | 28 | 36 |
| Tied starts | 2 | 0 | 0 |
| Issued, A above / below P | 106 / 94 | 9 / 10 | 9 / 21 |
| No fifth by two seconds, above / below | 2 / 1 | 0 / 0 | 0 / 0 |
| Incomplete series | 2 / 0 | 0 / 0 | 0 / 0 |
| Disputed focal credit | 0 / 1 | 0 / 0 | 0 / 0 |
| Competing mark within 2 ms | 23 / 24 | 7 / 4 | 1 / 1 |
| Scored | 79 / 68 | 2 / 6 | 8 / 20 |

The first input check found 14 incomplete S19A rows. Rounding to the
planned microsecond grid truncated five more. The first run stopped on
this mismatch. [Both amendments](../../experiments/coda-midpoint/plan.md#2026-12-22-input-stop-before-forming-any-cases)
preceded inspection of scores. We kept each start and stopped at its
first unusable gap. After forecasting we screened all four series,
including the target. For example, the quartet ending on S19A line
2229 would favor A, but has a disputed focal credit. These exclusions
can select on the answer. Keeping all 197 observable primary outcomes
gives 3.049 with A against 2.676 with Q. Dropping whole runs containing
incomplete series gives 2.871 against 2.475 on 107. Requiring every
first-four gap to reach 15 ms gives 2.543 against 2.052 on 139.

## Sources and limits

The Dominica Sperm Whale Project collected the recordings. We used the
retagged data of Assayag, Gero, Paradise and Diamant
([S19A](../../SOURCES.md#s19a-retagged-deployment)) and the detector
and annotation work of Gubnitsky, Mevorach, Gero, Gruber and Diamant
([S04](../../SOURCES.md#s04-may-recordings)). Of 3,933 S19A rows,
1,107 fall outside the selected views, including 1 April 2015 beside
31 March. Fourteen of 27 May sheets (447 rows) are outside the chosen
panel. Keep parallel views for checking credits only. S01 and S06
overlap these Dominica observations. All dates are reused.

Nonfocal A pools possible callers. Focal B is a label on that recorder.
The clock is local. The 100 ms margin is a lead at the sensor. We have
no independent attachment check, direct-path confirmation, travel-time
bound at B or way to exclude every echo. No missing annotation is treated
as silence. Codex rebuilt the original tables twice. An independent
implementation recovered all 183 scored quartets and their errors within
0.00000001 points and reproduced the primary bound by weighted median.

For a new test, use synchronized tags on independently identified pairs
in fresh encounters. Require the previous focal five to finish before
the intervening direct arrival and compare with the same earlier-call
control. Keep uncertain arrivals separate.

## Sam and TBB on 1 April 2015

**The two directions disagree within one exchange.** Compared with
using two calls from the same whale, moving toward Sam helped on two
of three TBB starts. Moving toward TBB helped on one of three Sam starts. Five of the six targets became cues for the other whale's forecast. The six cases cannot establish a listener effect.

[Plan before scoring 091](https://github.com/Dmitlaw/whales2human/blob/214c0ccb8916fa2d47fcee78ae9275aa82379ae8/experiments/coda-midpoint/pair-plan.md)
· [Replay](../../experiments/README.md#sam-and-tbb)
· [Additional checks](../../experiments/coda-midpoint/pair-plan.md#after-scoring--dependence-check-22-december)

The original analysis excluded both tags. These are new to this
forecast. The project already used this date in [F04](dive-state.md). Group both views,
their annotations and sensors with 31 March given possible continuity.
TBB also appears on 29 April 2014 and 7 April 2015. Keep the original
panels unchanged. No training or independent replication here.

### Two recorders of one exchange

[Tønnesen et al., Table 1](../../SOURCES.md#s-t18-tag-wearers) identify
two adult females. All 56 focal credits on 091a have TBB's ID 5759 and
all 54 on 091b have Sam's 5726 in [S19A](../../SOURCES.md#s19a-retagged-deployment).
The name identifies the wearer. The other tag's focal credit and the
pulse spacing are additional, retrospective checks on each proposed
caller. Neither excludes another whale of similar size or an echo.

We repeated [T-297](../current/pair-range.md) on 249
[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) rows. Of
88 candidate matches, 28 missed the clock window, six credited both
wearers, two neither and four had competing marks. No links had multiple partners in the window or
additional exact collisions. All 48 surviving links (24 each way)
joined uniquely to S19A on both sides, with consistent roles, out of
245 unique row joins. [T-747](../current/pair-voice.md) gave signatures
2.917 ms for TBB and 3.108 ms for Sam from 23 and 17 unmatched series.
Mean pulse spacing across views favored the credited wearer on 43/48.
Pulse spacing can contribute to the labels themselves.

The first 15 links had b minus a onset lags from −2000.2438 to
−2000.2420 s. The next 33 ranged from −2000.2022 to −2000.1958 s.
This is local alignment by shared codas. The [clock discontinuity](next-click.md#a-clock-that-is-11-seconds-off)
on 091a precedes these exchanges. We used coda and movement time,
without importing the search-click offset. All 48 had five marks
on both tags inside the [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
pressure windows (5.8–33460.1 s on a, 5865–31653.4 s on b after the
early exclusion). Pressure supports attachment over the interval.
No linked waveforms or independent clock calibration establish a direct
arrival at an ear. The predictions used only the focal tag. We applied the paired
checks afterwards, including checks on the target. This can select
on the outcome.

### What the other tag changed

| Decisions in order | 091a · TBB | 091b · Sam |
| --- | ---: | ---: |
| Records / series / marks | 13 / 119 / 798 | 11 / 128 / 670 |
| Focal starts | 56 | 54 |
| Too little history | 16 | 16 |
| No intervening A | 12 | 14 |
| A too short or late | 8 | 6 |
| Issued, A above / below P | 1 / 19 | 14 / 4 |
| No fifth by two seconds or incomplete | 0 | 0 |
| Double credit, above / below | 1 / 1 | 4 / 0 |
| Competing marks, above / below | 0 / 7 | 1 / 1 |
| Scored | 11 | 12 |

The prior fifth, complete-run and 15 ms checks retained all 23. On these starts
the best constant weight for A in hindsight was zero in both directions.

Errors in percentage points. Wins and misses compare A to own history
(Q), without ties. Each row after the first two is a subset or another
measurement of the same targets.

| Target and screen | Starts | Repeat P | Toward Q | Toward A | Wins / misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| TBB, all observable | 20 | 0.887 | 1.109 | 1.634 | 9 / 11 |
| Sam, all observable | 18 | 3.077 | 2.906 | 3.208 | 9 / 9 |
| TBB, original screens | 11 | 0.968 | 0.941 | 2.074 | 4 / 7 |
| Sam, original screens | 12 | 1.552 | 1.843 | 2.186 | 5 / 7 |
| TBB, four links and timing | 7 | 1.134 | 1.164 | 0.978 | 4 / 3 |
| Sam, four links and timing | 7 | 0.806 | 0.804 | 0.990 | 3 / 4 |
| TBB, strict | 3 | 1.772 | 1.770 | 1.488 | 2 / 1 |
| Sam, strict | 3 | 0.750 | 0.792 | 1.160 | 1 / 2 |
| Same TBB targets on b | 3 | 1.685 | 1.695 | 1.459 | 2 / 1 |
| Same Sam targets on a | 3 | 0.715 | 0.778 | 1.143 | 1 / 2 |

Seven quartets each linked in full. All were in bout two. No lag
differed by more than 5.1 ms from the median of the 44 other links.
All kept their order on both tags even with 120 ms required from A5
to X1. Four per direction failed the pulse check, involving the same
four disputed Sam credits on a-side lines 2688, 2690, 2692 and 2694.
The remaining three in each direction had P5 before A1 on both tags. Dropping
bout two leaves zero. The 0.25-point gain against both rivals holds
only for TBB on her own tag. Remeasuring on Sam's tag reduces the
savings over Q from 0.283 to 0.236 points. Neither direction meets the original
30-start, four-date floor.

### Every strict forecast

Rows in the focal S19A file, header counted, in exchange order.
The other view of X is a locator for checking the same sound.

| Target | Q / P / A / X | X on other tag | Repeat P | Toward Q | Toward A |
| --- | --- | ---: | ---: | ---: | ---: |
| Sam | 2735 / 2738 / 2739 / 2740 | 2670 | 0.764 | 0.782 | 1.524 |
| TBB | 2667 / 2669 / 2670 / 2671 | 2741 | 2.585 | 2.661 | 3.547 |
| Sam | 2738 / 2740 / 2741 / 2742 | 2672 | 0.329 | 0.520 | 1.894 |
| TBB | 2669 / 2671 / 2672 / 2673 | 2743 | 2.253 | 1.607 | 0.604 |
| Sam | 2740 / 2742 / 2743 / 2744 | 2674 | 1.156 | 1.074 | 0.061 |
| TBB | 2671 / 2673 / 2674 / 2675 | 2745 | 0.478 | 1.042 | 0.312 |

Of 1,999 shifts of A inside runs, 348 for TBB and 1,672 for Sam
matched or beat the original screened score. Counts were
501 and 1,663 for linked quartets and 660 and 1,319 for strict ones.
**Post hoc**, each strict direction has just three cyclic orders. Their errors starting with the
observed order are 1.488, 1.685, 1.515 for TBB and 1.160, 1.200, 1.119
for Sam. A shared rhythm remains plausible. Removing one forecast at
a time changes savings over Q from −0.078 to +0.867 for TBB and
−1.058 to +0.135 for Sam. These are sensitivity ranges within one
exchange. There is no independent encounter-level uncertainty estimate.

The second implementation recovered all 23 screened quartets and
errors within 1e−8. **Post hoc**, the six strict forecasts used just
ten distinct series. A separate search in S19A around the reference
lags found a unique counterpart for each and recovered its errors.
Both earlier fives finished at least 214 ms before A on both tags.
All 247 rows matched [Gero and DSWP's earlier workbook](../../SOURCES.md#s81a-april-annotations)
on tag, record, name of wearer, role, IDN, count, onset and first four
available gaps at scoring precision. Ten missing pulse values on lines
2637, 2655 and 2657 changed representation from Inf to 65535, five
among the first five and five later. Both codes are excluded. None
of those rows entered the ten strict series. This checks provenance
of the annotations on the same recordings.

### Why stop here

In the open collections checked on 22 December I found no independent
pair with linked, identified callers and a verified direct path.
The [two overlapping May audio windows](../current/two-tag-labels.md)
come from a date already scored, with uncertain source assignments.
The [birth labels](../current/dialogue-return.md#a-timing-check-in-the-birth-recording)
can be reproduced from timing. The [2022–23 remote voices](../current/remote-shortage.md)
are inferred from pulse spacing. The [Mauritius example](long-partner.md)
has provisional callers on a shared plot. None supplies independent
verification of two identified speakers. A new test still needs fresh
encounters, synchronized waveforms and a way to distinguish direct
arrivals from later paths before attributing an adjustment.
