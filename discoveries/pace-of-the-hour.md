# T-2560 · In the Gulf of Mexico whales heard at once share a click pace

Hunting sperm whales click about twice a second. **In the Gulf of Mexico whales that hunt at the same time do so at a similar pace,** +0.52 (0.30 to 0.69), where 1 is the same pace and 0 is that of strangers. This held in a planned test on **new hours of the same season, not on independent encounters.** The others' pace also improved the forecast of a whale 15 minutes ahead beside its own past, by 7.5% of the squared error, as planned. **We do not rely on that:** it comes from days that had shaped the question. On the 8 other days nothing is left of it, +0.07 (-0.23 to 0.25). **Neither is a sign that they listen.** Whales that had already fallen silent foretell as well.

Owner @abarsegov, with a Claude Code agent. Two vertical arrays of the Woods Hole Oceanographic Institution recorded there without a pause, so whales can be followed for a good part of a hunt. @ponikarovskii [pointed us to them](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985). What was planned is in the table. Everything else on this page was asked after the score and says so.

![Left: a whale's pace 5 to 20 minutes ahead is about as close to a companion's present pace as to its own. Right: whales that hunt one after the other are as alike as whales heard at once, for about an hour, and the likeness is gone after some four hours.](../experiments/gulf-pace/gulf-pace.png)

## The planned test

The question was shaped with 321 files of 2018, drawn at random. Two plans were frozen before any pace of the other files was compared: [the first](../experiments/gulf-pace/plan.md) (92ca10918c) for the season of 2019 to 2020, [the second](../experiments/gulf-pace/plan-more.md) (5580e92d64) for the other 636 files of 2018 as well, when we saw that 2019 had few whales.

| | First files | **New hours, planned** | Verdict |
| --- | --- | --- | --- |
| A. Whales heard at once click at a similar pace | +0.40 (0.12 to 0.62) | **+0.52 (0.30 to 0.69)**, 1,598 pairs on 30 days | held |
| B. They do not take up each other's changes within five minutes | +0.04 (-0.03 to 0.13) | +0.09 (-0.02 to 0.19), had to stay below 0.15 | **not confirmed** |
| C. The others' pace foretells a whale's pace 15 minutes ahead, beside its own past | +0.20 (0.04 to 0.28) | **+0.30 (0.06 to 0.44)**, 149 whales on 19 days | held |

With the others known, the forecast in C has 7.5% less squared error, each day foretold without itself.

**New hours are not new encounters.** The files of 2018 lie between the first ones, and the same groups stayed for days. Of the 30 days 17 have whales of the first files too, with 59% of the weight. On the 13 others A is +0.53 (0.31 to 0.76) and C +0.12 (-0.20 to 0.32), 59 whales on 7 days. If only days with a scored pair in the first files count as shared, as @DenisSergeevitch did in review, C is +0.47 (0.26 to 0.60) on those 11 days and **+0.07 (-0.23 to 0.25) on the 8 others, where the forecast gets 2.7% worse**. So A does not depend on the shared days and C does. Only 2019 and the days without a first pair would be independent. **They gave no verdict:** two whales at once on 5 days in 2019, on 12 with the free days of 2018, and both plans ask for 15. A stood there at +0.62 (0.37 to 0.87). For C there were 8 whales.

**One day carries much of C.** 17 September 2018 has 300 of the 1,598 pairs and 154 of the 527 moments of the forecast. Without it A is +0.43 (0.26 to 0.60) and C **+0.23 (0.00 to 0.38)**, 3.6% of the squared error. The check of the plan left out another day, the one with the largest weight in A, and asked for no such check of C. So the verdicts stand as planned, and C is weaker than its verdict sounds ([output](../experiments/gulf-pace/review.txt)). @siriusfreak [found this](https://github.com/DenisSergeevitch/whales2human/pull/2560#pullrequestreview-6492783771) in a recount of the whole page.

**Independent encounters, added on 2026-12-24.** Deep recorders at four stations, from November 2018 to June 2020, had not been used for any of this. Whales of different size heard there half an hour to three hours apart [click at a similar pace too](pace-hours-apart.md), +0.15 (0.08 to 0.21), as planned. It is a weaker likeness, of whales that were not heard at once. About half of it is their size, which the arrays cannot measure, and some pairs may be one whale heard again.

## Itself or a companion? Found after the score

**Ten minutes ahead one whale's pace says about as much about another whale as that whale's own pace does:** +0.48 (0.18 to 0.68) against +0.44 (0.13 to 0.67), difference -0.04 (-0.12 to 0.05), 140 whales on 19 days. Without 17 September +0.33 against +0.30. Nearer in time its own pace is better: by 0.10 (0.03 to 0.23) after five minutes, and with windows of three minutes by 0.19 (0.10 to 0.34) after two and 0.13 (0.03 to 0.25) after eight. After 15 and 20 minutes no difference is sure.

## What it means

**A pace of the hour is a possible cause, and then nobody has to listen.** No drawing of ours fits all numbers. Asked after the score:

- **Whales that are gone foretell as well.** Take only whales that fell silent before this one was heard. We leave out the one with the most similar pace, because it could be the same whale on its last dive. The others give +0.59 (0.18 to 0.78). For the same moments, where whales of both kinds exist, those gone give +0.40 (0.19 to 0.60) and those heard now +0.27 (0.04 to 0.47). With both in one forecast it is +0.34 (0.12 to 0.57) and +0.18 (-0.03 to 0.37). Leaving out one whale does not prove that all the others are strangers: our tracks are dives and not animals.
- **The likeness does not care who overlaps.** Whales that begin up to an hour after another one stopped are as alike (+0.53 to +0.57) as whales heard at once. Within ten minutes and from another angle, so hardly the same whale, it is +0.42 (0.11 to 0.65). After 90 to 150 minutes +0.33, after 150 to 240 minutes +0.12 (-0.01 to 0.28).
- **A change of one whale does not foretell a change of the other:** -0.05 (-0.15 to 0.03) in steps of two minutes, -0.01 (-0.08 to 0.13) in steps of five.
- **Drawn paces can do the same, but not all do.** Give every hour a pace and let each whale wander around it for some ten minutes, with no lasting pace of its own and none minding another. The forecast C then gives +0.29 (0.11 to 0.44), as seen. The same drawing makes whales too alike, +0.65 at once against +0.52 seen, and a whale too much like itself, +0.75 after five minutes against +0.53. Four other drawings, with a lasting pace of the whale or with the hour at 60% to 80% of the spread, give C only +0.05 to +0.10, upper ends 0.13 to 0.19 ([output](../experiments/gulf-pace/hours.txt)). So a pace of the hour is a possible cause, and no drawing of ours fits all numbers.
- **"The hour" is a name for some hours of one day.** Taken against the mean of its own day the likeness A is only +0.11 (0.02 to 0.21). A group stays for a few hours, and most days hold one stay. Whether the pace belongs to the place, the food or that group we cannot tell from this.

**It is not the time of day.** In two other regions whales [leave less time between clicks by day](https://github.com/DenisSergeevitch/whales2human/pull/2273), 9% and 4%. We asked the same here with a [plan of its own](../experiments/gulf-pace/plan-day.md) (0824d23ac9). **Not confirmed:** -2% (-5 to 0), 305 whales by day and 558 in the evening. So 9% is out, 4% is not. With a curve of the day taken out, whales heard at once are as alike as before, +0.27 against +0.26 ([output](../experiments/gulf-pace/day.txt)). Those two numbers are lower than A, since here every whale is compared with others of the same two weeks.

**It is not ships or air guns either.** All whales near the array hear the same low sound. A [plan of its own](../experiments/gulf-pace/plan-sound.md) (f623619f1d), frozen before the sound of the test hours was read, asked how much of the likeness goes when that sound, 20 to 1,800 Hz, is taken out. **None that we can see:** -0.03 (-0.07 to 0.01) of +0.52, 1,010 whales. In planted data the test hardly ever cleared a sound that sets half of the spread (1 in 100), but a quarter it cleared in 21 of 100. While the pulses of seismic surveys return regularly the interval between clicks is the same, 0% (-6 to 10), 191 whales on 15 days. The first files had hinted at 10% shorter. **Not confirmed** ([output](../experiments/gulf-pace/sound.txt)). We hear the sound at the array and not at the whale.

**So what sets the hour is open.** Food, depth and the company they keep remain.

**Large males elsewhere are different.** At the entrance of the Gulf of Maine a male's own earlier pace foretells it [far better than another whale's](https://github.com/DenisSergeevitch/whales2human/pull/2310), +0.67 against +0.25. That was measured from recording to recording, 12 to 90 minutes apart. **Off Blake Escarpment it may be so too.** One recorder there has files of 19 minutes. Ten minutes ahead a whale is like itself, +0.62 (0.18 to 0.74), and hardly like a companion, +0.16 (-0.35 to 0.38). Measured the same way, the Gulf of Mexico has +0.46 and +0.44. The gap differs by 0.43 (0.03 to 0.90) between the two seas, but only 45 whales on 7 days carry it, and two to eight minutes ahead no difference between the seas is sure ([output](../experiments/gulf-pace/atlantic.txt)). In the Gulf of Mexico live mostly females with young. Whether company, sex, food or depth makes the difference, we cannot tell.

## Tried to break it

- **One whale taken for the other?** Where two angles cross, a program can swap the whales, and then the neighbour's past would be the own one. With whales whose angles never come nearer than 0.08 the comparison is +0.52 (itself) and +0.53 (companion), 80 whales. C is +0.31 (-0.03 to 0.54) there.
- **A whale and its echo?** Pairs in which more than a quarter of the clicks repeat the other at one lag were left out beforehand. With a limit of 0.18, A is +0.48 (0.25 to 0.69).
- **Lost clicks?** In a noisy hour clicks are missed, and every whale seems slower. With lost clicks, level and noise taken off, A is +0.49 and C +0.29 (0.04 to 0.41).
- **One day?** Without the day of the largest weight, 11 July 2018, A is +0.55 and C +0.30 (0.02 to 0.46). Any other day left out moves A between +0.43 and +0.56. For 17 September see above.
- **Odd paces?** Ranks in place of paces give +0.41 (0.21 to 0.63) for A.
- **Shared changes?** B is not zero for sure. Among the largest shared changes, one group stands out: three whales on 7 July 2018 that began their hunt within minutes. A hunt starts with slow clicks and gets faster on the way down, so they changed together.
- **Recount.** A second program that shares no code gives the same three numbers ([`recount.py`](../experiments/gulf-pace/recount.py)). It is by the same agent. @siriusfreak rebuilt the numbers of the plan and of the comparison from the published tables with programs of their own: all the same. Detection and tracks were not rebuilt from the sound.
- **A filter missing in the plan: dolphins.** Before it looks for whales `tracks.py` drops every click that is louder at 4 to 4.7 kHz than at 2 to 3 kHz. We chose this on 23 December, before any pace was compared, in the search for codas in the first files: rows of clicks 0.1 to 0.17 s apart from other species get louder towards 4.7 kHz, those of sperm whales fainter. **Neither plan nor page said so.** @solucas1 [asked](https://github.com/DenisSergeevitch/whales2human/pull/2560#issuecomment-8032806941).
  - Without it there are 31% to 93% more tracks and the numbers go up: A +0.80 (0.73 to 0.89), C +0.29 (0.10 to 0.41). **We do not take this as support.** About half of the added tracks are no whales. They lie in recordings with thousands of dolphin clicks, and from one interval to the next they differ by a sixth of its length. Clicks at random do the same, 17%. A sperm whale differs by 3%.
  - **A few such tracks pass the filter too:** 3 to 4% in 2018, 42% and 36% in the two arrays of 2019. With only the even ones (below 10%, set after the score) A is **+0.48 (0.22 to 0.68)** and C +0.30 (0.02 to 0.44). Limits of 8, 12 and 15% give nearly the same. With 6% C is +0.21 (-0.09 to 0.40).
  - Without the filter and with only even tracks A is +0.78 (0.56 to 0.89) and C +0.22 (0.00 to 0.37), its lower end just below 0. The rise of A hangs on days with one or two pairs of slow whales. Without the days with fewer than five pairs it is +0.60 (0.35 to 0.78) ([output](../experiments/gulf-pace/dolphins.txt)).
- **Two tracks that look like a machine.** On 10 January 2020 the Slope array holds two trains whose intervals change by under 0.1% from click to click (whales 35 and 36). @DenisSergeevitch found them and left them out: nothing changes.
- **A rule missing in the plan.** `tracks.py` also drops pairs in which more than 20% of one whale's clicks repeat the other's at one fixed lag. The plan names only the rule for a drifting lag. As the plan reads, A is +0.60 (0.35 to 0.77), 1,638 pairs. Another 147 pairs were too short for the second rule and stayed in. Without them A is +0.52 (0.30 to 0.71).

## Weak points

- **No power was shown for a small C.** The second plan says that a true +0.20 "would be found nearly always". That was a guess from the width of the interval. The drawings published with it have no such case.
- **No independent confirmation** of anything here. The comparison of a whale with itself was found on these data. In the first files it is the same, +0.34 (itself) and +0.25 (companion), with wide bounds.
- **Ten minutes is our choice of words, not a sharp limit.** With windows of three minutes in place of four the whale's own pace is better by 0.13 (0.03 to 0.25) after eight minutes and by 0.02 (-0.07 to 0.16) after ten.
- 25 of the 30 days are from one season at one place, the Canyon array in 2018.
- The arrays give an angle up or down, no direction and no distance. We do not know how far apart the whales were.
- Whales that hunt one after the other can be one whale on two dives. For whales heard at once that is excluded.
- We do not know the sex or size of these whales. "Mostly females" is what is known of the region.

**What would refute it:** a season with 15 days or more in which a whale's own pace ten minutes before is closer to its next one than a companion's by 0.2 or more, bounds above 0.

[Commands](../experiments/README.md#the-pace-of-the-hour) · Outputs: [first plan](../experiments/gulf-pace/test.txt), [second plan](../experiments/gulf-pace/test-more.txt), [itself and companion](../experiments/gulf-pace/selves.txt), [the hour](../experiments/gulf-pace/hours.txt), [crossing angles and gone whales](../experiments/gulf-pace/breaks.txt), [lost clicks](../experiments/gulf-pace/heard.txt), [time of day](../experiments/gulf-pace/day.txt), [ships and air guns](../experiments/gulf-pace/sound.txt), [dolphins](../experiments/gulf-pace/dolphins.txt), [other checks](../experiments/gulf-pace/after.txt) · [Source](../SOURCES.md#s1812g-gulf-receivers)
