# T-1976 · Whales that hunt off Cape Hatteras share a course too

At Blake Escarpment (BLE), a site east of Florida, whales that hunt at the same time [tend to swim the same way](shared-course.md). A first [planned test at four other sites](../theories/failed/shared-course-elsewhere.md) did not confirm it.
We repeated that test, not one line of its measure changed, on an earlier season that nobody had searched for whales. **This time it held: a score of +0.56** (0.22 to 0.88), where +1 means always the same way, 0 no relation and -1 opposite ways.
**Nearly all of it comes from one place, Cape Hatteras**, 730 km north of BLE.

**Only whales on the same side of a recorder were tested**, 76 of the 77 pairs. The other half of the prediction, that whales on opposite sides drift opposite ways, stays untested here.

So a common course has now held in a planned test at a second place, in one season. It is a shared situation, and **no evidence that one whale listens to another**.

Owner @abarsegov, with a Claude Code agent. Scored once under this [plan](../experiments/adeon/far-first-plan.md). @siriusfreak recounted every number from the tables on 23 December 2026 and found the first wording too wide. It is corrected here.

![Four sites together: +0.06 in the first planned test and +0.56 in the second. Hatteras alone is above zero in three seasons, Virginia canyons in two.](../experiments/adeon/far-first.png)

## Result

Four recorders on the sea floor, each with four hydrophones, tell the direction of every click but not the distance. Two whales on the same side of a recorder that swim the same way drift the same way round.
Sites: Virginia canyons (VAC), Hatteras (HAT), Jacksonville (JAX) and Charleston Bump (CHB), December 2017 to November 2018. A station-day is one recorder on one date.

| Planned rule | Needed | Found | |
| --- | --- | --- | --- |
| 95% interval over station-days | above 0 | 0.22 to 0.88 | met |
| Score against strangers, whales of other days heard in the same directions | above +0.23, the level of 95% of them | +0.56, p .0005 | met |
| Station-days with a pair | at least 15 | **15** | met, with none to spare |

77 pairs of whales, 12 of 15 station-days above 0. HAT gives 71 pairs on 13 days, JAX 6 pairs on two. VAC and CHB had no pair.
We read 7,285 recordings. One recorder with 1,224 of them, AMAR375 at VAC, stayed out by a rule of the plan: only 33% of its loud clicks fit one array shape, 80% needed. It had two whales and no pair, so this changes nothing.

Planned variations: every day counted the same +0.59 (0.22 to 0.90), without the two heaviest days +0.76, days in a row as one +0.56 (0.36 to 0.97), six wrong verticals +0.38 to +0.58. [All output](../experiments/adeon/far-first-test.txt). Each of the six wrong verticals alone meets the first two rules, the weakest with +0.39 (0.06 to 0.73) against +0.24 for strangers ([output](../experiments/adeon/far-first-tilts.txt)). In the first test [one of six would have turned the verdict](../theories/failed/shared-course-elsewhere.md).

## Two tests, one failed

| Planned test | Score | Pairs, station-days | Mostly from |
| --- | --- | --- | --- |
| 2018-2019 | +0.06 (-0.12 to 0.32), **failed** | 112 on 29 | VAC |
| 2017-2018 | +0.56 (0.22 to 0.88), **held** | 77 on 15 | HAT |
| Both together | +0.25 (0.06 to 0.51) | 189 on 44 | |
| Both together without HAT | +0.01 (-0.17 to 0.24) | on 28 | VAC |

The two tests mostly ask different places. So the second does not overturn the first.

- **HAT** points the same way in every season: +0.62, +0.64 and +0.46, together +0.59 (0.35 to 0.82) on 31 station-days. Only the first of these is a planned test on unread recordings.
- **VAC** stays unclear: +0.04 on the days of the first test, +0.26 on all days of that season, +0.64 a year later.
- We had expected days with a common course and days without. **The data do not show such days.** Recordings of one day agree no more with each other than recordings of different days (p .43 here, .65 over all three seasons).

## Tried to break it

The first three checks came after the score.

- **One whale heard in two directions?** Then the clicks of both would keep a steady lag. They do so in 8% of cases (median), and chance gives up to 10%. Without the four pairs above chance the score is +0.59. So it is unlikely, and for these four not excluded.
- **A recorder that turns?** It would move all whales at the same rate. In 36% of the pairs the rates differ by more than two errors, where 5% would be chance. At BLE whales on opposite sides drift opposite ways, which a turn cannot do. Here there is no opposite pair, so **a turn is not excluded**. In the two later seasons 19 such pairs do not decide it: -0.44 (-1.00 to 0.43) and +0.45 (-0.29 to 1.00).
- **Other animals?** The sound was recorded up to 4 kHz only, too low to tell species by pitch. But 98% of the whales at HAT click every 0.35 to 1.2 s, as sperm whales do when they search for food.
- **The Gulf Stream?** This is the strongest rival. HAT lies at its edge, in 296 m of water. We asked an ocean model, under a [plan](../experiments/adeon/far-current-plan.md) written after the score and before we read the currents.
  Whales that swim at random at 1 m/s and are carried by such currents reach +0.56 in 4.2% of draws at 50 m depth, and in 0.1% at 150 and 250 m. **By that plan the current is neither ruled out nor the main rival.**
  The program draws one angle for each draw, the plan says one for each recorder. That way the reviewer finds 4.5%, still just under the limit of 5%.
  We had argued that a current would also carry whales of different days alike. **We withdraw that.** The model has one value a day, no tides and ends in 2015, so it knows nothing of a current that lasts some hours.

## It lasts for hours, not only for the moment

After the review we compared whales of the same recorder in **different** recordings, at least 12 degrees apart ([output](../experiments/adeon/far-first-review.txt)). In the first two hours they are alike at both places and in every season with enough pairs.

| Hours apart | HAT 2017-2018 | HAT 2018-2019 | HAT 2019-2020 | VAC 2018-2019 | VAC 2019-2020 |
| --- | --- | --- | --- | --- | --- |
| same recording | +0.62 | +0.64 | +0.46 | +0.26 | +0.64 |
| up to 2 | +0.35 (0.18 to 0.59) | +0.42 (0.16 to 0.59) | +0.31 (0.10 to 0.58) | +0.27 (0.18 to 0.38) | +0.38 (0.18 to 0.58) |
| 2 to 6 | +0.02 | +0.32 | +0.27 | +0.04 | +0.08 |
| 24 to 72 | -0.02 | +0.38 | +0.24 | -0.02 | -0.02 |
| over 240 | +0.01 | +0.09 | +0.06 | -0.00 | -0.02 |

Without distances the second whale can be the first one again, further on. Water that flows one way for some hours would give the same picture. At HAT in the two later seasons it lasts for days, as a current or a slope would make it.

## Weak points

- **A steady error of all directions**, such as a turning recorder, would also favour whales close together, and these carry the result.

- **13 of 15 station-days come from one site**, and 63 of 77 pairs from two weeks, 28 June to 5 July and 3 to 7 October 2018.
- **Whales close together in direction carry the result.** Pairs 12 to 20 degrees apart give +0.71, 20 to 30 degrees +0.49 (0.05 to 0.87), and beyond 30 degrees +0.37 (-0.33 to 0.98) from only 19 pairs.
- **Food, a slope or a plan made earlier** can give whales a common course. None of this is tested here. HAT stands on the edge of the shelf, where whales may simply follow the slope. But a fixed route would show in whales heard more than 240 hours apart, and there at most +0.09 is left. One to three days apart the two later seasons still have +0.38 and +0.24.

## What to keep

Whoever tests whether a whale's movement answers another's call has to beat the common course first, at Hatteras as at BLE. A neighbour's sounds carry its position, and with it the course of the group.

[Commands and tables](../experiments/README.md#shared-course-off-hatteras) · [Source](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · [Ocean model](../SOURCES.md#shycom-ocean-currents-from-a-global-model)
