# T-1850 · Do killer whales roll over by one side? No common side shown, vote undecided

**Sperm whales roll onto their back by the left side ([#1838](https://github.com/DenisSergeevitch/whales2human/pull/1838)). For killer whales as a kind no common side is shown, and the vote is undecided:** 46% of the rolls go by the left (95% from 36 to 57%, 16 tags, 298 rolls, p = .52). **The tags differ more than chance allows** (18.3 points against 12.8, p = .005), and neither the place of the tag nor the zero of its roll makes the difference. That was named in the plan without a vote. **A difference between Southern and Northern Residents, seen after the score, has not lasted.** It rested in good part on one bout of spinning in the first minute of one tag, and without the first ten minutes of each record it is 60 against 38% (3 and 12 tags, p = .09).

![Share of rolls by the left side for each tag](../../experiments/orca-side/results/side.png)

2026-12-23 · main vote undecided, own side exploratory · @boris-timofeenko · [#1850](https://github.com/DenisSergeevitch/whales2human/pull/1850) · [Plan](../../experiments/orca-side/plan.md) in [2ed7eb9](https://github.com/boris-timofeenko/whales2human/commit/2ed7eb91d5322964904fe16027c831bfe09bed25), with 8 of 25 files here, power added in [e810f5f](https://github.com/boris-timofeenko/whales2human/commit/e810f5fa7c1a0b21e5aa82c437ce144d03e2cebf) with all of them, both before any side was looked at · [Output](../../experiments/orca-side/results/)

## Why ask

Is a side a matter of all whales, or does each kind have its own? Blue whales roll left in full turns ([Friedlaender and colleagues 2017](https://doi.org/10.1016/j.cub.2017.10.023)), Risso's dolphins spin right ([Visser and colleagues 2021](https://doi.org/10.1098/rsos.202320)). For killer whales we found no report from tags. At the surface, residents were seen to lunge to the right in 75% of cases when foraging, and showed no side when breaching ([Karenina and colleagues 2016](https://doi.org/10.1007/s10071-015-0899-4), of which we read the abstract only). The Northern Residents here lean the same way.

The data are new to this project: 25 tags on killer whales that eat salmon, northeast Pacific, 2009 to 2014, 99 hours of record of which some 82 on the whale, made and shared by Tennessen, Holt, Wright and colleagues.

## The planned vote

A roll over goes from upright (within 45 degrees) to upside down (beyond 135), as for the sperm whales, but below 5 m and not 100 m.

| | By the left side | Tags over half | p |
| --- | ---: | ---: | ---: |
| **Beyond 135 degrees, 16 tags, 298 rolls** | **46% (36 to 57)** | 7 | **.52** |
| Beyond 90 degrees, 19 tags, 522 rolls | 44% | 7 | .23 |
| Deeper than 20 m, 12 tags | 44% | 5 | .31 |
| Second program, 15 tags, 298 rolls | 49% | 7 | .84 |
| First version of the second program, which counts repeated crossings, 18 tags, 491 rolls | 47.5% | 8 | .68 |

A share of 62% like that of sperm whales would have been found in 88% of made-up sets if all tags were alike, and in 62% if they differ by 15 points. The interval reaches a little beyond the 40% that the plan allowed for "no common side", hence "undecided". A left side like that of the sperm whale lies outside the interval.

## A side of its own

Whole dives were dealt out to the tags anew, since rolls of one dive may go together.

| | Spread of the tags | By chance | p |
| --- | ---: | ---: | ---: |
| Beyond 135 degrees | 18.3 points | 12.8 | .005 |
| Beyond 90 degrees | 19.7 | 11.4 | .0002 |
| Second program | 2.3 times chance | | .002 |

**It keeps.** Every other dive against the rest gives r = .72 (13 tags, p = .003), beyond 90 degrees r = .53 (16 tags, p = .02). The first half of the rolls against the second gives r = .50 (p = .04) and .64 (p = .007).

**But much of it hangs on five files, four of them scored.** They end in "m", and @DenisSergeevitch saw that they lean left. The table of the authors says what they are: the Southern Residents, tagged in 2010 and 2014. All others are Northern Residents. Without them:

| Northern Residents alone | Spread of the tags | By chance | p | Every other dive against the rest |
| --- | ---: | ---: | ---: | --- |
| Beyond 135 degrees, 12 tags | 14.8 points | 12.0 | .10 | r = .66, p = .02 |
| Beyond 90 degrees, 15 tags | 16.7 | 10.4 | .001 | r = .45, p = .06 |

So a side of its own for each tag is weakened. It holds within one population for rolls beyond 90 degrees and is not shown beyond 135.

In sperm whales the same test shows no side of their own once three faulty tags are left out (7.4 points against 6.4, p = .12).

## Two populations, two sides? Not shown

Looked at after the score and after the first review (`population.py`), and cut down after the second (`onwhale.py`, on the advice of @siriusfreak). The chance is exact, over all ways to call as many of the tags southern.

| By the left side, beyond 135 degrees | Southern | Northern | Exact p |
| --- | ---: | ---: | ---: |
| As scored | 71%, 4 tags | 38%, 12 tags | .009 |
| Without 10_264m | 64%, 3 tags | 38% | .04 |
| Rolls one way within 10 s count once | 64%, 3 tags | 38% | .04 |
| **First 10 minutes of each record left out** | **60%, 3 tags** | **38%** | **.09** |
| That, the bouts and a better zero together | 58%, 3 tags | 38% | .11 |
| Second program | 70%, 4 tags | 41%, 11 tags | .02 |
| The same without 10_264m | 64%, 3 tags | 41% | .10 |

All ten rolls of 10_264m fall into the first minute of its record. They are one bout of turning to the left, some eight turns, and our rule counted each turn. The four southern tags may be as few as two whales. Both tags of 2014 are southern, so population goes with the year, and with the place: the two were tagged at opposite ends of Vancouver Island ([Tennessen and colleagues 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10183210/)). **What is left is a hint on three or four tags.**

By themselves the northern tags go by the left in 38%, exact p = .048. The second program does not confirm it: 41% on 11 tags, p = .14.

**A shore or a current on one hand** would tie the side to the heading. In the southern whales it is not tied (p = .75). In the northern ones it is a little (p = .04), but the most one-sided of them, 09_237d and 10_256a, go right on every heading (`shore.py`).

**The dull rival: two teams, two ways of making the files.** The heading in the southern files is corrected for the declination of the compass, in the northern ones not. So they passed through different hands. If one team had left and right the other way round in both sensors, the dip of the field would not show it. Two things speak against that. The same instruments, by their numbers in the table, were used on both populations. And two of the southern whales swim along an axis of 138 degrees by the compass, about 155 true. That is the way Haro Strait runs, their home. In a mirrored file it would be the other diagonal. But one of the two, 10_261m, has no scored roll. So this vouches for one of the four scored southern tags, 14_263m. **10_264m does swim along the other diagonal** (45 degrees), and its field is off on the back. So we do not trust it, and the table gives the numbers without it.

## Trying to break it

- **The place of the tag.** A killer whale is far smaller than a sperm whale, and a tag on one flank might turn it. It does not: 5 tags sat on the left flank and 11 on the right, and the lean says nothing about the side (r = .10, p = .72, and −.05 beyond 90 degrees). With the lean taken out the tags still differ (p = .03 and .0003).
- **A crooked zero of the roll.** Taken on the whale, from 0.5 to 5 m and near upright, the zero is within 7 degrees on all tags. With it the spread stays (17.9 against 12.6 points, p = .004). Moved by 20 degrees either way it stays too (p = .005 and .0007). @siriusfreak worked out that random offsets of up to 40 degrees make a spread like ours in less than 0.2% of cases. *(An earlier version called five tags odd, since their roll near the surface was far off. That was the tag floating after it had come off. The five are sound, and `drop.py` left them out for no good reason.)*
- **The start of the record.** Without the first 10 minutes the spread is 16.7 against 11.9 points (p = .009). With bouts counted once and the better zero as well, 16.1 against 11.8 (p = .015).
- **It leans on a few tags.** Without 09_237d and 10_264m the p is about .05, and without 14_263m as well about .25 (recount by @siriusfreak).
- **Faulty axes.** The field of the earth dips by 68 to 72 degrees in all 25 files, right for that sea, also when the whale lies on its back. Only 10_264m is off by 10 degrees there. No file is mirrored between tag and whale. That is now checked on all 25 (10_261m, 11_244b, 11_248a and 11_248b were missing in the first version).
- **Full turns** of 300 degrees need no zero. Alone they are too few to tell the tags apart, 81 on 11 tags (p = .14). They go the same way as the rolls of the same tag (r = .64, p = .016), but in part they are the same rolls counted again, so this says little.
- **One tag.** With each tag left out in turn the largest p is .03, without 14_263m, and .0007 beyond 90 degrees.

## What it may mean

- **A side of the kind and a side of the animal may be two things.** Sperm whales off Dominica have the first and not the second. In killer whales neither is shown for sure.
- Killer whales share prey and hunt in company. A whale that always works on one side of the others, or along one shore, would look one-sided for a day without being so by nature.

**Next decisive test.** Killer whales tagged twice on different days, with names. Frozen: two tags of one whale differ less than tags of two whales, one-sided p < .05 by shuffling names, with at least 8 whales. If not, the side belongs to the day.

## Limits

- **A tag is not a whale.** The table that comes with the data gives sex and population and no names. If a whale wore two tags they count twice here.
- Records last 1 to 8 hours. "Of its own" means for that time.
- Many tags have few rolls. Tags with 5 to 10 rolls can reach 90% by luck, and the test allows for that.
- Left is left by the convention of the tag files, as in #1838. If a file were mirrored in both sensors at once, nobody would see it, and such files would make false differences. The 25 come from two teams, see above.

## What to preserve

- Zenodo 13308835 holds 25 calibrated records of killer whales at 50 samples a second, with a table of catches. It can serve other questions here. After release the tags float for hours, so cut the record there. 11_224b seems to be turned front to back: its pitch rises when it goes down.
- `reduce.py` cuts it from 2.1 GB to about 60 MB.

## Credit

Tags and calibration: **Jennifer B. Tennessen, Marla M. Holt, Brianna M. Wright, M. Bradley Hanson, Candice K. Emmons, Deborah A. Giles, Jeffrey T. Hogan, Sheila J. Thornton and Volker B. Deecke** (2024), Males miss and females forgo, *Global Change Biology*, data of NOAA Fisheries and Fisheries and Oceans Canada, [Zenodo](https://doi.org/10.5281/zenodo.13308835), CC BY 4.0. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
