# T-1838 · Hunting sperm whales roll onto their back by the left side

**When a sperm whale turns upside down on the hunt, it goes over its left side in 62% of cases and over its right side in 38%.** 16 of 18 whales off Dominica do so (p = .0001, 1,769 rolls). In full turns about the long axis, which no crooked tag can fake, it is 66%. The test was planned before the side of any roll was looked at, and a second program gives the same. Blue whales, humpbacks, bottlenose dolphins and Risso's dolphins have a preferred side when they feed, mostly the right. We found no such report for the sperm whale.

![Share of rolls by the left side for each whale](../../experiments/right-handed/results/side.png)

2026-12-23 · planned test passed, on tags used before · @boris-timofeenko · [#1838](https://github.com/DenisSergeevitch/whales2human/pull/1838) · [Plan](../../experiments/right-handed/plan.md) in [69c71dd](https://github.com/boris-timofeenko/whales2human/commit/69c71dd916c2a29be9fa766a9898f7e209b8648f) · [Output](../../experiments/right-handed/results/)

## Why ask

The head of a sperm whale is the most lopsided among animals its size. The one blowhole sits on the left, and the right nasal passage is given over to sound. On the hunt the whale often lies on its side or back: below 100 m these 25 spent 23% of the time upside down. [Fais and colleagues 2016](https://doi.org/10.1038/srep28562) studied this roll and asked whether the whale does it to see. They used the size of the angle without its sign, so the side was left open. *Added on 2026-12-23 ([#1993](https://github.com/DenisSergeevitch/whales2human/pull/1993)):* a search through the text of a thesis on the roll of 51 tagged sperm whales ([Hartvig 2011](https://hdl.handle.net/10023/3139)) and of a study of their bursts of speed ([Aoki and colleagues 2012](https://doi.org/10.3354/meps09371)) found signed angles and single rolls, but no count of sides. [Miller and colleagues 2004](https://pmc.ncbi.nlm.nih.gov/articles/PMC1691849/) and the papers of Laplanche were open to us as abstracts only. Others have a side. In their common quarter roll 66% of blue whales go to the right, but in full rolls of 360 degrees 73% of them go to the **left** ([Friedlaender and colleagues 2017](https://doi.org/10.1016/j.cub.2017.10.023)). Bottlenose dolphins off Bimini put the right side down in 99% of their turns to the sand ([Kaplan and colleagues 2019](https://doi.org/10.1098/rsos.190929)). Risso's dolphins, which dive deep for squid as sperm whales do, begin their spinning dives to the right, always ([Visser and colleagues 2021](https://doi.org/10.1098/rsos.202320)). **So a preferred side is nothing new among whales. That the sperm whale has one, and that it is the left, is.**

## The planned test

A roll over is a passage from upright (within 45 degrees) to upside down (more than 135), below 100 m, with the body within 60 degrees of level.

| | Found | By chance | p |
| --- | ---: | ---: | ---: |
| **1. The kind.** Share by one side, each whale the same weight | **62.3%, 16 of 18 whales** | 50% | **.0001** |
| 2. The whale. Spread between tags | 9.5 points | 6.8 | .001 |
| Second program, from the raw axes, 1,538 rolls | 62.0%, 16 of 17 | 50% | .0001 |

**Test 2 passed as filed, and we withdraw it.** Three of the tags have an axis of the wrong sign, see the next section. Without them the tags differ no more than chance allows (7.4 points against 6.4, p = .12). Nor are two tags of one whale more alike than any two. So no side of its own is shown for a whale.

### Three tags with a turned axis

Checked after the score, on the advice of @DenisSergeevitch. In sw14_106b, sw14_114b and sw14_119b one axis of the acceleration or of the compass has the wrong sign ([compass repair](../../discoveries/compass-repair.md)). Nobody can tell which. If it is the acceleration, left and right of the roll change places on these tags. They are our three lowest, with 49, 40 and 46%.

| The three tags | Rolls | By the left side | Whales over half | Exact p | Test 2, p |
| --- | ---: | ---: | ---: | ---: | ---: |
| As filed | 1,769 | 62.3% | 16 of 18 | .00003 | .0007 |
| **Left out** | 1,532 | **64.2%** | **16 of 17** | .00003 | .12 |
| Their side turned round | 1,769 | 63.2% | 17 of 18 | .00002 | .08 |

The side of the kind stands in all three, and is a little clearer without the faulty tags.

**An independent recount.** @siriusfreak wrote a program from the plan and ran none of ours: 1,769 rolls, 62.34%, 16 of 18 whales, all 25 tags the same, exact p = .00003. The recount also gives the second program, the full turns, the shifted zero and the place of the tag as they stand below, and supports that the side is the left. It uses the same recordings, so it is no new evidence about whales.

**What the plan did not say** (added 23 December 2026, after the score, on the advice of that recount). These choices stood in the program frozen with the plan, but not in its text: the roll is smoothed with a second-order Butterworth filter at 0.5 Hz run both ways, then taken twice a second. The way from upright to upside down must stay on one side. Tags with fewer than 10 rolls are left out, which removes 115b (none) and 133b (2). A program from the text alone gives 1,776 rolls, 62.8%, and again 16 of 18.

## Trying to break it

- **A tag that sits crooked** shifts the zero of the roll. We moved the zero by hand by up to 30 degrees each way: 59 to 63%, 15 to 17 whales. With the zero set by the surface it is 61.5%.
- **Full turns.** A turn of 300 degrees one way passes every angle, so the zero does not matter. 1,175 of them: **66.2% by the left, 15 of 17 whales** (p < .0001).
- **How far over.** Any limit from 90 to 170 degrees gives 59 to 63%.
- **Dates in place of whales** (`dates.py`, added on 2026-12-23 in [#1993](https://github.com/DenisSergeevitch/whales2human/pull/1993)). Whales tagged on one day share the sea. With each of the 14 dates as one voice it is 60.9% by the left (57.7 to 64.0), over half on 13 of 14, exact p = .0002. Without the three tags with a turned axis it is 63.2% (60.1 to 66.0), again 13 of 14.
- **The tag pulls the whale to its side.** The files hold the axes of the tag and of the whale, so one can see how the tag sat. 15 sat on the left flank and 10 on the right. The preference is the same: 62.7% (p = .0001) and 59.8% (p = .03). For a tag on the midline the fit gives 61%.
- **A reaction to the tagging.** It should wear off. First half of the rolls of each tag 64%, 17 of 17 whales, second half 61%, 15 of 17.

## Left, or right?

A sign is easy to confuse, so we worked it out from the raw vectors (`side.py`). `Aw` points up, for it reads nose down in every descent. The magnetic field dips below the horizon by 38 degrees, as it should there. The second axis lies to the right of the nose by the compass of the file, in 24 of 24. With a positive roll this right side is up, so the whale lies on its left. The [handbook of the tag programs](https://animaltags.r-universe.dev/tagtools/doc/manual.html) says the same: right side up is positive. And Visser and colleagues, who used the same kind of tag, state that positive values are rotation to the left.

**This rests on the convention that the heading in the files grows clockwise.** If all files were mirrored, left would be right, and the preference itself would stay.

## A crooked body? No

A boat with a bent keel turns to one side all the time. If whales rolled left for such a reason, they would also turn one way while they swim upright. A [second plan](../../experiments/right-handed/plan-2.md), frozen in [f4d6af5](https://github.com/boris-timofeenko/whales2human/commit/f4d6af5cf49b143b9e176b6b70889b3a3b155334), asked for that in 26 hours of upright swimming below 100 m.

**They do not.** The mean turn is −0.9 degrees a minute (95% from −3.6 to +1.8), to the right in 8 of 18 whales, p = .55. With the compass of the three faulty tags repaired it is −0.3 (−3.2 to +2.5), without them −1.0 (−4.0 to +1.9). That is less than a full circle in an hour and a half. A second program from the raw axes gives −0.7 (error 1.6). Tags that turn more to one side do not roll over more by one side (rank r = .15, p = .46). Upright whales hold a mean roll of −1 degree. So by the plan it is **not a crooked body.** The side belongs to the act of rolling over.

## At the catch, or whenever it rolls?

This list of clicks leaves out the buzzes with which a whale takes its prey, but they show as breaks in the usual clicks. A [third plan](../../experiments/right-handed/plan-3.md), frozen in [0c6480e](https://github.com/boris-timofeenko/whales2human/commit/0c6480e9bf5fd894ca03b2da25aead885cd45ce5), used a break of 2 to 30 s as a stand-in for a catch, on 1,724 rolls of 17 whales.

- **Rolling over goes with the hunt.** A break lies near 61% of the rolls and near 39% of any other moments at depth, more in 23 of 24 tags (p < .0001).
- **Is the side bound to the catch? Undecided, for our two programs disagree.** The planned one finds 62.8% by the left side at a break and 59.9% away from it, +2.9 points (95% from −4.2 to +9.9, p = .43). By the letter of the plan that is a side of rolling as such. The second program counts only rolls in which more than half of the usual clicks are missing for 20 s. It finds the reverse, 52.9% against 64.5%, −11.6 points (p = .048).
- **Why they differ** (`catch_why.py`): long breaks are few, 192 rolls, and there the difference hangs on the limit: −0.3 points with the limit at 30% of the clicks missing, −2 at 40%, −11 at 50% (p = .07), and at 60% −10.5 or +2 as whales with few rolls are kept or not. So near short breaks the side is the same as elsewhere. Near long ones it may be weaker, and we do not claim it.

A list of buzzes for these tags would settle it.

## Does it unwind? No

Turns pile up to the left through a dive, about one more in every 19 minutes than to the right. A [fourth plan](../../experiments/right-handed/plan-4.md), frozen in [028b9e0](https://github.com/boris-timofeenko/whales2human/commit/028b9e0fc1495870c9609cffdfbcbf7d3d00bc61), asked if a roll by one side makes the next by the other side more likely, as in a swimmer who feels the turns.

**It does not. If anything the whale runs on:** 56.6% of 1,605 next rolls go by the same side, 53.7% by chance (p = .013). The effect is small, and part of it may be that whole dives lean to one side: with the sides dealt within each dive it is 56.6 against 54.7% (p = .08), and by whale +3.0 points (12 of 18, p = .13). A second program that adds up all turning in blocks of three minutes finds the same sign (r = .07, p < .001). An unwinding of 5 points would have been found in 96% of made-up sets.

## What it may mean

- **The hunt has a handedness.** After going over the left side the whale mostly goes on round, 70% of the time, and comes up by the right one. After the right side it does so in 59%. So hunting whales screw through the water, counterclockwise as seen from behind.
- **The lopsided head** is the first thing to think of. A beam that points a little to one side, or a jaw that closes better on one side, would favor one way round. We have no test of that.
- **Blue whales do the same in their full rolls,** though they have another head and another prey. Friedlaender and colleagues suggest that a whale which rolls left keeps the prey in view of the right eye. At the depths where sperm whales hunt there is little to see, so for them this would have to be another sense.
- **Risso's dolphins turn the other way,** and their heads are lopsided too. So a lopsided head alone does not say which way.
- **It is not a matter of the catch alone.** Away from breaks in the clicks the left side leads as well, 60% (14 of 17 whales, p = .004) and 64.5% in the second program.

**Next decisive test.** Tags from another sea, by the program as it stands. Frozen: more than half of the rolls by the left side in at least 8 of 10 whales. Males of the high north would tell whether it belongs to the kind.

## What to preserve

- The sign of the roll is worth keeping. Averages of its size hide this.
- Full turns are the safest measure of side. They need no zero.

## Limits

- Females and young off one island, spring of 2014 to 2016, some from one family. All dates are spent in this project for other questions, 1, 7 and 10 April 2015 and the dates of 2016 as already scored ones.
- 18 "whales" are 14 names of [S19A](../../SOURCES.md#s19a-retagged-deployment) and 4 tags without a name there. If one of these is a named whale, there are fewer.
- One kind of tag and one way to turn its axes into those of the whale.
- Nothing here is about calls or listeners.

## Credit

Tags and movement: Jacobs and colleagues, [S06](../../SOURCES.md#s06-depth-and-posture). Names: [S19A](../../SOURCES.md#s19a-retagged-deployment). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
