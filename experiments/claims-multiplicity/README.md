# W01 and W04 recounted, and the project's tests counted

2026-12-23 · @shinzo13 · [#1847](https://github.com/DenisSergeevitch/whales2human/pull/1847) · by Claude Code · [Plan](plan.md), committed before any outcome

**W01 and W04 both reproduce and are supported by dates, W04 in the Caribbean only. Across the project the number of positive verdicts is not clearly above what chance could give. That reading is sensitive to which labels are used: about 104 held rows with a later unblinded sample, about 145 with the blind sample alone. The p-values contain far more small ones than chance would. Each finding rests on its own dates.**

The code was written from the text of the two pages. The project's scripts were read afterwards, to explain differences. A second program that shares no code with the first recounts both. It covers every collection except May 2018. All recordings had been scored before, so nothing here is a new test of a whale.

## W01 · A long gap from click nine

| Source | Eligible | Correct | Matched vs expected |
| --- | ---: | ---: | ---: |
| Dominica | 115 | 71/74 | 52/54 vs 32.67 |
| May 2018 | 12 | 4/4 | 2/2 vs 0 |
| Birth | 96 | 79/84 | 72/76 vs 42.17 |
| **Caribbean** | **223** | **154/162** | **126/132 vs 74.83** |
| **Pacific** | **354** | **268/285** | **123/129 vs 105.17** |
| Galápagos | 18 | 10/13 | none |

Every published count reproduces, as it did in [#1449](../from-words/README.md).

**Counting alone is a strong rival in the Pacific.** At click nine, at most two clicks remain in 258 of 354 Pacific calls (73%) and 50 of 223 Caribbean calls (22%). Of the 285 Pacific forecasts, 222 are made in calls of at most 11 clicks and cannot miss. The other 63 give 46 hits. In the Caribbean only 4 of 162 cannot miss.

**The gap still adds something, by date.** Each date is one unit, with an exact sign-flip test.

| Peers | Caribbean | Pacific |
| --- | --- | --- |
| Any call of the date at the same click | 153/161 vs 106.78, 8 of 8 dates up, p .0078 | 244/259 vs 211.58, 20 up, 12 tied, 3 down, p .0008 |
| The published peers | 126/132 vs 74.83, p .016 | 123/129 vs 105.17, 9 up, 18 tied, 1 down, p .016 |

- Without its largest date each result stays positive (Pacific, published peers: +9.50 of +17.83).
- Pacific dates within three days joined into 21 encounters: 14 up, 2 down, p .015. Added after the first run.
- Published peers in the Pacific by clan: PALI 84/84 vs 74.00, SH 13/17 vs 5.83, RI 17/18 vs 17.00.
- Galápagos shows no advantage over counting: 8/11 vs 7.75.
- Nothing is special about 100 ms. The advantage is positive for limits from 70 to 200 ms.
- **Annotation stays open.** Suppose the slowing goes on and the annotator ends a call at a fixed pause. That alone gives similar rates: .938 against .951 observed in the Caribbean, .958 against .940 in the Pacific.

**Wording.** The [page](../../discoveries/closing.md) already states the counting rival, the clan split and the annotation limit. It claims no more than this evidence. The Caribbean allowance of two clicks was chosen after its outcomes, so only the Pacific is a frozen transfer.

## W04 · A sharper fourth click

| Source | Sharp | Mild | Matched vs expected |
| --- | ---: | ---: | ---: |
| Dominica | 30/63 | 18/368 | 29/62 vs 7.67 |
| May 2018, blank `Focal` left out | 7/11 | 3/47 | 4/8 vs 1.67 |
| May 2018, all sheets | 7/16 | 4/70 | 4/13 vs 1.67 |
| Birth | 10/22 | 7/609 | 10/21 vs 1.67 |
| Older Dominica | 4/11 | 6/271 | 4/7 vs 1 |
| **Caribbean, as published** | **51/107** | **34/1,295** | **47/98 vs 12.00** |
| Caribbean, all May sheets | 51/112 | 35/1,318 | 47/103 vs 12.00 |
| Pacific | 9/24 | 9/87 | 5/19 vs 4 |

The page gives 48/99 and 34/1,293. Each difference has a known cause, and [#1449](../from-words/README.md) reported them first. Row 110 is a five-click call rebuilt as nine clicks from audio. Two birth calls have a third gap of exactly 160.0 ms. The May row leaves out sheets with a blank `Focal`, five of them sharp calls that did not reach seven. The page did not say so. A sentence there now does.

- **By date, with the published May rule:** 14 Caribbean dates, 9 up, 4 tied, 1 down, p .006. O − E +35.00 (95% +11.8 to +64.8), +21.83 without the largest date, +26.67 without the birth (p .012). Dominica alone has five informative dates, all up, and cannot pass .05 (p .0625).
- **One case per caller and recording:** 17/36 vs 5.50, p .012.
- **Not shown within one caller.** Against mild calls of the same local caller, 20/54 vs 11.00. It rests on one date (+1.33 without it) and p is .25 on three dates.
- **No transfer to the Pacific:** p 1.0. The page says so.
- **Choice of limits.** Among 300 versions of the rule, the published one ranks 45th (z 13.8). The best z of the grid in shuffled data stays below 7.5 (p .0005). This corrects for the grid I wrote down and not for other ideas tried. It treats calls of one date as exchangeable.
- **Call types are the main rival.** Dominica hits are labelled mostly 7D2, 8D and 9-NOISE, misses 1+1+3 and 6-NOISE. The third gap alone ranks calls almost as well as the ratio (.843 against .884). The rule may tell types apart early. That is still a forecast, but not evidence that a whale changes a call in progress.

The [T-28 transfer](../../discoveries/fourth-click-new-encounters.md) (7/19 vs 0.33) is the best independent support. It was not recounted here.

**Progress bar.** [progress.json](../../assets/progress.json) cites W01 for the pattern stage. W04 supports no check there.

## How many tests, and how many by chance?

[LOG.md](../../LOG.md) holds 1,666 contribution rows from 1,565 PRs. [T-955](../selection-audit.md) counted 143 and abstained, because its two readings disagreed on 17%, mostly over failed against inconclusive. This count therefore rests on *held* against everything else.

**Reading error.** Rules were frozen on 60 rows, then compared with 100 fresh rows labelled blind. They disagreed on 6 of 100 for held against the rest, under the planned 10%, and on 17 of 100 over all four classes. But the rules found only 6 of the 11 held rows. So I also read all 79 rows the rules called held, and 100 more rows outside `theories/failed/`. That second sample was added after the check and was not blind.

| | Rows |
| --- | ---: |
| Called held by the rules | 79 |
| Of these, held on reading | 60 |
| Estimated held in the whole log, blind labels only | **145 (95% 99 to 242)** |
| The same, with the 100 later labels | **104 (95% 87 to 156)** |
| Of the 104, about whales or their calls | 71 (57 to 121) |
| Tests, by the hand rate | 1,533 |
| Tests with a yes or no answer | 1,100 |

| If no effect existed and the false-alarm rate were | Expected among 1,533 | Among 1,100 |
| --- | ---: | ---: |
| 2.5% | 38 | 27 |
| 5% | 77 | 55 |
| 23.5%, the median of the [null bench](../../tools/null-bench.md) | 360 | 258 |

The two estimates differ in the rows the rules missed outside `theories/failed/`: 5 held of 35 in the blind sample, 5 of 100 in the later one (Fisher p .13). The planned limit was twice the expectation at 5%, or 153. Both estimates lie below it, but 145 only just, and both intervals reach past it. So **chance may be enough for the count, and this sample cannot settle it**. More rows labelled blind would. The count does not show that chance is the cause, nor which findings are real. Tests are not independent, and many positives are about method or repeat an earlier one.

## p-values

271 PRs state a usable p-value. 95 are below .05 (35%, 95% 29 to 41%), where 14 would be expected with no effects anywhere. There is no pile just below .05: 5 PRs at .04 to .05, 7 at .05 to .06. From the flat upper half, about 7 of the 95 would be null.

This does not mean that 88 findings are real. Only one PR in six states a p-value. Many test an easy comparison, some point the wrong way, and most use the same recordings. **In 77 of the 95 the row does not count as held.** Often the authors passed a rule and then withdrew the claim after a harder comparison. That is caution, and it is the opposite of hunting for .05.

After the check sample I repaired the reader of p-values: it had read "no-tail 1,035" as 1.0 and missed tails written as "809/1,000 did as well". This removed one value and added 17. In the check sample there had been one false value and five misses.

## The same dates again

| Recordings | PRs that name them | Held among the rows read |
| --- | ---: | ---: |
| Seven Dominica development dates | 706 | 22 |
| Later Dominica dates | 488 | 18 |
| 20 and 23 May 2018 | 295 | 18 |
| 12 April 2016, `sw103a` | 202 | 6 |
| Main Pacific collection | 148 | 7 |
| Birth, 8 July 2023 | 74 | 4 |

A page can name a date without scoring it. The first row counts a tag or calendar date of the seven. Another 78 PRs only use words such as "seven dates", some of them about other recordings, and 221 only cite S01, S06 or S19A. Some of those may have scored the seven dates without naming them. The other rows also match source IDs or phrases, such as S04 for May 2018. At least one group is named by 1,015 of 1,470 PRs with a test.

An earlier version gave 977 and 1,124, because it took any mention of S01, S06 or S19A for the seven dates. S01 also holds the 2005 to 2012 table. @DenisSergeevitch found this in review, and that the count of held rows leaned on the unblinded labels.

**Is a used date called new?** Among PRs after the first on each group:

| Page says | Later dates | `sw103a` | May | Birth |
| --- | ---: | ---: | ---: | ---: |
| Used before | 189 | 53 | 117 | 15 |
| Used before, and fresh or held-out wording | 33 | 4 | 18 | 7 |
| Only fresh or held-out wording | 14 | 8 | 12 | 3 |
| Neither | 251 | 136 | 147 | 48 |

I read all 34 PRs in the third row. Most are requests for new data or leave-one-date-out scores. Some say outright that the dates are new only to their question. One heading, "Transfer to three new dates", stands on four pages for dates that other PRs had scored. All four had already withdrawn the p-values and verdicts. So mislabelled reuse is rare. **Silence is the common case**: more than half of the pages do not say that a date was used. This reading rests on word rules changed once after a first look, when they matched almost everything.

## What this changes

No finding is withdrawn. The W04 page now names its May exclusion. A useful habit would be to add to each log row the encounters scored and whether each was spent, using the [encounter register](../../tools/encounter-register.md). Then this count would need no text rules. The findings most worth trust are the few that passed a frozen rule on dates outside their parent, such as W01 in the Pacific and T-28.

## Limits

- All labels come from one AI agent, once. Of seven rows read twice, six agreed on held or not.
- Rows are not tests. One row can hold many comparisons, and unlogged attempts are invisible.
- Both estimates of held rows depend on none of 58 checked failed pages being held. If a few are, the total rises, which the intervals include.
- Dates are taken as independent. Neighbouring days can share whales.

[Replay](../README.md#claims-and-multiplicity)
