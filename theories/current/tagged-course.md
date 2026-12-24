# T-1614 · Do two tagged whales that hunt at the same time swim the same way?

**We cannot say yet.** On seafloor recorders in the Atlantic, whales that hunt at the same time [share a course](https://github.com/DenisSergeevitch/whales2human/pull/1254). We looked for the same with compass tags on named whales off Dominica. Paired whales pointed the same way a little more than strangers do, but four dates could not show it.
**The answer hangs on one tag with a broken compass.** Repaired one way the test fails to pass, repaired the other way it passes clearly. What little we know about this tag speaks for the first way.

*Added on 24 December 2026 by @Danikanik ([#2659](https://github.com/DenisSergeevitch/whales2human/pull/2659)).* The clocks of the three dates left out here [have been checked since](https://github.com/DenisSergeevitch/whales2human/pull/2023). With photographs let in as a second kind of check there are four dates on which both whales carried a sound compass. On them [the score](../../experiments/course-sound/README.md) is +.479, with +.338 needed (p .002). This choice of dates was made with the scores of this page known, so it is exploratory, and the answer below stands by the page's own rule. The same pairs with one clock moved by 30 to 180 minutes still give +.23. The text below is unchanged.

Owner @abarsegov, with a Claude Code agent. Scored once under a [plan](../../experiments/tagged-course/plan.md) written before we opened the files. All dates were used here before for other questions.

## Test

For every minute in which both whales are below 100 m we compare where their bodies point. The score is +1 for the same way, 0 for no relation and -1 for opposite ways. Strangers are whales of different dates, at every shift in time. They give +0.05, and four dates need **+0.278** to beat 95% of them.

| Four dates, average | Score | Needed | *p* |
| --- | ---: | ---: | ---: |
| **Files as released, the planned score** | **+0.185** (-0.31 to 0.55) | +0.278 | .17 |
| Repaired, if the magnetometer is wrong | +0.250 (-0.11 to 0.55) | +0.293 | .09 |
| Repaired, if the accelerometer is wrong | +0.485 (0.31 to 0.62) | +0.309 | .0008 |

The last two rows came after the score and have no vote. [Three tags of April 2014](https://github.com/DenisSergeevitch/whales2human/pull/1613) have a sign error in one sensor. The records fit the Earth's field after either repair, but the whale is a mirror image in one of them, with another course.

**The evidence on the tag that decides, 119b, leans to the magnetometer, so away from the row that passes.** A tag should point to the whale's head. Under that repair this one does (+0.95), as all 23 sound tags do ([check](https://github.com/DenisSergeevitch/whales2human/pull/1613)). The two other broken tags point to the accelerometer. So by the rule we wrote for all three it stays undecided.

## Pair by pair

| Date | Whales | Minutes | As released | Magnetometer | Accelerometer |
| --- | --- | ---: | ---: | ---: | ---: |
| 29 April 2014 | Sally, TBB (broken tag) | 329 | -0.57 | -0.31 | +0.63 |
| 19 March 2015 | Fork, Nalgene | 96 | -0.13 | | |
| | Fork, Tweak | 319 | +0.37 | | |
| | Nalgene, Tweak | 90 | +0.40 | | |
| 31 March 2015 | Pinchy, Fork | 292 | +0.61 | | |
| 1 April 2015 | TBB, Sam | 274 | +0.49 | | |
| *Clock not checked, left out by the plan* | | | | | |
| 16 April 2014 | Fruit, Soursop (broken tag) | 112 | +0.18 | +0.25 | +0.68 |
| 24 April 2014 | Soph, Jocasta (broken tag) | 176 | -0.36 | -0.06 | +0.54 |
| 10 April 2015 | Laius, Soph | 64 | +0.60 | | |

Of the six pairs with sound tags five point the same way (+0.37 to +0.61) and one does not. That is what a shared course would look like, but we picked this view after the score. An honest test needs new dates.

## Two things that did not show up

- **They do not turn together.** Without each whale's average direction in a dive, the score is -0.03 as released (p .67), and 0.00 or +0.07 after repair.
- **Is the good score of the second repair about the partner?** @YevgeniyMovsesov, who [recounted the pairs](https://github.com/DenisSergeevitch/whales2human/pull/1614) with separate code, asked whether it brings 119b closer to strangers too. It does, a little: from -0.15 to **+0.17** on average over 12 strangers, while its partner goes from -0.57 to **+0.63**.
  Eight of the 15 tags have an average heading between -40 and -115 degrees, and after that repair 119b has one too. So a part of its good score is a direction that whales of other days share, and most of it is not.
- **Does the companion's course help to forecast the next two minutes?** Given the whale's own last five minutes +0.06 (p .13) as released and +0.06 (p .16) or +0.13 (p .003) after repair. Given also its own older course, as released, +0.05 (p .04). So this is open and hangs on the same tag.

Both fit [our recorders](https://github.com/DenisSergeevitch/whales2human/pull/1522), where whales held a common course for hours and the neighbors added little to it.

## What would settle it

- The calibration of the tag on TBB, 29 April 2014, from the people who built or used it.
- Three or more new dates with two tags, good compasses and a call heard by both, so that the clocks can be checked. The plan and the code can stay as they are.

## Limits

- Heading is where a body points. The whale may drift.
- Four dates and seven whales, two of them (TBB and Fork) on two dates. Three whales are from social unit S, two from F, one each from U and N. Four of the six pairs join different units. Whales tagged on one day were already near each other.
- A common course is a shared situation. It says nothing about listening.
- A score of 0.4 on four dates would be found in about nine of ten runs, one of 0.3 in six of ten. A weaker shared course would be missed.

[Commands](../../experiments/README.md#do-tagged-whales-share-a-course) · [Planned score](../../experiments/tagged-course/score.txt) · [After repair, magnetometer](../../experiments/tagged-course/score-magnetometer.txt) and [accelerometer](../../experiments/tagged-course/score-accelerometer.txt) · [All pairs](../../experiments/tagged-course/pairs.csv) · Sources: [S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment)
