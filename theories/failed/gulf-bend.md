# T-1967 · Two seconds reverse the Gulf depth prediction

**Retire the claim that the sign survives clock uncertainty.** At the difference between published tag-on times, the depth trace on B bent more after rising click counts on A. Two seconds earlier it bent less. Neither alignment establishes a response. This is one exploratory comparison on 27 August 2002, Gulf of Mexico, with zero verified listener opportunities.

[Ward et al., Table 1](../../SOURCES.md#s180c-gulf-clocks) give 10:40 and 17:38 (GM geography inconsistent between note and methods). [SWSS Table 3.2.2](../../SOURCES.md#s174g-gulf-trio) supports the date and IDs, with 12 complete deep dives on sw02_239a and only one on b. [Johnson, Miller and Tyack](../../SOURCES.md#s344j-simultaneous-tags) report simultaneous tagging as discussed in [#1196](../current/coda-1196.md). This narrows [#1393's missing-start problem](coda-1393.md) conditionally. Tag-on times do not date the first sample. Even the last A mark exceeds nominal on-animal duration by 44 s if both origins coincide. [E2](../../experiments/thirty/scores/e2.txt) found a provisional 25,068.33 s match but failed its clock screen. The [archive screen](../../experiments/gulf-bend-archive.md) found no qualifying new pair. The nominal offset comes from the published times. We picked the two-second counterexample after scoring.

## What changed

At each 20 s tick on B, compare A's count in the last five seconds with the preceding five. A rise predicts a larger **bend** over the next ten seconds, the absolute difference between two five-second depth changes. A steady descent gives zero even at high speed. Match B ticks nearby in time, depth, displacement and own count, then compare rising against flat or falling A counts. Subtract the same contrast in the preceding ten seconds to control for persistence. The [frozen plan](../../experiments/gulf-bend-plan.md) specifies all gates.

| Seconds added to B | Pairs | Adjusted wins | Future contrast | Prior contrast | Adjusted | Drop any one |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 25,080 | 10 | 7 | +0.152 m | −0.236 m | +0.388 m | +0.276 to +0.541 |
| 25,078 | 11 | 5 | −0.292 m | +0.072 m | −0.363 m | −0.543 to −0.172 |

Only three pairs occur in both rows. At 25,080 s, 12 pairs lacked qualifying A counts, 18 agreed in class and three lost follow-up (two rising, one other). At 25,078 s those counts were 15, 16 and one rising. The reduction in prior bend for the nominal rising class accounts for much of the adjusted advantage. Regression toward typical movement could do that.

| Integer scenarios | Supported | Positive adjusted | Positive future | Both positive | Adjusted range (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| −2,670 through 43,712 | 11,787 | 5,937 | 5,957 | 4,193 | −0.954 to +1.083 |
| Nonnegative, B span contained | 10,460 | 5,280 | 5,282 | 3,711 | −0.954 to +1.083 |
| 25,080 ±60 | 93 | 42 | 43 | 32 | −0.579 to +0.603 |

Of 46,383 placements, 34,593 had fewer than ten pairs and three more spanned under 600 s. Within the minute band 28 of 121 fell short on count. Supported clocks had 10–22 pairs, no mean ties, raw contrasts −0.746 to +0.808 m and prior contrasts −0.815 to +0.817 m. In the band 27 remained adjusted positive and 30 negative under every single deletion. Offsets preserve both series but scramble their alignment. These counts carry no probability weights. Many remote offsets are implausible given Ward. Drift and processing delays remain unresolved.

**Can changing coverage explain every reversal?** Of 11,786 distinct retained pair sets, just one repeated. The same 12 pairs gave −0.209 m at 136 s and +0.242 m at 18,304 s. At B ticks 840 and 860 the A counts went 5→10 and 11→10 on the first clock, 12→11 and 4→11 on the second. Reversing the labels changed their contribution from −0.863 to +0.863 m. This checks the arithmetic over the broad grid only. It cannot isolate coverage in the minute band.

## Timing between seconds

As a post hoc sensitivity check, split the 120 s band wherever an A mark crosses any matched tick’s bin edge. For mark m and tick t these offsets are m−t, m−t+5 and m−t+10. Counts are constant within each open interval. Score its midpoint and sum widths, giving isolated boundaries zero weight. Across 36,187 intervals, both means were positive for 33.434 s, only the adjusted mean was positive for 14.271 s, the adjusted mean was nonpositive for 45.873 s and support failed for 26.422 s. These widths describe the grid’s sensitivity only. We have no distribution for the true clock error.

## Reproduction and limits

Independent replay after scoring caught a cache boundary error. The first run stopped computing cues at the last A mark rounded up. A later bin can still contain three marks, so we now evaluate through five seconds past that mark under the frozen count rule. The original run (`--clip-cues`) supported 11,785 offsets with 5,936 adjusted and 4,192 joint positives. Neither the nested nor the minute results changed.

Use Tiago A. Marques's [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and original SWSS teams' lists. Follow the [commands](../../experiments/README.md#gulf-bend). From 55,641 and 3,946 rows remove 46 duplicate A times and one terminal A depth NA (parser stopped before scores, dated clarification in plan). Keeping that timestamp gives 5,937 adjusted positives and 4,193 joint positives with unchanged support and minute results. B had 101 ticks, 87 histories, 43 matches and one unmatched tick. Six histories lacked follow-up. Prefix checks preserved history depths and cue classes on witness clocks. A second implementation using integer bins and direct depth searches recovered 43 pairs, both fixed-set contrasts and 42 positive versus 51 negative in the band.

All views including [#1601](coda-1601.md) are one spent encounter. Removing it leaves none. Depth sampled at detections can change apparent curvature with mark timing alone. Neither matching nor offsets remove prey conditions, A's movement or shared detection artifacts. No continuous pressure, raw sample clock, attachment audit, competing peaks, echo or same-source screen, or propagation bounds support arrival order here. Missing marks do not imply silence. Test again on independent multi-dive pairs with continuous pressure and audio, measured clock drift, independently attributed clicks and direct arrivals at B before movement begins.
