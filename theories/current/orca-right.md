# T-1869 · Resident killer whales on a side below 30 m lie mostly on the right, held narrowly

**Tagged, fish-eating resident killer whales often swim on their side at depth, and then mostly on the right one.** On 18 tags of 2009 to 2014 the right side holds 71% of the time on a side below 30 m, on 16 of 18 tags. We found this by looking, wrote the prediction down, and opened a table of eleven killer whales tagged in 2020 by another team with other instruments. **There it is 72%, on 6 of 7 whales with enough readings. The prediction held narrowly** (exact one-sided p = .023, limit .025). **The planned second program did not confirm it:** with one voice for each dive it gives 57% over 8 whales, p = .26. Below 100 m the share is 83 and 84%, looked at afterwards. **These are other whales:** the published tables name the wearers of all 25 older tags, 25 different animals, and none of them is among the eleven of 2020. **The question is older than this page.** [Brianna Wright's thesis of 2014](https://mmru.ubc.ca/wp-content/pdfs/ubc_2014_september_wright_brianna_1.pdf) saw a roll to the right in three of four deep feeding dives and called them too few to tell a bias. We read it only after the score.

![Share of the time on the right side by depth, two sets of tags](../../experiments/orca-right/results/side.png)

2026-12-23 · planned prediction held on new recordings, narrowly · @boris-timofeenko · [#1869](https://github.com/DenisSergeevitch/whales2human/pull/1869) · [Plan](../../experiments/orca-right/plan.md) in [7e8e7cc](https://github.com/boris-timofeenko/whales2human/commit/7e8e7cceb6c55dda38b34f29c128de25791c32d2), before the roll of 2020 was looked at · [Output](../../experiments/orca-right/results/)

## Why ask

Killer whales that hunt salmon keep a roll of about 90 degrees for long stretches of some deep dives ([Wright and colleagues 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5319153/)). The paper gives the size of the roll and not its side. [Brianna Wright's thesis of 2014](https://mmru.ubc.ca/wp-content/pdfs/ubc_2014_september_wright_brianna_1.pdf) (page 31) does: the roll in four such dives of Northern Residents was "most often to the right", in three of the four, and one whale changed sides. The sample was held too small to say if there is a right-sided bias as in whales that feed on the sea floor. **So the question was put there, and this page answers it with more dives and with whales of another year.** Those four dives come from the same team and years as our older tags and may be among them. The tags of 2020 are not. Near the surface off Kamchatka, resident killer whales chasing fish lunged on the right side in 75% of first recorded sideways lunges, one for each whale ([Karenina and colleagues 2016](https://doi.org/10.1007/s10071-015-0899-4), of which we read the abstract and the first two pages). [A later study](https://www.nature.com/articles/s41598-021-00635-6) reads that as right side down. Hunting sperm whales go onto their back by the left ([#1838](https://github.com/DenisSergeevitch/whales2human/pull/1838)). We came to the question while we checked the rolls of killer whales in [#1850](https://github.com/DenisSergeevitch/whales2human/pull/1850).

## The prediction and the score

On a side means rolled 45 to 135 degrees either way, read once in 2 s at the peak of jerk, in dives deeper than 30 m. One whale, one voice.

| On the right side, below 30 m | 2009 to 2014, found here | 2020, the vote |
| --- | ---: | ---: |
| **Share of the time on a side** | 71% | **72%** |
| Over half | 16 of 18 tags | **6 of 7 whales** |
| Exact p | .001, two-sided | **.023, one-sided** |
| Rolled 60 to 120 degrees | 77%, 14 of 15 | 77%, 6 of 7 |

The seven whales are A113, D21, D26, I107, I129 and I145 of the Northern Residents and L87 of the Southern. The other four were hardly ever on a side. The outlier, I129, has 17 readings.

**By depth.** This was not in the vote and was looked at in both sets afterwards.

| Depth | 2009 to 2014 | 2020 |
| --- | ---: | ---: |
| 5 to 30 m | 42%, 6 of 15 | 39%, 2 of 5 |
| 30 to 60 m | 51%, 8 of 17 | 71%, 4 of 6 |
| 60 to 100 m | 67%, 14 of 16 | 78%, 5 of 5 |
| **Below 100 m** | **83%, 15 of 15** | **84%, 6 of 7** |

## Trying to break it

- **A crooked zero of the roll** would lean the same way at every depth. It does not. With the zero set by the upright whale above 30 m, the shares are 75% and 73%. Moved by 10 degrees against us, they are 65% and 65% (p = .004 and .08). Moved by 20 degrees, 58% and 49%. But the upright roll is within 10 degrees of zero on all tags, and within 4 in 2020.
- **The place of the tag.** The lean of the tag says nothing about the side (18 tags, r = .19, p = .49).
- **The second program does not confirm the vote.** It gives each dive one voice and takes every whale with a single dive or more: 57% over 8 whales, p = .26. L88 enters there with one dive, I129 with two. With three dives or more a whale it is 72%, 6 of 6 (p = .016), a rule made after the fact. In I107, I145, A113 and D21 most dives go right, in D26 and L87 they are mixed.
- **The start of the record,** when a whale may still shake off the tag: without the first 10 minutes the older tags give 70%, without the first half hour 75%, and below 100 m 85 and 84%.
- **Dates in place of whales** (`dates.py`, after the score). Whales tagged on one day may have hunted side by side. With each date as one voice the older tags give 72% (65 to 78) on 15 dates, over half on 13, exact one-sided p = .0001. The whales of 2020 give 76% (64 to 87) on 5 dates, over half on all five, p = .031. That is the smallest p that five dates can give, so by dates this set alone could never pass the limit of .025.
- **One whale left out:** the largest p is .001 for the older tags and .047 for 2020.
- **Is right really right?** In the older files plus means right side up, so the whale lies on its left: their roll equals atan2(Ay, Az) in all 25, as in `a2pr.m` of the DTAG tools. The files of 2020 were made with the tools of Cade and colleagues, where plus means right side down (`calcprh.m`). We fixed the sign from that code before the score. Afterwards we found it in print: [Cade and colleagues 2021](https://doi.org/10.1186/s40317-021-00256-w) write that their roll is positive toward the right of the animal, and that of DTAG toward the left. What remains is a wrong setting of the axes of a tag, or a sign turned on the way to the table. The authors could rule that out, or a video.

## When they do it

Looked at after the score. **It is the posture at the bottom of a dive,** in both sets alike (`phase.py`, dives deeper than 60 m, bottom means below 85% of the greatest depth):

| On the right, of the time on a side | 2009 to 2014 | 2020 |
| --- | ---: | ---: |
| Way down | 60%, 11 of 16 tags, p = .17 | 59%, 4 of 6 whales |
| **Bottom** | **82%, 15 of 16, p = .0001** | **92%, 6 of 6, p = .03** |
| Way up | 63%, 8 of 13, p = .07 | 57%, 3 of 4 |

At the bottom the whales are on a side for 40 and 35% of the time. Single dives are mostly of one kind: with 20 s or more on a side, 55 and 64% of them are on the right in more than 80% of that time, and only 5 and 2% on the left.

On the older tags the table of the authors also marks dives with a catch (`when.py`).

- **It is not the catch.** In deep dives with a catch 78% of the time on a side is on the right, in the others 69% (81 and 66% by @siriusfreak, who placed all 198 deep dives where we found 164). Within tags the difference is 5 points (12 tags, p = .59). The time spent on either side does not differ within tags (p = .69).
- **It is a posture and not a turn.** Spells of 10 s or more hold 84% right (7,576 s against 1,453), spells under 5 s 68%. The longest on the right lasted 224 s.

So it looks more like the way they search than the way they strike.

## On a side they bend toward the belly, and so do sperm whales

Looked at after the score, on the older tags only (`turns.py`). While a killer whale lies on its right side, its path bends to the left, seen from above. That is toward its belly.

| Mean turn, plus is to the right | Killer whales below 30 m | Sperm whales, the same program, below 100 m |
| --- | ---: | ---: |
| **On the right side,** belly to the left | **−4.4 degrees a second, left on 12 of 16 tags** (p = .0009) | **−0.4, left on 22 of 23** (p < .0001) |
| **On the left side,** belly to the right | +2.0, right on 14 of 16 (p = .005) | **+0.4, right on 23 of 23** (p < .0001) |
| Upright | −0.1, right on 11 of 22 | −0.1, right on 11 of 23 |

**Corrected on 2026-12-23.** The first version found the bend on 16 of 16 tags and none in sperm whales. Our smoothed heading left out the roll, so for a whale on its side a true turn of 30 degrees read as none. @DenisSergeevitch found it and gave the right formula, and our numbers now agree with that recount. With the mended heading the number of tags no longer hangs on the way of measuring: 12 to 14 of 16 or 17 in nearly every variant, from the smoothed axes and from the file alike (`turn_ways.py`), as @siriusfreak had it.

- **Edges of a spell and tilted axes** (`turn_attack.py`). Three seconds and more from the edges the right side gives −3.4 on 12 of 14 tags. The left side gives only +0.4 there, 9 of 11. With the axes tilted by 15 degrees in pitch or roll the right side stays between −3.9 and −4.5. The left side turns round in one of the four cases. So the bend is surer on the right side.
- **Whole bottoms of dives** lean to the left as well (`circle.py`): −2.0 degrees a second, 12 of 14 tags, p = .038, over 111 dives deeper than 60 m. More than one full turn to the left was made in 44 and to the right in 5. A few tags carry most of it, and it was not planned.
- **Sperm whales bend by a tenth of that,** 0.4 degrees a second, but nearly all of them do. A body that bends easier toward the belly than to the side, or lift from a body on its side, would do this in any whale. So the bend may be mechanics and no choice. The preference for the right side is another matter: sperm whales do not have it.

## What it may mean

- **It goes with depth.** The bottom is below, the light above. On its right side a whale has the left eye up and the right one down, and turns its jaw and its sound beam by a quarter. Which of these matters, the records cannot tell. Sight is not the first guess at that depth. In the nearby Strait of Georgia light falls to 1% of that at the surface within 4 to 23 m in summer ([Loos and colleagues 2017](https://doi.org/10.1139/facets-2017-0074)), so little can be left at 100 m, where the side is strongest. No light was measured where these whales swam.
- **Not all toothed whales do it.** Sperm whales off Dominica are on a side for 45% of the time below 400 m, and as often on the left as on the right (49%, 23 tags). They seem to take the sides in turn: at the bottom of their dives 19 of 20 tags lie between 46 and 54% right, and after a spell on one side the next one is on the other in 61% of 6,104 cases (over half on 22 of 23 tags, `sperm_rock.py`). One kind rocks from side to side, the other keeps to the right.
- The difference between Southern and Northern Residents of #1850 is about how they roll over, not about how they lie. Here both go right.

**Others lie on the right too, in other places.** Bottlenose dolphins that feed at the sea floor turn right side down in 99.4% of cases ([Kaplan and colleagues 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6894562/)). Finless porpoises did so in every catch at the surface where it was seen ([study of 2021](https://www.nature.com/articles/s41598-021-00635-6)). Narwhals showed no side ([study of 2007](https://pmc.ncbi.nlm.nih.gov/articles/PMC2238733/)). So a right side is no surprise among toothed whales. A right side at depth was hinted at by Wright in 2014 on four dives. What this page adds is the size of the bias on 18 whales, that it held on whales of 2020, that it grows with depth, and that sperm whales do not share it.

**Next decisive tests.** The turn toward the belly on tags that were not used here: left on the right side, one-sided p < .05 over whales. And killer whales that eat seals or herring, or live elsewhere. Frozen: the same measure below 30 m, at least 8 whales, one-sided p < .05 for the right. If it fails there, it belongs to salmon hunting in this sea and not to the species. And the authors can settle the sign with one look at a video.

## Limits

- The p of the vote is just under its limit, over seven whales.
- The older files name no whales, but the publications do, by the name of the deployment: 20 Northern Residents in [Wright and colleagues 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5319153/), Table 1, and five Southern Residents in [Holt and colleagues 2021](https://www.frontiersin.org/articles/10.3389/fmars.2020.582182/full), Table 1. @siriusfreak found this first, and we looked it up again. All 25 differ, so here a tag is a whale. None is among the eleven of 2020. L88 had worn a tag in 2010 too, but that record is not in this archive. The animals of 2020 are new, yet they come from the same two populations and waters, and kin may be among them.
- Both sets are fish-eating residents off British Columbia and Washington.
- Records of a side in shallow water are few, and there single whales lie far to one side or the other.

- **Recount.** @siriusfreak reproduced the vote and the depth table of 2020, the bottom phase and the long spells from the files with a program of their own. For the older tags they count 8,155 windows where we have 8,172, and at 5 to 30 m 43% on 7 of 15 tags where we have 42% on 6. @DenisSergeevitch gets our 8,172.

## What to preserve

- A bias that grows with depth in two sets rules out most faults of a tag.
- `case_study_1_data.csv` gives the names of the whales that `case_study_2_data.csv` lacks, by the start of each dive.

## Credit

Tags of 2009 to 2014: **Jennifer B. Tennessen, Marla M. Holt, Brianna M. Wright and colleagues**, [S1850K](../../SOURCES.md#s1850k-killer-whale-tags). Tags of 2020: **Evan Sidrow and colleagues**, [S1869P](../../SOURCES.md#s1869p-killer-whales-of-2020). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
