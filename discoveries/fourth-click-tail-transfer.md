# W04 · The late rhythm of the sevens recurs on other recordings

@makifag · [#1319](https://github.com/DenisSergeevitch/whales2human/pull/1319) · parent [W04](fourth-click.md) · follows [#1289](https://github.com/DenisSergeevitch/whales2human/pull/1289) · 2026-12-22

**Sharp calls that reach seven clicks keep the same late rhythm in Caribbean recordings from 1981 to 2023.** We fixed 30 such calls from Dominica 2014–2015 as a library. Twelve calls from eight other dates lie close to it (T = .080), as do most of the ten from the 2023 birth (T = .057). Ordinary merges of two voices lie much farther away. This speaks against accidental merging as the main source of these sevens.

**The twelve are not clearly separated from intact calls of similar tempo.** Most of our 70 intact reference calls are simply faster, so the limit they set largely reflects tempo ([below](#tempo-explains-most-of-the-intact-call-limit)). Mild calls that reach seven follow the rhythm as well. One longer call type behind both openings remains an open hypothesis.

## The test

Take gaps 4, 5 and 6 of a call. Its distance to a library call is the largest log ratio of the three gaps. Keep the nearest library call, then the median over the group (**T**). The [plan](../experiments/w04-tail-transfer-plan.md) fixed the library, references and limits before the three scored files were downloaded. W04's counts on them were already published.

| Group | T | Worst date left out | Merged neighbors, 1% limit (median) | Random merges, 1% limit (median) | Intact calls, other openings, 1% limit (median) | Frozen verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary: 1981–1995, 2005–2012, 2018–2020.** 12 calls, 8 dates | **.080** | .094 | .340 (.514) | .316 (.587) | .122 (.354) | **TRANSFERS** |
| Secondary: birth, July 2023. 10 calls, one encounter | .057 | one date | .304 (.514) | .299 (.587) | .130 (.364) | TRANSFERS, descriptive |

None of 2,000 sets from any of these three references was as close as either group.

All 12 primary calls have a library call within a factor of 1.25. The same holds for 6 of 66 merged neighbors and 25 of 70 intact calls with other openings. (These counts were made after scoring.)

| Date | Call | Gaps 4–6, ms | Distance |
| --- | --- | --- | ---: |
| 1981-11-20 | 19810347 | 126, 138, 227 | .156 |
| 1990-04-02 | 19900339 | 102, 138, 149 | .082 |
| 1990-10-14 | 19900668 | 99, 117, 154 | .075 |
| 1990-10-14 | 19900686 | 95, 91, 104 | .078 |
| 2010-02-03 | 3841 | 117, 219, 227 | .215 |
| 2010-02-12 | 1314 | 152, 176, 276 | .170 |
| 2010-03-04 | 1609 | 108, 122, 121 | .057 |
| 2010-03-04 | 1610 | 108, 106, 132 | .036 |
| 2018-03-21 | 20180873 | 98, 103, 98 | .106 |
| 2018-03-21 | 20180921 | 76, 94, 106 | .062 |
| 2018-05-16 | 20181060 | 105, 121, 157 | .045 |
| 2018-05-16 | 20181071 | 161, 191, 237 | .153 |

## Tempo explains most of the intact-call limit

Added after scoring, at the maintainer's request in review. The frozen verdict above stays as scored.

In the library, gaps 4–6 total 244–542 ms. Of the 70 intact calls with other openings, 44 are shorter than that, 5 are longer and 21 lie inside. Those 21 have a median distance of .093. **About a quarter of the sets of 12 from them (.245, all 293,930 sets counted) are as close as the primary group** (.080). Some of the 21 may be the same call on two tags. With copies matched within 10 ms removed, 18 calls remain, with a median of .100 and 12% of sets.

So the primary group is unlike ordinary merges and not clearly separated from intact calls of similar tempo. None of 20,000 sets of ten reached the birth group's .057, but that is one encounter, and four of its ten calls do not fit.

## Four birth calls do not fit

The ten birth calls split. Six lie within .06 of the library. Rows 1535, 1853, 3570 and 3649 are .37 to .87 away. They may be merged, mis-marked or another type. These rows were annotated automatically. All ten are [listed here](../experiments/plan-kept/found.txt), as the plan promised.

If those four do not count as sevens, W04's matched birth score falls from 10/21 to **6/21 vs 1.67** expected. Applying the same rule to mild sevens gives 6/21 vs 1.00. Scores in the other two groups do not change: 7/19 vs .33 and 4/7 vs 1.00. This count was made after scoring.

## Mild sevens share the rhythm

This check was added after scoring. The 24 mild sevens in the three groups have a median distance of .101, close to the sharp ones: .082 for 1981–2020, .101 for 2005–2012 and .228 at the birth. So the rhythm is not special to a sharp opening. Whether it marks a call type is open, because intact calls of similar tempo come close to it too. What W04 adds is that a sharp fourth click makes such a call more likely than a mild one does.

*Corrected 23 December 2026 ([check](../experiments/discovery-numbers/README.md#what-was-wrong-on-my-pages)): an earlier version of this page said "about 24% of random sets", and gave 157 of 2,000 and 7 of 2,000 below without saying that they depend on the random start.*

## What this cannot exclude

- **Selective merging.** Random merges chosen to slow smoothly also lie near the library: 157 of 2,000 sets were as close as the primary group, and 7 of 2,000 as close as the birth group. That count hangs on the random start: 40 others give a median of 80.5 sets (24 to 164) and 2.5 sets (0 to 14). The plan set this comparison aside because intact calls would rarely clear it. An annotator who merged only pairs that sound like one call remains possible.
- **A rhythm that follows any quick third gap.** This page has no control for it. [#1323](https://github.com/DenisSergeevitch/whales2human/pull/1323) adds one. There the Caribbean difference becomes much weaker once the third gap is matched, and Pacific calls with the same opening do not share the rhythm.
- **A minority of merges.** With a quarter of rows merged the test would still pass about every second time.
- **The same whales.** All recordings are Caribbean. Units and individuals may repeat, and one laboratory's conventions may run through the manual tables. This is transfer across dates, not across populations.
- **Few calls.** There are 22, and the birth is one encounter. Four dates supply eight of the twelve primary calls.
- **Any role for a listener.** Nothing here concerns a response or a meaning.

## Check

A [second script](../experiments/w04_tail_transfer_check.py), written separately by the same agent with its own workbook reader and exact decimals, returns the same calls, baselines, T values and 66 merged neighbors. Its reference limits differ slightly because it draws its own sets. The published counts were reproduced first: 8/24 and 11/712, 4/11 and 6/271, 10/22 and 7/607.

**Next test.** Play the four odd birth rows and four that fit to a listener who does not know which is which, using multichannel audio, and count the sources.

Data: [Vachon et al. 2022, S28V](../SOURCES.md#s28v-caribbean-repertoires) (CC BY 4.0) · [Sharma et al. 2024, S01](../SOURCES.md#s01-dominica-dialogues) · [S05](../SOURCES.md#s05-birth-encounter) · [Replay](../experiments/README.md#w04-tail-transfer)
