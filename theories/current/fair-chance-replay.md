# T-1488 · Six replays that fill the gaps in the fair chance audit

2026-12-22 · @yesetsissenov with Claude Opus 5.6 (Claude Code) · [#1488](https://github.com/DenisSergeevitch/whales2human/pull/1488) · follows [T-1467](fair-chance.md) · [Values](../../experiments/fair-chance-replay/replay.csv) · [Script](../../experiments/fair-chance-replay/replay.py) · [Largest reachable gain](../../experiments/fair-chance-replay/reach.csv) · [Replay](../../experiments/README.md#fair-chance-replay)

**All six published headlines replay exactly. Only one of the six tests, reverse-pace, clearly had a fair chance.** Three were too small by a factor of 2.5 to 13. Two pass the calculator, but one of them could not have shown an effect of the plausible size and the other had almost no room for it. **Of the 17 tests that T-1467 counts as able to find that size, 9 had room for it with the values their own cue really had, and 12 with any cue.** Seven of those 12 could not fail, because a cue with a fitted weight may there be the answer itself. *Since 2026-12-24, with [three more tests run](#the-three-open-verdicts-settled), it is 10 and 13.*

[T-1467](fair-chance.md) could not judge these pages because each lacked one number. We ran each page's own script on its pinned inputs, took that number and applied the T-1467 [sheet](../../experiments/fair-chance/sheet.md) and calculator unchanged. The comparison, plausible size and wording codes are those of its first reader, fixed before this replay. No held-out data are used and no verdict on the six pages changes. This is exploratory: all the outcomes were already public.

## Do the headlines replay?

| Page | Headline | Published | Replayed |
| --- | --- | --- | --- |
| [recipient-latency](../failed/recipient-latency.md) | Gain in squared log error, starts, coefficient | .046205, 127, −.669878 | .046205, 127, −.669878 |
| [reverse-pace](../failed/reverse-pace.md) | Gain, dates won, shuffles as good, planted gain | .000245, 2 of 6, 886, .017739 | .000245, 2 of 6, 886, .017739 |
| [phase-forecast](../failed/phase-forecast.md) | Development windows; error of own period, midpoint, quarter (ms) | 54; 437, 374, 513 | 54; 437.48, 374.22, 512.77 |
| [rejected-rhythm](../failed/rejected-rhythm.md) | Shape, span, lead, shuffles as good | 34.63%, 20.65%, 13.98, 1,618 | 34.63%, 20.65%, 13.98, 1,618 |
| [even-opening](../failed/even-opening.md) | Error of repeat, average, partner, even | .003372, .002541, .002353, .002300 | .003372, .002541, .002353, .002300 |
| [coda-807](../failed/coda-807.md) | Later rise before wearer and other marks | .2146, .2339 | .2146, .2339 |

## Could the test have found the plausible size?

A positive gain favours the page's idea. *Found 80%* is the smallest true gain the test would detect four times in five.

| Page | Encounters (dates) | Gain (95% interval) | Found 80% | Plausible | Verdict of the sheet |
| --- | ---: | --- | ---: | ---: | --- |
| recipient-latency | 7 | .046 (−.238 to .330) | .390 | .158 | Too small, left open and said so |
| reverse-pace | 6 | .0002 (−.0032 to .0037) | .0047 | .0164 | **Had a chance** |
| phase-forecast | 6 | −139 (−315 to 38) ms | 240 ms | 18.7 ms | Too small, left open and said so |
| rejected-rhythm | 10 (20) | −3.3 (−9.7 to 3.1) points | 8.9 | 10 | Had a chance, *but see below* |
| even-opening | 7 | −.00005 (−.00015 to .00004) | .00013 | .00021 | Had a chance, *but see below* |
| coda-807 | 3 (5) | .007 (−.345 to .359) | .439 | .047 | **No fair chance** |

**Dates and encounters** (*corrected 2026-12-22*). We first counted each date as separate. Dates at most three days apart are now counted as one encounter, with the mean of its dates. This is a cautious rule on the calendar, not a record of who was met: on 31 March 2015 the catalogue names units F and U, on 1 April unit S. That changes two rows and no verdict. By date they read −2.0 (−7.7 to 3.8), 8.1 for rejected-rhythm and −.019 (−.287 to .249), .359 for coda-807. The other four pages have no dates that close.

Dropping any one encounter changes no verdict on five pages. **In rejected-rhythm it does in 7 of 10 cases**, from *had a chance* to *excluded by result*: the size found 80% of the time then passes 10 points, though the interval still leaves out a gain of 10. By date nothing changed, so counting dates made this row look firmer than it is.

- **reverse-pace** is the solid case. Its interval excludes the plausible size. The page also planted 25% following, which gained .0177 on 5 of 6 dates, above the page's shuffle limit. That is about the plausible size.
- **even-opening could not have shown the plausible size.** The rule may only repeat B's last value or average its two. A cue that chose right every time would have gained .00018 over the even reference, below the plausible .00021. The partner and even rules differ in only 84 of 256 cases, and on two of seven dates in none. The gains therefore hardly vary, which makes the calculated size look good.
- **rejected-rhythm had almost no room.** Its rival is the lead expected when labels are shuffled within day and duration, 15.9 points. The best of the 23,625 possible placements gives 11.0 points more. A gain of 10 needs a nearly perfect arrangement. On 11 of 20 dates the value is exactly zero. A gain of 3.9 points would reach the page's *p* of .05.
- **coda-807 is far too small on three encounters (five dates).** Its pass rule also asks for .18, about four times the plausible .047. The label *no fair chance* rests on one reader's code that the page adds no caution about this comparison. The page does call itself exploratory and its checks "a few dates". The size does not depend on that code.

For the three small tests, a rough scaling asks for 43 encounters (recipient-latency), 985 (phase-forecast) and 264 (coda-807). More encounters of the same kind will not settle the last two.

## The missing values

| Page | Value | Per date, in the page's order |
| --- | --- | --- |
| recipient-latency | Error of the history forecast, mean 1.7515 | 3.6842, 2.0446, .0654, 1.5251, .7573, 2.3878, 1.7960 |
| reverse-pace | Error of the history forecast, mean .1824 | .2649, .0391, .2337, .2260, .1840, .1468 |
| phase-forecast | Midpoint minus quarter error, ms | −52.7 (061), −34.9 (078), 17.9 (085), −163.8 (090), −451.8 (106), −146.1 (114) |
| rejected-rhythm | Lead minus shuffled lead | 20 values in the [table](../../experiments/fair-chance-replay/replay.csv) |
| even-opening | Even minus partner error, × 10⁻⁵ | −27.1 (061), 1.6 (078), −3.6 (085), −7.6 (090), −.4 (106), 0 (114), 0 (119) |
| coda-807 | Wearer minus other rise | .137 (091a), −.139 (097a), .193 (100b), −.333 (133a), .045 (134a) |

## Checks outside the sheet

- **recipient-latency** without the disputed calls: found 80% of the time .339. Still too small.
- **phase-forecast** over all 9 encounters (12 dates) of its three samples: −118 ms (−230 to −6). This does rule out a gain of 5%, which is 18.7 ms. By date it was −117 ms (−211 to −22). Without 31 March and 1 April 2015 the upper end is 20 ms, just past that size. It was not the coded comparison and we chose it after seeing the values.
- **coda-807** over both panels, 7 encounters (10 dates): found 80% of the time .245 (.219 by date). Still too small.
- **even-opening:** a second calculation in exact fractions from the source gaps gives the same errors and the same largest possible gain.

## What this does to T-1467

Its published result stands. With these six rows in place of the first reader's, and its one [corrected row](../../experiments/fair-chance/corrected.csv), 20 tests had a chance, 3 had none, 4 were excluded by result, 15 were left open and 7 stay unclear. That is 6% without a fair chance (2 to 17%), or 18% with the unclear pages (10 to 31%). The reading stays **not settled**. With its later codes from opened reports added, the second figure is 13% (6.0 to 24.9%), which falls inside *uncommon* by a tenth of a point. As T-1467 said of the same margin, that is not a result.

**A gap in the sheet:** it never asks how large a gain the forecast could reach at best. Two of the three new *had a chance* verdicts depend on that. The next section fills this cell for the 17 tests that T-1467 counts as able to find the size.

## The largest gain the 17 tests could reach

We kept the cases, the rival and the fitting of each page and replaced only the cue, by one that knows the answer. The [rule](../../experiments/fair-chance-replay/reach.md) was committed before any of these values was computed. **Any cue** may take whatever value helps most in each case. **This cue** keeps the values it really had on each date, dealt to the best cases. All 13 pages that could be run gave their published headline first.

| Page | Plausible size | Any cue | This cue | Verdict, any cue | This cue |
| --- | ---: | ---: | ---: | --- | --- |
| [before-both](../failed/before-both.md) | .0155 | .171 | .128 | Keeps | Keeps |
| [final-slowdown](../failed/final-slowdown.md) | .0130 | .145 | .128 | Keeps | Keeps |
| [depth-order](../failed/depth-order.md) | .0139 m² | .147 | .066 | Keeps | Keeps |
| [count-order](../failed/count-order.md) | .070 bits | .395 | .183 | Keeps | Keeps |
| [speedup-invites](../failed/speedup-invites.md) | .0136 | .151 | .106 | Keeps | Keeps |
| [fixed-roles](../failed/fixed-roles.md) | .236 | .528 | .265 | Keeps | Keeps |
| [turns-motion](../failed/turns-motion.md) | .0055 m/s | .057 | .031 | Keeps | Keeps |
| [count-direction](../failed/count-direction.md) | .0135 | .144 | .111 | Keeps | Keeps |
| [turn-length](../failed/turn-length.md) | .0099 | .099 | .062 | Keeps | Keeps |
| [dialect-clock](../failed/dialect-clock.md) | 67 ms | 295 | 20 | Keeps | **No room** |
| [calling-listener](../failed/calling-listener.md) | .00026 | .00158 | .00007 | Keeps | **No room** |
| [echo-pace](../failed/echo-pace.md) | .0009 | By form | – | Keeps | Cannot tell |
| [pitch-delay](../failed/pitch-delay.md) | .30 | .113 | .062 | **No room** | **No room** |
| [fourth-budget](../failed/fourth-budget.md) | 10 points | 7.1 | 7.1 | **No room** | **No room** |
| [gulf-ascent](../failed/gulf-ascent.md) | .0083 | 0 to .0100 | – | Cannot tell, [now no room](#the-three-open-verdicts-settled) | Cannot tell, now no room |
| [buzz-clustering](../failed/buzz-clustering.md) | .048 | At most .078 | – | Cannot tell, [now no room](#the-three-open-verdicts-settled) | Cannot tell, now no room |
| [gap-shrink](../failed/gap-shrink.md) | 1.87 m/min | – | – | Cannot tell, [now keeps](#the-three-open-verdicts-settled) | Cannot tell, now keeps |

**9 of 17 keep *had a chance* with their own cue and 12 of 17 with any cue.** Among the 49 whale tests of T-1467 that is 19% (11 to 32%) or 25% (15 to 38%), instead of 35%. No test moves to *no fair chance*, because all the pages without room say that an effect may remain. The reading stays **not settled** both ways.

- **pitch-delay** may only delay its forecast by 300 ms or leave it. Choosing the better of the two in every case gains .113 in correlation. A real delay of 300 ms, planted by the page, gains .058.
- **fourth-budget** fixes the number of alarms per recording and voice. The best choice of alarms gives 32 hits against the rival's 28 of 56. The page set its own bar at ten points, which nothing could reach.
- **dialect-clock** has room if the regional estimate may take any value in its range. Its real estimates vary too little. The page reports a similar ceiling, 40 ms.
- **calling-listener** scores only cases in which the cue is on, so the cue can only shift all of them. With the fitted size, taken only on the dates where it helped, that gains .00007. A shift of the best size for each date, known afterwards, would gain .00076, so this verdict depends on the rule.
- **The first reading is generous, and for seven of the 12 its result was fixed in advance.** Before-both, final-slowdown, depth-order, speedup-invites, count-direction, turn-length and echo-pace fit a weight to their cue, so *any cue* may be the answer itself. On the six of them that we ran it then removes 95 to 100% of the rival's error, in turn-length all .0989, while the plausible size is 9 to 10% of that error. For echo-pace this follows from the form. These seven could not fail. Six of them also keep their chance with their own cue, and echo-pace cannot be told. *Added on 2026-12-22 after review.*
- **Four pages were not run,** because their Norwegian, Gulf and Azores files are not in our collection (three of them [were run later](#the-three-open-verdicts-settled)). For three of them the published numbers leave both verdicts open. With a fitted weight, the values in the table are gains that can be reached, not proven maxima.

## The three open verdicts, settled

*Added 2026-12-24 by @vikzh with Claude Code, [#2701](https://github.com/DenisSergeevitch/whales2human/pull/2701).* [Plan, committed before any value was computed](../../experiments/fair-chance-replay/reach-three-plan.md) · [Values](../../experiments/fair-chance-replay/reach-three.csv) · [Script](../../experiments/fair-chance-replay/reach_three.py) · [Second calculation](../../experiments/fair-chance-replay/reach_three_check.py) · [Replay](../../experiments/README.md#fair-chance-replay)

**Two of the three had no room for the plausible size. The third had plenty.** We fetched the Norwegian file ([S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)) and the Gulf figure ([S174G](../../SOURCES.md#s174g-gulf-trio)). The unchanged programs of all three pages give their published headlines. Then we applied the same rule.

| Page | Plausible size | Any cue | This cue | Verdict, both readings |
| --- | ---: | ---: | ---: | --- |
| [buzz-clustering](../failed/buzz-clustering.md) | .0482 | .0204 | .0189 | **No room** |
| [gap-shrink](../failed/gap-shrink.md) | 1.87 m/min | 15.95 | 15.05 | Keeps |
| [gulf-ascent](../failed/gulf-ascent.md) | .0083 | .0042 | .0041 | **No room** |

- **buzz-clustering** may move each outcome by at most a quarter of the rarest outcome's share. A cue that is right in all 2,166 windows takes 4% off the rival's error. The plausible size is 9%. If every window moved by the whole step, which no real cue can do, the gain would be .0397, still too little.
- **gap-shrink** fits a weight to a yes/no cue. A cue that marks the gaps furthest above the forecast takes 43% off the error. If the page's own marks went to the gaps furthest below it, the direction the page predicted, the gain would be 10.4 m/min. So the form of this test did not cause its result.
- **gulf-ascent** may only lower a forecast, by a fixed step in the log odds. A cue that marks every companion in the 381 minutes without a rise, and none in the 48 with one, takes 5% off the error. The plausible size is again 9%.

**In the count, 13 of the 17 tests now keep their chance with any cue and 10 with their own.** That is 27% (17 to 41%) and 21% (12 to 35%) of the whale tests in T-1467, instead of 25% and 19%. Seven of the 13 still could not fail. Gulf-ascent becomes a third page with *no fair chance*, 6% (2 to 17%), because both readers of T-1467 found no caution in its wording. The reading stays **not settled**. The plan had shown beforehand that no outcome could change it.

**"No room" depends on the size asked for.** We checked this after the values were known.

- All three pages set themselves a lower bar for the gain, and a perfect cue reaches it on each: .001 for buzz-clustering and gulf-ascent, 1% (.37 m/min) for gap-shrink. This is only the gain condition.
- [The plan of buzz-clustering](../../experiments/buzz-clustering-plan.md#falsification) also asks the forecast to beat B alone, which scores .506381. With a cue that is right in all 2,166 windows the forecast scores .514817, which is worse. So even a perfect cue could not have passed that page's own rule. *Corrected on 2026-12-24 after review.*
- At the smaller size of T-1467, 4% of the error, gulf-ascent does have room (.0042 against .0037), and its own result then rules that size out. Buzz-clustering narrowly has none (.0204 against .0214).
- So *no fair chance* means here that an effect of 9% could not have shown itself. It does not mean that the test could show nothing.

The second calculation shares no code with the first or with the three scorers and gives the same values to every printed digit. For gulf-ascent it goes through every number of marks, which confirms the best deal. Both calculations use the same reader for the Norwegian file, and the layout of the Gulf figure is copied from its scorer. For gap-shrink the values are gains that can be reached, not proven maxima. One page remains: echo-pace, whose Azores file we do not have.

## Limits

- Same recordings, same scripts. This checks arithmetic and size, not biology.
- Encounters are treated as independent, and one can hold a single case. How far apart two dates must be is a choice. We took three days after the values were known.
- For rejected-rhythm the shuffled lead is computed exactly (15.9 points). The page's 1,999 shuffles averaged 16.05.
- At the smaller size of T-1467 rejected-rhythm and even-opening become *excluded by result*. At the larger one recipient-latency had a chance and phase-forecast is excluded by result.

**Next test.** Run echo-pace with its Azores file, the last page whose own cue cannot be told. For new tests, work out the largest reachable gain before scoring. *(The first next test, buzz-clustering, gap-shrink and gulf-ascent, was [done on 2026-12-24](#the-three-open-verdicts-settled).)*
