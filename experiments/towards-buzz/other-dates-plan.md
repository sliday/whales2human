# Second plan: the same score on three dates it has not seen

Owner @kateryna-che. Agent: Claude through Claude Code. 23 December 2026. Committed before the score on these dates. Parent: [the first plan](plan.md).

The [first test](../../theories/failed/towards-buzz.md) did not pass (+1.26 m, p .12) but leaned toward the buzz, most of all without its Norwegian date (+2.15 m, p .040).
A lean chosen after the look needs other dates. This repeats the whole rule, unchanged, on them.

**A correction to the first plan.** It said its four dates were all near dates with buzzes in the lists and known clocks. That was wrong. The clocks of the dates below can be recovered, as shown here.

## What changes

Only the dates. The program imports the scorer committed with the first plan. Buzz, hunt, moments, cases, the listener's own forecast, score, chance and the minute before are as in [plan.md](plan.md).
A list without any buzz gives no cases as sender, and its whale can still be a listener.

## Clocks

The click table counts seconds from the start of each tag. The minute tables of [S148M](../../SOURCES.md#s148m-norwegian-minute-records) (2005) and
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (2019) give UTC and the depth at the start of each minute. The second 0 of a tag is put where the depths at clicks fit those depths best:
least median absolute difference over minutes with a click within 5 s, at least 50 of them, in steps of 5 s within 2.5 hours of the first minute (every third minute), then of 0.1 s within 8 s.
On sw19_241a/b, whose clocks were known, this gives the known values plus 0.2 s.

| Tag | Second 0, UTC | Median difference | Minutes |
| --- | ---: | ---: | ---: |
| sw05_199a | 1121684746.4 | 0.02 m | 65 |
| sw05_199b | 1121690594.4 | 0.02 m | 224 |
| sw05_199c | 1121698627.9 | **8.02 m** | 260 |
| sw19_255b | 1568272302.4 | 0.01 m | 632 |
| sw19_255c | 1568275394.4 | 0.02 m | 429 |
| sw19_259a | 1568625922.4 | 0.01 m | 251 |
| sw19_259b | 1568629726.4 | 0.01 m | 862 |

The depths of 199c differ between the tables by about 8 m all along, with no better shift hour by hour, so its clock is good to several seconds only. It is a sender alone and gives 34 buzzes.

## Data

484 buzzes: 2005-07-18 (199c buzzes, 199b moves) 34, 2019-09-12 (255b and c) 239, 2019-09-16 (259a and b) 211. All in baseline minutes without sonar.

Left out: sw19_248a/b, two tags on [one whale](../../theories/failed/two-tags.md). sw19_253b/c, records that do not overlap. sw17_182a/b and 186a/b, [too far apart](../../theories/failed/norway-pair-separation.md).
sw03_249a/b/c and pm13_061a/b, no clock.

**How near?** Unknown for these minutes. 255b and c were tagged 6.4 km apart and were at least 5.3 km apart later that day, during sonar. 259a and b were tagged 4.8 km apart. 199a and b were once seen together, for 199c nothing is known.
Buzzes may well not carry that far, so a "no" here speaks less against a response than one from a close pair.

## Decision

1. p ≤ .05 on these dates alone, one-sided, toward. 2. Above chance without any one date. 3. The minute after beats the minute before, p ≤ .05.

All three: the lean has repeated on dates not used to choose it, and the page moves to current theories as a lead. Otherwise the form is retired with the lean named as not repeated.
Reported, never deciding: each date and direction, the variants of the first plan, and all seven dates together.

## What this can see

The mean score spreads by 1.25 m over random steps. A pull of 2.1 m, the size of the lean, would be found in half of all worlds and one of 3.1 m in 80%.

## Already seen

Counts, clocks and the spread. The same minutes were scored by the minute in [#347](../../theories/failed/buzz-turnback.md), [#1038](../../theories/failed/buzz-time-direction.md), [T-1088](../../theories/failed/buzz-depth-pull.md) and
[#1655](https://github.com/DenisSergeevitch/whales2human/pull/1655), without a pull. Not this score. So it is not a confirmation on new recordings.
