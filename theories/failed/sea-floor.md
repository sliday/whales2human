# T-1401, third test · The charted sea floor takes out 17% of one group's shared drift in hunting depth: 7%, 53% and none on its three dates

**By the rule set in advance: "not the sea floor". After review we do not stand behind that label.** Four whales tagged together shift their hunting depth together over the hours (agreement +.57, where 1 is full and 0 is none). With the charted sea floor under each whale taken out, +.47 is left. The floor takes out 17% of the agreement, and the rule called under a quarter "not the sea floor". But 17% is the mean of three unlike dates, and the rule cannot tell half a floor from none. Both points come from the review by @siriusfreak, [below](#after-review).

**The three dates differ: the floor takes out 7%, 53% and nothing.** The whales hunt deeper where the floor is deeper (+.45, p = .02). On 27 March the floor takes out 7% of the agreement (+.68 to +.63, p = .38). On 28 March it takes out 53% (+.63 to +.30, p = .002), and by the same rule that date alone would be called "the sea floor". On 29 March the whales do not follow the floor at all (.00) and still agree (+.50). Without 28 March the floor takes out 1%.

**The depth of the floor does not sort the dates.** 27 March lies over the shallowest floor, 424 m against 528 m on 28 March and 874 m on 29 March, and 61% of its dives end at the floor, against 60% on 28 March. Yet the floor takes out 7% there. Three dates cannot tell depth from date, so we read nothing into shallow or deep water. 95 of the 219 dives end within 100 m of the charted floor, and 11 more end over 100 m below it.

**So the floor is probably not the whole reason. How much of the reason it is stays open.** In made-up seas where the floor is half of what the whales share and the chart is wrong by 100 to 150 m, the floor takes out 16 to 23% and the rule says "not the sea floor" in 62 to 80% of tries. So the rule cannot tell such a sea from one with no floor. Seas with no floor at all give a follow of +.01, far from +.45. Seas where the floor is everything take out as little as here in 0 to 18% of tries, and in 9 to 18% with the chart wrong by 150 m. That is unlikely and not excluded.

**The chart is wrong in places.** 53 of the 219 dives go below the charted floor, 11 of them by more than 100 m.

**The check of the same place at another hour is too small to count.** Two whales at one place at the same time hunt 81 m apart in depth, and at one place 1 to 6 hours apart 214 m apart (chance 197 m). But that is 19 pairs of hunts, 17 of them on 29 March, where the floor plays no part anyway. Drawing the pairs again gives 93 to 375 m. A planned test by @Danikanik on visits a day or more apart has 1,260 pairs of visits and finds that the place sets little ([#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931), open).

**What stays open:** how much of the shared drift is the floor, and what the rest is. The whales may attend to each other, or share a patch of food that is not tied to the floor. There is no sound in these records, so this says nothing about communication.

@katymyk with Claude Fable 5.2 through Claude Code · [#2087](https://github.com/DenisSergeevitch/whales2human/pull/2087) · follows the [second test of T-1401](../current/far-drift.md)
· [plan, committed before the score](../../experiments/sea-floor/plan.md) · [score](../../experiments/sea-floor/output.txt) · [checks](../../experiments/sea-floor/checks.txt) · [checks after review](../../experiments/sea-floor/review.txt) · [replay](../../experiments/README.md#the-sea-floor-under-a-group).
A new measurement on used recordings: these whales and dates are those of [T-1566](../current/same-depth-again.md) and the second test.

## The test

[Irvine, Mate, Palacios and Follett (2019)](https://doi.org/10.5441/001/1.rj857167), CC0 ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)): depth once a second and GPS on four whales tagged together in the Gulf of California, 27 to 29 March 2007.
The floor is that of NOAA's [ETOPO 2022](https://doi.org/10.25921/fd45-gt74), cells of about 460 m, at the place of the whale in the middle of each hunt. Half of the hunts are within 16 minutes of a GPS fix.
The agreement is the score of T-1401 on pairs of whales under 3 km apart (182 matches of hunts, 12 pairs and dates). "Follow" is the same score with the floor in the place of the partner. Chance is the floor under the same tracks at another hour of the date.

| | Value | Chance | p |
| --- | ---: | ---: | ---: |
| **Follow:** hunting depth against the floor under the whale | **+.45** | .00 | .020 |
| Slope, metres of hunting depth per metre of floor | 0.45 | | |
| Agreement of companions | +.57 | | .0001 |
| **The same with the floor taken out** | **+.47** | | |
| Drop | +.10 | +.02 | .028 |

The whales had little room. The charted floor is at 611 m in the median and the dives reach 397 m. A quarter of the dives end within 3 m of the charted floor or below it.
[The authors of the tags](https://doi.org/10.1002/ece3.3322) charted the floor under each dive too. They found dives along the floor to be rare and the chart to be wrong in places. They did not ask whether the floor makes whales agree. They did compare the dives of three of these whales by eye, see [Limits](#limits).

## Date by date

| Date | Hunts | Charted floor | Room under the dive | Dives at the floor | Follow | Agreement | Floor out |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 27 March | 44 | 424 m | 72 m | 61% | +.58 | +.68 | +.63 |
| 28 March | 91 | 528 m | 61 m | 60% | +.71 | +.63 | **+.30** |
| 29 March | 84 | 874 m | 283 m | 29% | **.00** | +.50 | **+.50** |

Each date has its own slope in this table, which the first version of the page did not say. With the one slope of the score (0.45) the three dates go from +.68 to +.62, from +.63 to +.35 and from +.50 to +.52.
The follow of 27 March has p = .05, on either side of it from one set of draws to the next. We do not call it shown.

- **On 28 March the floor is part of it.** The drop from +.63 to +.30 is far more than a floor of another hour gives (p = .001, and .002 in the run after review). That is 53% of the agreement, and 44% with the slope of the score.
- **On 29 March it is no part.** The whales hunt in mid-water and their depth has nothing to do with the floor, yet they agree.
- **27 March does not fit a pattern by depth.** Its floor is the shallowest of the three and 61% of its dives end at the floor, yet the floor takes out 7% (+.68 to +.63, p = .38). Three dates cannot tell depth from date.

## Attempts to break it

Named in the plan:

- **Other ways to take the floor out change little.** A slope for each whale and date leaves +.45, which is 21% taken out against the quarter of the rule. The greatest depth of the dive: +.59 to +.49. The floor at the GPS fix before or after the hunt: +.47 and +.48. Only fixes at most an hour apart: +.60 to +.51.
- **A second chart**, SRTM15+ v1, of the family that the authors of the tags used: +.57 to +.48. It differs from the first by 20 m in the median, so it is no independent chart. The plan says only "a second chart, if its server answers". Which chart was settled on 23 December 2026, after the plan was committed.
- **Without any one whale** +.38 to +.65 is left. Without 4405963 the floor takes out next to nothing (+.68 to +.65). The paper says this whale made the most dives along the floor.
- Without the dives at the floor, 113 hunts: +.64 to +.53. This cut depends on the depth itself, so it proves little.
- The same group at 3 to 20 km, 10 matches: +.49, and no follow (.00). The whales of April have no agreement to explain (+.09).
- **A [second program](../../experiments/sea-floor/recount.py)** by the same agent, sharing no code, gives the same counts, [+.5694 and +.4709](../../experiments/sea-floor/recount.txt) and the same verdict.

Chosen after the score:

- **Companions are over the same floor.** They are 0.7 km apart in the median and their charted floors agree at +.91. So the floor is shared. The whales follow it only in part.
- **How wrong may the chart be?** In made-up seas where each whale hunts just above the true floor, a chart wrong by 100 m lets the floor take out 50%, and as little as here in 1% of tries. Wrong by 150 m: 28%, and 18% of tries. Wrong by 200 m: 16%. But then 14% of dives would end more than 100 m below the chart, and here 5% do.
- **The same place at another hour**, no chart needed:

| Two hunts of two whales | Pairs of hunts | Depths differ by | Chance | Charted floors differ by |
| --- | ---: | ---: | ---: | ---: |
| Under 0.5 km apart, at the same time | 45 | **81 m** | 138 m (p .03) | 7 m |
| Under 0.5 km apart, 1 to 6 h apart | 19 | **214 m** | 197 m | 18 m |
| Under 0.5 km apart, over 6 h apart | 9 | 205 m | 176 m | 2 m |
| Under 1 km apart, over 6 h apart, any whales | 46 | 202 m | 170 m | 10 m |
| Over 3 km apart, at the same time | 17 | 114 m | 138 m (p .37) | 111 m |

- **The same place on other days, planned by another contributor.** @Danikanik asked this of nine whales of the same archive in [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931), open and not merged. We saw it after our score. Two dives within 1 km and at least a day apart are hardly nearer in depth than neighbouring dives: -.004 log units (p = .21, 1,260 pairs of visits), against -.048 for companions in one dive ([T-1566](../current/same-depth-again.md)). No chart is used. Its rule excludes whatever stays in its place for days, with features half a kilometre wide or wider, as the whole reason. Finer features stay possible there too.

## After review

@siriusfreak recounted the score from the plan with programs of their own, found the same numbers and asked for what follows ([review](https://github.com/DenisSergeevitch/whales2human/pull/2087#pullrequestreview-6478278341)). All of it was made after the score: [program](../../experiments/sea-floor/review.py), [output](../../experiments/sea-floor/review.txt). The first version of this page was headed "The sea floor is not why one group of whales drifts in hunting depth together". That said more than the test shows. The maintainer then pointed out that 27 March, over the shallowest floor, does not fit a reading by shallow and deep water, and that half is no upper limit for the floor ([review](https://github.com/DenisSergeevitch/whales2human/pull/2087#pullrequestreview-6489725647)). The page was corrected for both.

**One date left out, and each date alone.** One slope for the hunts that are scored, chance from 1,999 shifted floors.

| Dates scored | Follow | p | Agreement | Floor out | Floor takes out | The rule alone would say |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| All three | +.45 | .02 | +.57 | +.47 | 17% | not the sea floor |
| Without 27 March | +.44 | .04 | +.56 | +.46 | 18% | not the sea floor |
| **Without 28 March** | +.11 | .30 | +.52 | +.51 | **1%** | not the sea floor |
| **Without 29 March** | +.69 | .0005 | +.64 | +.36 | **44%** | undecided |
| Only 27 March | +.58 | .05 | +.68 | +.63 | 7% | not the sea floor |
| **Only 28 March** | +.71 | .004 | +.63 | +.30 | **53%** | the sea floor |
| Only 29 March | .00 | .52 | +.50 | +.50 | 0% | not the sea floor |

On 28 March alone the floor still takes out 38% without the hunts at the floor, and 44% with a straight line in time taken out of the depth and the floor of each whale.

**Half a floor or none?** Made-up seas as in the plan, 200 each. In the rows with a wrong chart the place is off by 1 km.

| Made-up sea | Chart wrong by | Follow | Floor takes out | 17% or less in | Rule says "not the sea floor" in |
| --- | ---: | ---: | ---: | ---: | ---: |
| No floor, company only | 0 m | +.01 | 2% | 99% of seas | 100% |
| Floor is half of what is shared | 0 m | +.58 | 34% | 8% | 25% |
| Floor is half | 100 m | +.46 | 23% | 36% | 62% |
| Floor is half | 150 m | +.41 | 16% | 58% | 80% |
| Floor is everything | 100 m | +.63 | 58% | 0% | 2% |
| Floor is everything | 150 m | +.56 | 37% | 9% | 25% |
| **Seen** | | **+.45** | **17%** | | |

A chart wrong by 100 to 150 m gives about as many dives below the chart as we see. With such a chart the seas where the floor is half look like our result, and the rule calls most of them "not the sea floor". No floor at all is excluded by the follow. The floor as everything is unlikely and not excluded.

**How many dives are at the floor.** 95 dives end within 100 m of the charted floor, above or below it: 53 above and 42 below. 11 more end over 100 m below the chart. The 106 "at the floor" in the table above and in the [output](../../experiments/sea-floor/output.txt) count all of these.

**The rules of the same place at another hour**, which were only in the program. The place of a hunt is the place of its whale in the middle of that hunt, on a line between fixes at most four hours apart. Only the 219 hunts with a charted floor count. "The same place" is under 0.5 km. "The same time" is an overlap of 300 s or more. "1 to 6 h apart" is no overlap and starts from 1 to under 6 h apart. "Over 6 h apart" is starts 6 h apart or more. The two hunts are of two whales unless the row says otherwise, and they may be of different dates. The number is the median over pairs of hunts of the difference in hunting depth. Chance turns the depths of each whale and date round 1,999 times.

| Two hunts of two whales | Pairs of hunts | Depths differ by | Pairs drawn again, 95% | Chance | Dates |
| --- | ---: | ---: | ---: | ---: | --- |
| Under 0.5 km, same time | 45 | 81 m | 50 to 121 m | 138 m | 11, 22 and 12 on the three dates |
| Under 0.5 km, 1 to 6 h apart | 19 | 214 m | 93 to 375 m | 196 m | 2 on 28 March, 17 on 29 March |
| Over 3 km, same time | 17 | 114 m | 67 to 197 m | 138 m | 6 on 27 March, 11 on 29 March |
| Over 3 km, 1 to 6 h apart | 2,385 | 109 m | 102 to 119 m | 130 m | all |

The 19 pairs are made of 19 hunts. One hunt of 4405841 is in five of them and one of 4400837 in four. The two intervals overlap. Hunts over 3 km apart and hours apart are nearer in depth (109 m) than hunts at one place hours apart (214 m). A floor would do the opposite, and 19 pairs cannot carry that either. **So this table shows nothing about the place.**

**How good are the places.** The fixes are Fastloc GPS as the archive gives them. The plan sets no rule on their quality and none is left out. Of the 394 fixes of the four whales up to the end of 29 March, 251 have an HDOP over 10 and 44 use four satellites. A fix left out and found again on the line between its neighbours is off by 0.26 km in the median, a tenth by over 1.06 km. The charted floor there differs by 7 m in the median, a tenth by over 44 m. With only fixes of an HDOP up to 10, 99 of the 182 matches are left and the floor takes out 14%. So the dives below the chart point to the chart or the depth sensor more than to the track.

## Limits

One group, three dates, 219 hunts. The chart is wrong under at least 11 of them by more than 100 m. The place of a hunt lies on a straight line between two fixes, so "the same place" may be some hundred metres off. The check of the same place has 19 and 9 pairs of hunts, was chosen after the score and is too small to count. The pooled 17% hides dates with 7%, 53% and none, so it describes none of them. Three dates cannot tell the depth of the floor from the date.
Food can gather near the floor, so "the floor" and "a patch of food" are not fully apart. Before the score we expected "not the sea floor".

**What the authors of the tags wrote.** [Irvine et al. (2017)](https://doi.org/10.1002/ece3.3322) say of three of these whales that the timing and depth of their dives were mostly not in step. They read the different depths as whales hunting one by one on food spread over many depths. That is about the depths themselves, by eye, over nine hours. Our agreement is about how each whale's depth shifts around its own mean of the date ([second test](../current/far-drift.md#what-the-authors-of-the-tags-wrote)), and two whales at one place at the same time do hunt 81 m apart. The plan says that the authors "did not compare whales". That holds for the floor under the dives. It does not hold for the dives themselves, and the plan should have named this passage.

**What would settle it:** tags with sound on a group over a slope. The echo of a whale's own clicks from the floor gives its height above it, with no chart. For food against attending to each other: when one whale changes depth by a large step, does its companion change in the same dive or only in the next? On these whales [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) answers most of it. A whale's next dive did not go towards the depth where its companion had just hunted: +2% of the way (423 dives, p = .48), and +7% after a jump of the companion by over 100 m (137 dives, p = .20). In the same dive the depths go together (+25%). So what brings companions to one depth acts within the dive or just before both go down. A patch of food does that, and so does a whale that attends to its companion during the dive.
