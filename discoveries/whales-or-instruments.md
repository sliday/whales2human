# T-2135 · Instruments at the recorder do not foretell the course of hunting whales. Whales heard earlier do, but they may be the same whales

**An echosounder, a thermometer and a clock at the recorder say nothing about where a hunting whale is heading.** In a frozen test on two seasons all of them together took nothing off the squared error (0%, -3 to +3), and nothing either when each place gets its own answer. Whales heard 12 to 90 minutes earlier took off **16%** (6 to 26).

**Corrected on 2026-12-23: this is no evidence about another whale.** We had not separated a second whale from the first one heard again. A later whale that is behind the earlier one, on the side the earlier one came from, is not the same whale, unless that one turned back. With only such pairs nothing is left: [+0.1% (0.0 to +0.2)](../experiments/instruments/again.txt). All of the gain comes from pairs that may be one whale swimming on, or its company. **The check cannot tell these two apart**, so what earlier whales say about another whale is open here. In the Gulf of Maine large males can be told apart by the pulses in their clicks. There a surely different whale heard earlier may foretell the course weakly ([#2311](https://github.com/DenisSergeevitch/whales2human/pull/2311), clear only with both places together), and for the pace no gain beyond the whale's own past is shown ([#2310](https://github.com/DenisSergeevitch/whales2human/pull/2310)).

**For click pace the test is undecided.** The instruments again gave nothing (+2%, 0 to +4). The earlier whales gave -25%, but the interval reaches +11%.

**This is no sign that whales listen.** Beyond the instruments, whales 60 degrees away or more and at most 45 minutes earlier added nothing. That is one named reading, not a rule about direction. @lwroo [found](https://github.com/DenisSergeevitch/whales2human/pull/2135#issuecomment-7995596482) that over the whole 12 to 90 minutes far whales foretell the course about as well as near ones, if every whale counts alike.

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/instruments/plan.md) frozen in 1844a4c33 before the echosounder and thermometer files of the two test seasons were opened. The paces and courses had been used before for other questions. @siriusfreak [rebuilt the course test](https://github.com/DenisSergeevitch/whales2human/pull/2135#issuecomment-7994976462) from the tables.

![Change of the error of the forecast for the pace and the course of the next whale. Every instrument stays near zero. Earlier whales reach -22 percent for pace with an interval across zero, and -16 percent for course with an interval below zero.](../experiments/instruments/instruments.png)

*Seasons 2017-2018 and 2019-2020. Below zero is a better forecast than the usual value. Bars are 97.5% intervals over whole weeks.*

## Why ask

Hunting whales heard at one place within an hour or two resemble each other in [course](shared-course.md), [depth](shared-depth.md) and [click pace](https://github.com/DenisSergeevitch/whales2human/pull/1978). The strongest rival of any contact is a [shared situation](https://github.com/DenisSergeevitch/whales2human/pull/2097): the same food, the same water, the same time of day. We had always inferred it from the whales. At Hatteras and Virginia Canyons the landers carried instruments that measure part of it. This project had not used them.

## The test

| | Hatteras, 291 m deep | Virginia Canyons, 212 m deep |
| --- | --- | --- |
| Echosounder, 12 minutes of every hour | 26,177 hours, 2017 to 2020 | 21,075 hours, 2017 to 2020 |
| Used to find the rules | November 2018 to October 2019 | November 2018 to August 2019 |
| Used for the test | the seasons before and after | the seasons before and after |

- **Instruments:** strength of the echo near the bottom, in the middle and near the surface at two frequencies, its mean depth, temperature at the bottom and its change in a day, time of day. For pace also the noise and the loudness of the whale. They may even use the hour that follows.
- **Earlier whales:** the mean of all whales heard 0.2 to 1.5 hours before, 15 degrees away or more.
- Every week is foretold from the other weeks.

| Change of the squared error, 97.5% | Course, 655 whales in 64 weeks | Pace, 543 whales in 58 weeks |
| --- | --- | --- |
| All instruments | -0.2% (-2.8 to +2.9) | +1.5% (+0.2 to +3.9) |
| Earlier whales | **-16.0% (-25.7 to -5.8)** | -22.2% (-43.8 to +10.9) |
| Earlier whales beyond all instruments | **-16.0% (-26.0 to -5.5)** | -24.8% (-48.2 to +10.6) |
| Verdict of the plan | **held** | **undecided** |

2018-2019, where the rules were made, gave -10% for course and -20% for pace, and nothing for the instruments ([output](../experiments/instruments/development.txt)).

## Could the instruments have been found?

**For pace yes.** We let the pace follow the echo or the temperature, as strongly as whales an hour apart resemble each other. [The instruments then took off 33 to 38%](../experiments/instruments/planted.txt), and the earlier whales added nothing in 30 of 30 runs. The real data show the opposite.

**For course only with a condition, which we had missed.** @DenisSergeevitch asked for the same with a planted course. The common course now runs one way at a high reading and the other way at a low one, or turns once around from low to high ([program](../experiments/instruments/planted_course.py), [output](../experiments/instruments/planted-course.txt), after the score, 20 runs each).

| Planted course | As strong as the real likeness | Half as strong |
| --- | --- | --- |
| A reading means the same direction in all four seasons | -16 to -30%, found in 17 to 20 of 20 | -3 to -12%, found in 3 to 20 of 20 |
| It means another direction in each season | 0 to -7%, found in 1 to 8 of 20 | about 0, found in 0 to 6 of 20 |

The planned program fits one answer for both places, and Hatteras and Virginia Canyons need not have one. **So we gave every place its own answer** ([program](../experiments/instruments/by_place.py), [output](../experiments/instruments/by-place.txt)). A planted course is then found in 20 of 20 runs at full strength (-26 to -29%) and in 11 to 20 at half (-8 to -12%). **The real instruments again take off nothing: +0.5% (-2.0 to +3.6),** and the earlier whales beyond them -16.5% (-27.0 to -5.7). With an own answer for every season it is -2.5% (-7.5 to +3.3). A weaker effect than half stays possible.

## Tried to break it

- **Is the forecast from the instruments too simple?** A forest of 500 trees finds nothing either: course -1% (-6 to +5), pace 0% (-9 to +10). It does find a planted effect (-33 and -35%). Beyond it the earlier whales give -10% (-16 to -5) for course and -23% (-34 to -13) for pace. Made after the score, so the verdict for pace stays ([output](../experiments/instruments/trees.txt)).
- **One week?** Without any single week the gain for course is 14 to 18%. For pace it is 18 to 38%. A few weeks with one to nine whales swing it both ways.
- **Is it the same whale again?** Two whales heard at the same time are surely two. At 12 to 30 and 30 to 60 degrees apart they are as alike as whales an hour apart: course +0.61 and +0.92 against +0.50 and +0.66 (0 no relation, 1 the same). **Corrected on 2026-12-24** ([#2150](https://github.com/DenisSergeevitch/whales2human/pull/2150)): we had taken every two rows of one recording for two whales, +0.55 and +0.78. A whale that pauses gives two rows ([output](../experiments/instruments/together.txt)).
- **The stricter check, added later.** Two whales heard at the same time share a course: likeness +0.67 (+0.44 to +0.93). (First given as +0.50, with pairs that may be one whale.) A later whale behind the earlier one does not, +0.03 (-0.11 to +0.21). One ahead, where the first may have gone, is at +0.71 (+0.54 to +0.89). 2018-2019 gives the same picture: +0.22 (-0.04 to +0.48), 0.00 and +0.63. The check is too strict in two ways. Companions that swim on are ahead as well. And once a company has swum on, the whales found behind a first one are mostly those whose first one had strayed from the common course. In a [simulated company](../experiments/instruments/behind.txt) with a likeness of +0.36 in one recording and no whale counted twice, those behind give -0.10. So +0.03 is what true companions would give too, and we cannot tell how much of the 16% is the whale itself and how much its company ([output](../experiments/instruments/again.txt)).
- **Does direction matter?** Open. With earlier whales 60 degrees away or more, at most 45 minutes before, nothing is left: course -0.5% (-7 to +9), pace -1% (-3 to 0). This reading was named in the plan ([output](../experiments/instruments/after.txt)). On 92 whales with both kinds of partner in the same earlier recordings @lwroo finds 9.4% less error from far and 9.5% from near partners. With weeks weighed alike far partners win, but seven weeks with one whale each decide that.
- **One reading was left out.** The plan names the echo near the surface at both frequencies. The frozen program holds only the one at 38 kHz, as @siriusfreak [found](https://github.com/DenisSergeevitch/whales2human/pull/2135#issuecomment-7994976462). With 125 kHz added the instruments give +0.4% (-2.7 to +4.0) for course and +1.2% (0.0 to +3.7) for pace, and the earlier whales beyond them -16.5% (-26.7 to -5.9) and -24.6% (-48.0 to +11.0). The verdicts stay. We keep the frozen score.
- **A second person recounted the course test** from our tables with their own code: every number the same, and no single week decides it (14 to 18%).

## What it does not show

- **Food where the whales hunt.** The echosounder sees the water above the recorder. The whales are some kilometres away, often over deeper water. A patch of squid there would escape it.
- **Currents.** Nothing here measured them. Water that carries all whales the same way remains possible.
- **Listening.** No sound of one whale was matched to a reaction of another.

**What would refute it:** an instrument nearer to the whales, such as an echosounder on a ship or a current meter, that foretells their course as well as the earlier whales do.

## What to keep

The instruments miss what whales in one recording share. For any claim built on whales of different recordings, first ask how much of it is one whale heard twice. Two whales heard at the same time are surely two, and so are whales further apart than one could swim in the time. Two entries of one recording are not. The [hourly table](../experiments/instruments/hours-other.csv) and the [program](../experiments/instruments/echosounder.py) are there for other questions. New source: [SADEONE](../SOURCES.md#sadeone-adeon-echosounders).
