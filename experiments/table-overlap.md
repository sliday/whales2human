# Which coda tables hold the same codas?

**The IDcall table ([S19](../SOURCES.md#s19-idcall-watkins-and-balearic-codas)) adds no coda of five or more clicks to the other tables here, and nearly all of [S01](../SOURCES.md#s01-dominica-dialogues) is also in [S28V](../SOURCES.md#s28v-caribbean-repertoires).** Agreement between such tables repeats a measurement. It does not confirm it.

T-1662 · [#1662](https://github.com/DenisSergeevitch/whales2human/pull/1662) · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · 2026-12-22 · [program](table_overlap.py) · [output](table-overlap.txt) · [how to repeat](README.md#table-overlap)

## How a coda is recognized

Two rows are the same coda if they have the same date, the same number of clicks (five or more) and every gap equal within 1.01 ms, one step of the coarsest rounding. Each row is used once. For chance, the second table's dates are moved by 1 to 10 of its own dates.

Chance gives at most 9 matches where the tables give thousands. In S01 and S19A, which both print a coda number, 3,372 of 3,374 matched rows carry the same one. Some rows have several equal partners, so that count depends on which is paired. Joined by number instead, all 3,374 have the same date, clicks and gaps.

## Overlap

Codas of five or more clicks with all gaps present. Pairs left out share none.

| A | B | Dates in both | Same codas | By chance | Share of A | Share of B |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S01 history (`DominicaCodas.csv`) | S01 dialogues | 13 | 3,287 | 0.7 | 42% | 94% |
| S01 history | S19A | 14 | 3,374 | 0.7 | 43% | 95% |
| S01 history | S28V | 69 | 7,455 | 1.8 | **96%** | 45% |
| S01 history | S19 | 90 | 7,625 | 2.2 | **98%** | 32% |
| S01 dialogues | S19A | 13 | 3,405 | 0.7 | **97%** | **96%** |
| S01 dialogues | S28V | 13 | 3,307 | 0.6 | **95%** | 20% |
| S01 dialogues | S19 | 13 | 3,267 | 0.6 | 93% | 14% |
| S19A | S28V | 14 | 3,396 | 0.6 | **96%** | 21% |
| S19A | S19 | 14 | 3,340 | 0.6 | 94% | 14% |
| S28V | S19 | 103 | 10,490 | 1.8 | 64% | 44% |
| S02 | S19 | 159 | 12,910 | 8.6 | 77% | 54% |
| S19 | S782M | 13 | 136 | 0.0 | 1% | 10% |

- **S19 is a union.** Take out the codas found in S01, S28V, S02 and S782M, and none of its 23,793 is left. Its Balearic rows of three and four clicks (202 and 1,411) are all in S782M too.
- **The older "Watkins" codas overlap, but are not one set.** [Watkins pace](../discoveries/watkins-pace.md) scored only the `CAR` rows of S19 up to 1995: 1,485 codas on 14 dates. All 1,485 are in S28V, which has 1,973 codas for those years. The other 488 are 312 `AtPAN` codas (one date in 1993), 102 `GOM` codas (one date in 1992) and 74 without a match in S19. On the 14 dates S28V has 1,513 codas, so 28 of the 74 are there.
- **The rest of the dialogue tables is mostly not new either.** `DominicaCodas.csv` stops at nine gaps, so it cannot hold calls of eleven or more clicks.
- Counts by year are in the [output](table-overlap.txt).

**What stays separate.** S28V outside 2005–2016 shares no coda with S01 on any date (8,661 codas). S02 shares none with S01, S28V or S782M. The dialogues do not contain sw103a (12 April 2016), but `DominicaCodas.csv` and S28V do.

**Already known.** Several pages say that S01 overlaps S19A, S28V or part of S19, and most tests on S28V leave out the S01 dates. New here are the counts for every pair, and that S19 is a union.

## Pages this touches

No result was recounted. We searched the pages for tables that overlap and read the likely cases, so this list can miss some. Links in counts other Markdown files that name the page.

| Page | Links in | What overlaps | Does the page say so? |
| --- | ---: | --- | --- |
| [W04 on new encounters](../discoveries/fourth-click-new-encounters.md) and [Watkins pace](../discoveries/watkins-pace.md) | 9, 8 | All 1,485 codas that Watkins pace scored are among the 1,973 of 1981–1995 in S28V, from which W04 took its older cases. They ask different questions, so neither confirms the other | In part. Watkins pace already said that the sources of [#28](https://github.com/DenisSergeevitch/whales2human/pull/28), the W04 page, "may share underlying recording families" with its rows. This count confirms it |
| [Click avoidance](../theories/current/click-avoidance.md) | 7 | "Independent check" of [#22](https://github.com/DenisSergeevitch/whales2human/pull/22): S19A against S01, seven shared dates | Yes, further down |
| [Longer codas off three islands](../theories/current/longer-faster-caribbean.md), ours | 7 | Nothing with S01, as planned. Its 1981–1995 rows include the 1,485 codas of Watkins pace, already read for other questions | Added here |
| [Balearic pace](../discoveries/balearic-pace.md) and the pages on S782M | 6 | All Balearic codas of S19 are in S782M | No |
| [Width library](../theories/current/width-library.md) | 5 | The library (S01 history) held 933 of 980 test cases (S19A) | Yes, corrected there |
| [Same W01 endings](https://github.com/DenisSergeevitch/whales2human/pull/1187) | – | 51 of 51 targets of the retagged check are S01 codas | Yes |

**Our own series** ([T-240](../theories/failed/final-slowdown.md), [T-250](../theories/failed/change-following.md) to [T-274](../theories/failed/long-coda-long-pause.md)): development, later and transfer dates share no coda. But every date except the two of May 2018 is in `DominicaCodas.csv` and S28V, so no Caribbean table for 2014–2016 can confirm these pages.

## Rule for a split

Split by date across tables, not by table. Before calling a second table independent, remove every date the first one holds.

## Limits

- A coda whose clicks were marked again by hand would not match within 1 ms. The counts are therefore a lower bound for shared recordings.
- Three- and four-click codas were compared only for the Balearic rows.
- Different codas can still come from the same whales.

[Follow-up to #1662](unit-split-annotations/README.md) compares unseen-unit exclusions on the matched Dominica recordings under alternate unit annotations.
