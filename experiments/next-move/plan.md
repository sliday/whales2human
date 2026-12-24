# Plan: can a companion's movement, or its codas, forecast a whale's next move in another sea?

Written on 2026-12-22 before any score on Dominica or on the April whales. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** The project asks whether one whale predicts another's next move beyond that whale's own earlier movement. Our earlier pages counted coincidences (T-1546, T-1565). A forecast is stricter: it may use only what is known at that second, it must beat the whale's own record, and it has to work on whales it was not fitted to.

**Two moves.** *Leave*: a whale between two dives below 200 m starts the next one, crossing 10 m. *Turn*: a whale at depth leaves the bottom, the last second deeper than 80% of the greatest depth of that dive. A forecast every 10 seconds.

**Own forecast.** Logistic hazard from the time in the present state, the lengths of the whale's last and earlier states, its depth and its vertical speed now. Fitted on ten whales of the Gulf of California.

**The companion's cue.** It went under 10 m within the last two minutes and is on its way down.

**Data.** Training: Irvine et al. 2019, Movebank, CC0, four close whales, 27 March 21:50 to 30 March 2007 00:00 UTC. Test: S06 (Jacobs et al., CC BY 4.0), 13 tags, six dates, clocks of T-1229 and T-1452. Codas: S19A, link only, starts from all tags of a date. Hashes in `inputs.sha256`.

## What training gave

| Move | Chance if the companion just went under | Bits per event | On slid records | p |
| --- | ---: | ---: | ---: | ---: |
| Leave | x1.64 | .011 | .002 | .02 |
| Turn | x0.65 | .003 | .002 | .22 |

**The cue was chosen on the training whales.** We tried a model with five states of the companion (leave .013 against .011, p .34, turn p .86) and nine single descriptions for each move. "Under within two minutes" and "within five" were the only ones below p .05, for leaving only. So p .02 above is no evidence. For the turn there is no movement cue to carry over, and none is tested.
Everything is frozen in `model.json`. Only the general level of the hazard is refitted, on the other dates.

## Tests

1. **Dominica, leave, movement (decides).** Bits per event the frozen cue adds to the own forecast, all pairs and dates pooled. Chance: each whale's record slides, 5 to 40 minutes between any two, 1,999 times. "Transferred" if the gain is above zero and one-sided p ≤ .05.
2. **Dominica, sound.** Does a coda begun in the last minute on any tag of the date add to own movement and the companion's movement? Its weight is learned on the other five dates and scored on the date left out. Chance: the codas slide 5 to 40 minutes against both depth records, 999 times. For leave and for turn, "sound adds" if the gain is above zero and p ≤ .025 each.
3. **The frozen cue on whales kilometres apart** (four whales tagged 2 April) **and over 20 km apart** (4405963 against them), from hour 3. If the cue comes from close company, it should add nothing over 20 km. No decision hangs on this.

## Power (`--plan`)

| Test | x1 | x1.64 | x2 | x2.5 | x4 | x8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1, movement | 5% | 16% | | 31% | 55% | 85% |
| 2, sound, leave | 2% | | 10% | | 39% | |
| 2, sound, turn | 1% | | 14% | | 63% | |
| 3, kilometres | 6% | 58% | | 100% | | |
| 3, over 20 km | 8% | 56% | | 98% | | |

**Dominica can only show strong effects.** 60 departures and 76 turns. A miss there will not mean that there is no effect. The first version of test 1 averaged small pairs and found x4 in 35%, so we pooled events before freezing.

**Also planned.** Leave: one date out at a time, a two-minute cue against one and five minutes, the own forecast refitted on Dominica, slides of 5 to 20 minutes, first three hours after tagging left out. Forecast in plain words: how often a whale leaves within two minutes of the cue against without it. A recount with separate code.

**Seen before writing this.** On the same Dominica dates we know that companions leave within a minute of each other more than by chance (T-1384, T-1546), often within 10 seconds. A forecast cannot use departures within the same 10 seconds, so a yes is likely but not certain. On codas there: none in the last minute before ten joint departures (T-1405), so a yes for codas before leaving is unlikely. T-1174 found no gain from a heard coda in forecasting the wearer's arrival at the surface, on eight dates with other methods. On the April whales only that they were not up together more than by chance in the first 16 hours.

**Limits known now.** Reused dates. A tag at the surface lists few calls (T-1487), so codas near a departure are undercounted. The turn is defined with the greatest depth of the whole dive, known only afterwards, though no forecast uses it. A cue that forecasts is not yet a signal: both whales may answer the same thing.

**Note of 22 December 2026, after the review of #1577.** The program prints 60 departures. There are 61: the count kept only the last companion of `sw15_078a`. Plan, model, scorer and scores are unchanged.
