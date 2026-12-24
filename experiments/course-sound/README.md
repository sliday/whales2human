# T-2659 · Tagged whales off Dominica that hunt at the same time share a course: a second, exploratory reading of T-1614

@Danikanik with Claude Code (Opus 5.6) · [#2659](https://github.com/DenisSergeevitch/whales2human/pull/2659) · 24 December 2026 · [Plan](plan.md), pushed in [`ad313a9fb`](https://github.com/Danikanik/whales2human/commit/ad313a9fb) before our program computed a pair of companions. Question, test and score by @abarsegov ([T-1614](../../theories/current/tagged-course.md)). Corrected after the recount by @siriusfreak

**Two whales that hunt at the same time point the same way: +.48 on a scale from -1 to +1. Whales of other dates give +.09, and +.34 was needed (p .002).** All eight whales carried sound compasses. Bottom recorders heard such a shared course [at one site in the Atlantic](../../discoveries/shared-course.md). This is the same picture in another sea, with another method, on whales with names.

**It is exploratory. It does not say that the test of T-1614 is passed.** T-1614 takes a pair of whales only if calls that both tags recorded check its clocks. By that rule its dates are 29 April 2014 and the first three below, and it does not pass (+.185, needed +.278, p .17). We let in photographs as a second kind of check and left out the tags with a broken compass, and we did so with the score of every pair already printed on its page. With the photographs but the broken compasses left as they are, all seven dates count and it does not pass either (+.165, needed +.232, p .16).

**About half of it belongs to the day, not to the moment.** Move the clock of one whale by 30 to 180 minutes, and the same pairs still give +.23. The companions stay above that (95% below +.42, p .0014), so a part of the agreement is there only at the same time. Date by date it is clear only on 19 March ([below](#the-same-pairs-with-one-clock-moved)).

## What changed since T-1614

T-1614 stood at "we cannot say yet" for two reasons:

- **One of its four dates hung on sw14_119b,** whose compass can be repaired in two ways. With one the test passed, with the other not. Here that tag is not opened.
- **Three of its seven dates were left out,** because no shared call could check their clocks. Photographs have since done so, to within 2 to 5 seconds ([T-2023](https://github.com/DenisSergeevitch/whales2human/pull/2023), from the sighting records [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)). T-1614 asks for 20 seconds, but by calls. Letting in photographs is our addition. It brings 10 April 2015, a date with two sound compasses.

| Date | Whales | Minutes | Score |
| --- | --- | ---: | ---: |
| 19 March 2015 | Fork, Nalgene | 96 | -.13 |
| | Fork, Tweak | 295 | +.37 |
| | Nalgene, Tweak | 90 | +.40 |
| 31 March 2015 | Pinchy, Fork | 269 | +.61 |
| 1 April 2015 | TBB, Sam | 247 | +.50 |
| **10 April 2015, new** | Laius, Soph | 64 | +.60 |
| **Average of the dates** | | | **+.479** (+.31 to +.61) |
| Strangers, 95% below | | | +.338 |

The published program scores the pairs, unchanged. It draws the strangers at random and prints +.332 and p .0013. Here their chance is [summed up in full](exact.py), which gives +.338 and p .0019. Records end where the tag came off ([T-2428](https://github.com/DenisSergeevitch/whales2human/pull/2428)).

**The second score passes too.** Given the whale's own last five minutes, the companion's course says something about the next two: partial correlation +.14 (strangers +.03, p .003). Given also the whale's own older course +.10 (p .001). **That does not mean that a whale follows.** Its own five minutes are a rough measure of its course, and a companion on the same course makes it better.

**They do not turn together** within a dive: +.01 (p .45), as T-1614 found.

## The same pairs with one clock moved

*Added after the review, [rule](plan.md#added-on-24-december-after-the-review-by-siriusfreak) pushed first.* Strangers are whales of other days. They do not tell a common moment from a common day: the same water, the same group, the same way home. So we kept each pair and its day and moved the clock of one whale by 30 to 180 minutes either way.

| Date | Whales | Together | Clock moved, average | Moves that score as high |
| --- | --- | ---: | ---: | ---: |
| 19 March | Fork, Nalgene | -.13 | -.29 | 16% |
| | Fork, Tweak | +.37 | +.12 | 0% |
| | Nalgene, Tweak | +.40 | -.11 | 0% |
| 31 March | Pinchy, Fork | +.61 | +.59 | 44% |
| 1 April | TBB, Sam | +.50 | +.39 | 8% |
| 10 April | Laius, Soph | +.60 | +.03 | 14% |
| **Average of the dates** | | **+.479** | **+.232** (95% below +.415) | **p .0014** |

- **On 31 March the clock does not matter.** Both whales went the same way all day. That is a common heading, not a common moment.
- **On 19 March it does,** for two of three pairs. On 10 April it depends on the direction of the move: with Soph's record moved earlier the middle score is -.26, moved later +.57.
- **The next two minutes** hold too: the companion's course adds +.14, with a moved clock +.07 (95% below +.11, p .001). Given also the whale's own older course +.10 against +.03 (p .002).

So these pairs agree more at the same time than hours apart. What they have in common at that time, each other or the water, cannot be told here.

## Trying to break it

Rows marked † were added after the score, the others were planned. Chance is summed up in full, or drawn where it says so.

| | Score | Needed | p |
| --- | ---: | ---: | ---: |
| **Four dates, sound compasses** | **+.479** | +.338 | .0019 |
| Files as released, loose tags not cut | +.478 | +.333 | .0016 |
| Without 19 March / 31 March / 1 April / 10 April | +.57 / +.44 / +.47 / +.44 | +.40 / +.36 / +.36 / +.36 | .002 / .014 / .005 / .013 |
| Against strangers at the same time of day (drawn) | +.479 | +.364 | .003 |
| The common direction of all whales taken away first (drawn) | +.420 | +.194 | .0004 |
| [Second program](check.py) (drawn) | +.478 | +.342 | .003 |
| **Seven dates,** the accelerometer wrong on all three broken tags | +.540 | +.270 | < .0001 |
| 106b by the magnetometer | +.478 | +.272 | .0001 |
| 119b by the magnetometer | +.405 | +.239 | .0007 |
| Both by the magnetometer | +.343 | +.241 | .005 |
| The magnetometer wrong on all three | +.257 | +.252 | .046 |
| † Against the same pairs with one clock moved (drawn) | +.479 | +.415 | .0014 |
| † Without the published posture, course of the nose from raw gravity, field and pressure | +.478 | +.342 | .0025 |
| † **Seven dates, broken compasses as released: does not pass** | **+.165** | +.232 | .16 |

- **The drift of the published angles does not make it.** [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647) by @sergey-nechaev, still open, finds that pitch, roll and heading drift during dives in ten files, three of them in this vote (090a, 091a, 100a). All our other programs hang on these angles, [check.py](check.py) too: it starts from the turned axes `Aw` and `Mw`, which are made with them. (An earlier version of this page called them raw.) [nose.py](nose.py) does not: in each dive it finds the direction on the tag along which gravity explains the vertical speed best, as that work proposes, and follows it with the raw compass. It explains 61 to 99% of the vertical speed in every dive, and the published heading is off by 8 degrees or less on average over a dive ([noses](results/nose-fit.txt), [score](results/nose.txt)). The rule was pushed in [`b2cdf3b4b`](https://github.com/Danikanik/whales2human/commit/b2cdf3b4b) before this run. The second score passes too (+.15, p .003), the third does not.
- **With seven dates it passes with every repair, but not without one.** The repairs are not equally likely. T-1614's page leans to the magnetometer on 119b and the accelerometer on the other two, and that row passes. Our own [#2654](https://github.com/DenisSergeevitch/whales2human/pull/2654), still open, finds the accelerometer nearly sure on 114b, 119b about even once clues about course are left out, and 106b open. That speaks against the last repair, which passes only just.
- **All whales here lean to the west-northwest** (295 degrees from magnetic north, a mean length of .28). So strangers agree a little too. Taking that direction away lowers the companions to +.42 and the strangers to below zero.
- The second score passes in the four dates and with four of the five repairs of the seven dates. With the magnetometer wrong on all three it does not (+.07, p .08).

## Limits

- Eight whales, one island, one spring. Four dates carry the test, and Fork is there on two of them, so the dates are not quite independent. With seven dates TBB and Soph come twice too.
- One pair of six does not share a course (Fork and Nalgene, -.13).
- Whales tagged on one day were near each other. That companions share a course says nothing about whales far apart, and nothing about listening.
- Heading is where the body points. The whale may drift.
- T-1614's author warned that a view of the sound pairs chosen after the score is no honest test. That holds for this page. I knew the numbers when I set it up. Only new dates can test it.
- Some choices are in the code and not in the plan: the seconds between the clocks (10 April 2751, in [course_sound.py](course_sound.py)), the quarter of an hour either way for the same time of day, the average direction taken from the whales of other dates, and in `check.py` its strangers, its cut for loose tags and the end of 100a at 20,510 s. `check.py` was promised in the plan but came with the results.

## Repeat it

```sh
python3 -B experiments/course-sound/course_sound.py "$MAIN/tools/s06.py" "$D" sound      # 2 minutes. Then blind, seven (10), breaks (7), rivals (1)
python3 -B experiments/course-sound/check.py "$D/S06"
python3 -B experiments/course-sound/nose.py "$MAIN/tools/s06.py" "$D" vote      # 2 minutes. fit: the noses alone, no companions
python3 -B experiments/course-sound/exact.py "$MAIN/tools/s06.py" "$D" table    # 5 minutes. moved: one clock moved (3)
```

`$MAIN` is a checkout of today's main, `$D` as [for T-1614](../README.md#do-tagged-whales-share-a-course): the prh files of [S06](../../SOURCES.md#s06-depth-and-posture) and the [S19A](../../SOURCES.md#s19a-retagged-deployment) table as `s19a.csv`. Output: [vote](results/sound.txt), [blind run](results/blind.txt), [seven dates](results/seven.txt), [breaks](results/breaks.txt), [rivals](results/rivals.txt), [second program](results/check.txt), [exact chance](results/exact.txt), [moved clocks](results/moved.txt). Python 3.12.16, numpy 2.2.6, scipy 1.18.1.
