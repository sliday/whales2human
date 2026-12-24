# T-1326 · Does a whale stay up longer while its companion still clicks below?

**No. If anything its stay is shorter.** A sperm whale comes up after a hunt while its tagged companion still clicks below. We bet that it
would wait. On ten dates such stays were 1.2 minutes *shorter* than stays begun beside a silent companion (95% range 0.3 to 2.0).
A usual one lasts about nine minutes. Both comparisons fixed in advance agree (p = .009 and .018), so the bet is lost.

**"Shorter" is a lead, not a finding.** It fails our own rule without 2015-03-19, without stays over 18 minutes, and once depth records
fill the holes in the click lists. *Added 2026-12-22:* four other whales with depth records did not repeat it, +0.2 minutes (−0.5 to +0.9), see
[T-1656](shorter-rest.md) in [#1656](https://github.com/DenisSergeevitch/whales2human/pull/1656).

**It need not be the clicks, and these dates cannot tell.** A companion that still clicks hunts on for another 16 minutes (median). A silent one is mostly up
already or comes up within minutes of the whale. So the timing changes along with the sound. Stays with like timing are too few to separate the two:
28 pairs, 21 of them from one date, give +0.2 minutes (−2.0 to +1.5).

@gulldan with Claude · [#1326](https://github.com/DenisSergeevitch/whales2human/pull/1326)
· [plan and definitions](../../experiments/companion-wait/plan.md)
· [first commit, before any score](https://github.com/gulldan/whales2human/commit/362dd441c8157e26bf75c5cb4ba2b41161293467)
· [replay](../../experiments/README.md#waiting-for-a-companion). Output: [score](../../experiments/companion-wait/output.txt),
[depth check](../../experiments/companion-wait/surface_time.txt), [second program](../../experiments/companion-wait/recount.txt),
[after the score](../../experiments/companion-wait/after_score.txt). Exploratory. Every date had been used in this repository before.

## The bet

A whale at the surface may hear that the other is still hunting. [Whitehead (1996)](https://doi.org/10.1007/s002650050238) suggested
that an adult puts off its dive while a calf is near and no other adult is up. We did not find a test of that. The one study we found that compared single
stays with company, [Papastavrou and others (1989)](https://doi.org/10.1139/z89-124), counted only whales alongside and saw no significant change.

For each stay we noted which tagged companions clicked in the two minutes before the whale came up. Then we took two stays by one
whale, begun with different shares of companions clicking. How often is the one with more clicking the longer? With no reaction the answer is not
exactly one half, so chance is measured twice: with the whale's own stays in the same order but starting from another one, and with its clock moved by 10 minutes to 2 hours.

## What happened

| Date | Stays | All companions click / all silent | Share | Chance |
| --- | ---: | ---: | ---: | ---: |
| 2002-09-11 Gulf of Mexico | 10 | 2 / 7 | .65 | .60 |
| 2010-08-10 Azores | 14 | 5 / 4 | .46 | .53 |
| 2010-08-16 Azores | 30 | 10 / 10 | .40 | .53 |
| 2014-04-29 Dominica | 11 | 5 / 3 | .43 | .43 |
| 2015-03-02 Dominica | 10 | 0 / 6 | none | |
| 2015-03-19 Dominica | 39 | 11 / 2, and 10 with some clicking | .29 | .50 |
| 2015-03-31 Dominica | 9 | 1 / 6 | .00 | .62 |
| 2015-04-01 Dominica | 14 | 6 / 6 | .31 | .48 |
| 2018-05-20 Dominica | 15 | 7 / 7 | .29 | .54 |
| 2021-08-03 Azores | 13 | 9 / 2 | .20 | .40 |
| **All, 23 tags** | **165** | **56 / 53** | **.35** | **.52** |

The remaining 46 stays have no clear cue. Of the 18 tags that can be compared twelve lie below one half, four above, two on it. (Two whales wore two of these tags each.)
By the [plan's rule](../../experiments/companion-wait/plan.md#decision) this reads "the prediction failed and the opposite is a lead".
A second program, written from the plan alone, gives the same counts, share and p.

**No sign of waiting.** Of 49 stays begun beside companions with clicks still to come, 16 lasted until one of these stopped (33%, by chance 38%) and 4 until one came up (8%, by chance 17%).
With the seven begun just after a companion's last click it is 23 of 56, 41% both in fact and by chance. Counted after the score.

## Clicks, or the companion's timing?

Chosen after the score. We tried dozens of splits, so a low p here proves little. *In step* means that a companion came up within five minutes of the whale, before or after it.

| Its companions were | Stays | Nearest coming up of one | Against its own middle stay | Over 15 min |
| --- | ---: | ---: | ---: | ---: |
| all clicking | 56 | 15 min away | −0.4 min | 2 |
| all silent, none in step | 23 | 7 min away | −0.3 min | 0 |
| all silent, one in step | 30 | 2 min away | +0.8 min | 6 |

The click lists miss some hunts and rests, so we filled in those of ten tags from their depth records. That adds ten stays, three of them over an hour.
Minutes by which stays are longer (+) or shorter (−), their 95% range and both p:

| Compared | Click lists, as scored | Lists filled in with depth | Depth for both whales, 58 stays |
| --- | --- | --- | --- |
| more companions clicking (the plan) | **−1.2** (−2.0 to −0.3), .009 / .018 | **−0.8** (−1.5 to +0.3), .038 / .187 | **+0.3** (−1.5 to +1.6), .76 / .31 |
| the same, no stay in step | **−0.6** (−1.3 to +0.4), .085 / .58 | **−0.4** (−0.9 to +0.5), .12 / .66 | **+0.2** (−2.5 to +2.7), .83 / .26 |
| the same, timing alike | **+0.2** (−2.0 to +1.5), .86 / .79 | **0.0** (−2.0 to +2.7), .95 / .83 | 8 pairs of stays by one tag |
| one in step, all stays beside silent companions | **+1.0** (+0.4 to +3.5), .016 / .001 | **+0.8** (−0.2 to +3.3), .19 / .10 | 12 pairs by three tags |

- **With the timing alike nothing can be told.** *Alike* means that in both stays the nearest coming up of a companion was equally far away and on the same side, within five minutes.
  Only 28 of 164 pairs pass, and they disagree: 21 from 2015-03-19 give −1.5 minutes (−4.2 to +1.2), the other seven +1.4 (−1.1 to +3.8). Nor need that companion be the one that clicked.
  Our first version of this row was unfair. All stays 5 to 15 minutes from a companion's gave −0.3 minutes (−1.8 to +0.8), and +0.8 on seven pairs with depth for both whales.
  But there the clicking companion came up *after* the whale in 23 of 27 stays, the silent one in 3 of 23.
- **Company may make a stay longer. That is not shown either.** The last row fails once the lists are filled in. With three minutes instead of five it fails as scored (p = .17 and .02) and just passes filled in (.050 and .034), with ten nothing is left.
  Filled in, 11 of the 15 stays over 15 minutes began in step, against 5.3 by chance (p = .001). But six of them are one pair on 2015-03-31, and the 11 are only seven occasions, against 4.7 (p = .31).
- **Clicks on both lists fit two whales in step.** Fifteen stays begin or end on clicks that two tags list. The 13 with a clear cue all have a silent companion, began in step and run 1.7 minutes over the whale's own middle.
  Eleven also ended in step, on shared clicks that open the next hunt. But they are only seven rests, most of them counted from both whales.
- **One planned check speaks for the clicks, weakly.** A climbing companion is silent but not up yet. Stays beside it were longer than beside a clicking one, which wins only .33 of pairs (.53 by chance, p = .035 and .032),
  but no longer than beside one up for a while, .52 (.56). If company made stays long, a companion about to arrive should. Both checks could only have shown a large difference.
- **Others find pairs in step on these dates.** Most pairs hunt in the same minutes ([T-1351](../current/hunt-together.md)), though their clicks show no adjusting from dive to dive ([T-1357](stay-in-step.md)).
  By depth, when both were up, a companion left within ten seconds of the whale in 8 of 23 dives ([#1384](https://github.com/DenisSergeevitch/whales2human/pull/1384), open when we wrote this).
  But on 2015-03-19, which weighs most here, two pairs hunt at opposite times.

## Every planned check

The same score with one thing changed. The share is below chance in every row. *No* means that p is above .05 in at least one comparison, not that the difference is gone. All rows reuse the same stays.

| Changed | Share (chance) | p | Both p ≤ .05 |
| --- | ---: | ---: | --- |
| Stays read from depth, ten tags, 54 stays | .35 (.54) | .054 / .172 | no |
| Without stays on clicks two lists share | .41 (.51) | .157 / .191 | no |
| Only stays up to 18.2 min, a [published limit](https://doi.org/10.3389/fmars.2022.914397) for a rest between hunts | .38 (.51) | .070 / .097 | no |
| Silences of an hour or more counted as the longest stays | .41 (.51) | .110 / .166 | no |
| Without 2015-03-19 | .37 (.53) | .039 / .079 | no |
| Only after hunts of like length | .36 (.51) | .043 / .053 | no |
| Minutes of silence instead of minutes at the surface | .41 (.51) | .135 / .193 | no |
| Azores alone | .38 (.51) | .230 / .212 | no |
| Dominica alone | .30 (.52) | .011 / .021 | yes |
| Clocks measured from shared sounds | .29 (.51) | .008 / .010 | yes |
| Without any other one date | .33 to .36 | .044 or less | yes |
| With 2003-09-10, a week of active trials on tagged whales. Its [clock](sonar-on.md#the-new-clock-for-10-september-2003), by @tutaf, is likely, not certain | .36 (.53) | .009 / .019 | yes |
| Minutes above the middle of the whale's earlier stays | .26 (.53) | < .001 / < .001 | yes |
| Companions read 4 / 7 min later | .28 (.50) / .29 (.46) | .001, < .001 / .020, .003 | yes |
| Any companion clicking against none | .34 (.53) | .010 / .029 | yes |
| Silence judged without the companion's next click | .36 (.53) | .006 / .017 | yes |
| Companions read over 1 / 3 min | .31 (.52) / .36 (.53) | .001, .001 / .015, .046 | yes |
| Hunts split by 7 min of silence | .35 (.52) | .009 / .016 | yes |
| Climb and descent at 1.2 / 1.6 m/s | .29 (.53) / .34 (.51) | .001, .001 / .008, .013 | yes |
| 2010 clocks moved by −5 / +5 min | .31 (.51) / .36 (.52) | .002, .002 / .015, .029 | yes |

- **What came before.** The *hunt* before a stay was longer in .61 of pairs when more companions clicked (.50 by chance, p = .090 and .102). The *stay* before shows nothing, .51 (.47).
- **sw15_078d and its clock.** [T-1229](../../experiments/companion-stop/plan.md#exact-definitions) never paired this tag with a or b, because the record of c, which links them, skips 9 to 17 seconds.
  Here all four share one clock. The cue looks at two minutes of clicks, so seconds hardly matter: with d and the later record of c moved by 20 seconds either way no cue changes.
- **Our estimate leans towards "shorter".** Against depth it makes the stays beside clicking companions 0.7 minutes too short and those beside silent ones right. That may be a part of the 1.2.
  With the stays read from depth ten tags give −1.5 minutes (−3.7 to +0.3). With the companions read from depth too it is +0.3 (−1.5 to +1.6, last column above), on 43 pairs of stays.

## Single stays that do not fit

- **Two stays beside a clicking companion were long.** On 2015-04-01 a whale stayed 19 minutes by depth. Its companion came up nine minutes after it and the two left within a minute of each other, just what we had bet on.
  On 2010-08-16 one stayed 31 minutes, but its companion had come and gone a quarter of an hour before it left.
- **The longest scored stay, 54 minutes on 2021-08-03, looks like taking turns.** The two whales climbed side by side: 19 of the last 20 clicks before the stay are on both lists, and the whales' own depths at them agree to half a metre.
  One went down again after eight minutes and hunted for 36. The other stayed up and began to click ten minutes after that hunt. Our cue is read when a whale comes up, so it calls this stay silent.
  Without it the score is .36 against .52 (p = .015 and .032).

## What this does not say

- **Not that nobody ever waits.** Six more silences of over an hour began beside clicking companions, two beside silent ones. The plan left them out, because they can hide a hunt. None of the six has a depth record. Where there is one, 9 of 11 such gaps hid no dive.
- Not that the clicks do nothing. One weak check speaks for them, none settles it.
- Nothing about food. On a good patch whales may hunt longer and rest less. Then a companion still clicks and the stay is short, though nobody listens.
- Nothing about calves, which Whitehead's idea needs, about untagged companions, or about what the listener heard and from how far. [T-2511](calf-guard.md) looked at dives beside a calf in photographs and saw no sign of waiting within 60 s in groups of two or three. That reading was chosen after the score.
- Twelve of the 23 tags have no depth record. An eleventh record exists, of sw15_061c, which the plan and the two depth columns overlook. With it the stays read from depth give .35 again (59 stays, p = .053 and .166).

## What would settle it

New dates with a depth record on both whales, and a comparison that holds the timing still. That is hard. By depth, 95% of clicking companions were below 504 m, at least six minutes from the surface,
and 95% of silent ones above 325 m, under four. The nearest we can think of: stays begun in the last minutes before a companion's last click against stays begun in the first minutes after it.
The sound changes at once, the timing by minutes only. This tests what a whale heard when it came up, not what it hears later.

**Any sound tested against time at the surface has this problem:** the companion's timing may answer in its place. These ten dates are used up for this question.

Data: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and the tag teams, no licence stated, read for local analysis, no rows included.
[S06](../../SOURCES.md#s06-depth-and-posture), Jacobs and colleagues, CC BY 4.0, depth only. Clocks as in [T-1229](../current/companion-stop.md).
