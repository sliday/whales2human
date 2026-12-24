# T-1632 · What the tagged whales were doing, second by second

**A table of behaviour for all 27 tag files of [S06](../../SOURCES.md#s06-depth-and-posture): 187.5 hours, 14 dates (11 encounters if dates up to 3 days apart are joined).** Dive phases, vertical rest and lying level at the surface can be used, with the limits below. Social behaviour cannot be read from it. Two faults of the recordings matter to other pages: **seven recorders ran before they were on a whale**, and **nine tags seem to have moved on the whale**, in 31.6 hours marked here.

This is data, not a finding. No sound or coda table was used to make it, and it says nothing about calls. The labels come from depth, gravity and compass. There was no video, so the names are candidates. We [compared them with sound](#checked-against-sound-22-december-2026) afterwards.

[Table](bouts.csv) · [times on the whale](deployments.csv) · [expected output](output.txt) · [blind answers](blind.csv) · [replay](../README.md#behaviour-labels)

## The files

[bouts.csv](bouts.csv) has one row for each stretch in which no label changes, 4,099 rows. Written out again it equals the labels of each of the 674,861 seconds. [Checksum](bouts.sha256).

| Column | Meaning |
| --- | --- |
| `tag`, `start_s`, `end_s` | Seconds from the start of the sensor file. `end_s` is not included. |
| `phase`, `behaviour` | Method A: rules on depth and posture. **Use these.** |
| `phase_b`, `behaviour_b` | Method B: a second opinion. Where it differs, the second is uncertain. `phase_b` uses depth alone. |
| `tag_position` | `ok` (143.6 h), `moved` (31.6 h) or `unknown` (12.3 h). See [below](#where-the-tag-moved-on-the-whale). |

A second is a sample number divided by the rate. The records of 091a and 078c [skip some seconds](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off), so they drift against other clocks.

**Corrected in review, 22 December 2026.** The first version applied the 30 s minimum of `level_at_surface` before it took out seconds in which the whale rolled or tipped over. That left 60 pieces shorter than 30 s, 727 seconds in all. They are now `unlabelled`. No other label and no blind window of this label changed, and the build stops if a stretch is shorter than its minimum.

## What each label is good for

Agreement is the overlap of the two methods (Dice), averaged over dates. Chance is the same after shifting one method by 5 to 20 minutes.

| Label | Rule | Agreement, lowest date | Chance | Good for | Not for |
| --- | --- | --- | --- | --- | --- |
| `surface` | Shallower than 5 m, or a dip under 10 m | .98, .95 | .19 | Time at the surface | Breaths |
| `shallow` | A dive of 10 to 200 m | .88, .63 | .28 | Separating short dives | |
| `descent` | Dive of 200 m or more, until the first upward pitch | .85, .72 | .06 | Splitting deep dives, in minutes | The exact second of change |
| `bottom` | Between descent and ascent | .88, .47 | .51 | Splitting deep dives, in minutes | **Feeding**, which is not shown here |
| `ascent` | From the last downward pitch | .86, .76 | .04 | Splitting deep dives, in minutes | The exact second of change |
| `drift_rest` | At least 60 s nearly vertical, slow, at most 2 strokes in 30 s, outside deep dives | .97, .93 (7 dates, 6 encounters) | .28 | Bouts of vertical rest, their times and length | Total rest. Proof of sleep |
| `level_at_surface` | At least 30 s level on a steady heading | .88, .06 | .11 | Quiet time at the surface | Telling rest from slow travel. 115a and 133b, presumed young |
| `unlabelled` | Everything else, and all deep dives | | | **Nothing. Treat as unknown** | "Active" or "not resting" |

All phases together agree at kappa .87 (dates .78 to .93, by encounter the same). **About 3.5 hours of `unlabelled` below the surface are as still as vertical rest**, by strokes and vertical speed, against 9.1 hours of `drift_rest`. So the absence of a rest label is not activity.

**Strokes** are not in the table. The program writes them for every second. Use them as rates over 30 s or more, below the surface. The two methods count within one stroke in 82% of 30 s windows (chance 52%). Single strokes in deep dives match within 1 s at F1 .83 (chance .23) where both sensors see them and .60 (.24) where one is nearly blind. The program also writes turning (rank correlation .45 at the bottom to .76 in ascent) and jerk (.73 for the largest burst in 10 s).

### A blind second judge

A second judge named the behaviour in pictures of depth, posture and jerk, without the labels. Answers were sealed before the key was opened.

| Windows | Judge agrees with method A | Shuffled answers |
| --- | --- | --- |
| First draw, 15 per label | **85 of 105** | 14% |
| New draw from the 11 tags that had few windows | **30 of 40** | 19% |
| In the new draw, one behaviour fills the window | 23 of 25 | |
| In the new draw, behaviour changes in the window | **7 of 15** | |

By label, both draws: vertical rest 15 of 15, level at the surface 20 of 21, bottom 22 of 23, descent or ascent 24 of 27. Vertical rest did not occur in the tags of the new draw.

**This is weak evidence.** The judge and the author are the same kind of model, and the author made the pictures. Neither had video or sound. Agreement shows that a name fits the traces, not what the whale did.

### Named at first, then dropped

- **Tumbling.** The two methods overlapped at .29. The judge agreed in 19 of 21 windows, but in 5 of the 6 newly drawn ones the whale was only tipping over to dive or arriving at the surface. 32% of its time came from the two presumed young animals.
- **Travel under water.** The methods never agreed on it.
- **Other.** The judge agreed in 0 of 19.
- **Breaths.** Barely above chance. They need sound.

The first three are still in [blind.csv](blind.csv), so that the count of 105 and 40 can be checked. In the table they are `unlabelled`.

## Checked against sound (22 December 2026)

**Sound supports the dive phases. It does not confirm `drift_rest` or `level_at_surface`.** After the labels were finished we compared them with sound they were not made from: lists of the wearer's usual clicks on 25 tags, coda tables of 23 tags, buzzes of 32 Dominica deployments whose tag names the authors withheld, and 47 sound clips of 061b. 115a has no open sound. [Program](sound.py) · [output, totals only](sound.txt)

The predictions and limits were written first, but the plan was only hashed on our own computer and was not public. All dates had been used before. **So this is a check, not a preregistered test.** Chance is the sound moved by 5 to 20 minutes. Values are medians over tags, p is a sign test over encounters (*corrected 2026-12-22*). We first counted dates, although some are neighbours. The p values are now larger and no result changes ([both counts](sound.txt)).

| Prediction | Found | Chance | Tags on the right side, p | Result |
| --- | --- | --- | --- | --- |
| Clicking under 5% of `surface` | 0% | 35% | 24 of 24, .002 | **Pass** |
| Clicking under 5% of `drift_rest` | 0% | 0.3% | 6 of 10, .06 | Unclear, no power |
| Less in `drift_rest` than at the same depth without it | No difference | −4 points | 2 of 10, .69 | **Fail** |
| First run of clicks in `descent`, over 90% of dives | 100% | 64% | 25 of 25, .001 | **Pass** |
| That run starts 20 to 200 m down | 287 m | 276 m | | **Not met** |
| Less clicking in `ascent` than in `bottom` | 22% and 87% | −11 points | 24 of 24, .002 | **Pass** |
| Last click within 180 s of the start of `ascent` | 104 s | 475 s | 24 of 24, .002 | **Pass** |
| Over 90% of buzzes in the bottom phase | 83% | 57% | 32 of 32 deployments | **Fail** |
| Wearer's codas cluster at the surface | 327, by time 326 | | 7 of 20, .34 | **Fail** |
| and in `descent` above 150 m | 306, by time 39 | | 19 of 21, .01 | **Pass** |
| Few wearer's codas in `bottom` | 0, by time 562 | | 21 of 21, .001 | **Pass** |
| Noise rises with stroke rate | Rank correlation .22 | 5 of 22 shifts as large | One tag | Not testable |
| No sound listed before our attachment times | None | | 7 tags | As predicted, weak |

**Why four were missed:**

- **Rest.** The lists hold no click at any shallow depth, resting or not. Silence therefore cannot tell rest from other shallow time. Our plan said that `drift_rest` must not be called rest if this failed. The comparison had no power, so it is no evidence against the label either. Read it as a posture. No coda of any whale is listed in it, so an unmarked stretch is as possible as a quiet whale.
- **Start depth.** The number we expected was wrong, or the lists leave out the first clicks. The label itself passed.
- **Buzzes.** They are far above chance but spill into descent (10%) and ascent (7%). This used depth alone (method B), because the release has no pitch. With method A and the slope of the path in place of pitch, tried afterwards, it is 89.6%, still short.
- **Codas at the surface.** Tag tables list few of them ([#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)). We said beforehand that a miss here would not count against the label.

**What to do:**

- **Treat `drift_rest` and `level_at_surface` as unconfirmed by sound.**
- **Do not use `phase_b` for the start of ascent.** The last click comes 688 s after it, against 104 s for `phase`.
- **Do not read the start of `ascent` as the end of clicking**, or `bottom` as all of the hunting.
- **Leave out the 61 codas of 106a that are listed after the tag let go**, 27 of them given to the wearer. They cannot be joined to its movement. 133b has 6 more.

Limits: whoever marked the clicks may have seen the depth and may have skipped shallow clicks. Six of 161 deep dives have almost no listed clicks, three of them on 119b, and we do not know why. The click list named `sw16_134a` follows another depth record. The wearer here is `sw16_134ad`, which we swapped in after a first run, and no result changed sides. One author wrote the labels, the plan and the program.

## Never use the table as a whale's history

**Every label looks ahead.** "Descent" already knows that the whale will pass 200 m, "ascent" that it will not turn down again. A forecast that is given these columns up to the moment of a call has seen part of the answer.

We cut the records at 1,097 moments and labelled the earlier part again, alone.

| Label in the table | Differs when only the past is known |
| --- | --- |
| `ascent`, last second | **66%** (it still looks like the bottom) |
| `ascent`, two minutes earlier | 47% |
| `descent`, last second | **24%** (it still looks like a shallow dive) |
| `level_at_surface` and `drift_rest`, last second | 100% (a stretch counts only once it has lasted) |
| Behaviour, two minutes earlier | under 0.1% |
| Phase, in dives that ended at least 60 s earlier | 30 of 14.4 million comparisons |

**As history** you may use:

1. **The labels as known at that moment.** `known_at(folder, tag, t)` in [labels.py](labels.py) drops everything from second `t` on before it computes anything.
2. **The table, for dives that ended at least 60 s earlier**, and for behaviours at least two minutes old. Read whether a dive has ended from depth before `t`.
3. **The raw samples before `t`**, with filters that run forward only.

`tag_position` looks at the surface after a dive, so it may drop cases but never predict.

**The table itself is for** choosing or grouping cases, describing time, and outcomes that lie wholly after a call. Leave a gap, because a label reaches back up to a minute. Grouping by a phase that is known only later can select on the outcome, so say so when you do it.

A small leak remains even in `known_at`: we read the times on the whale and set the smallest stroke after seeing whole records.

## Before the tag was on the whale

Read by eye from posture, pressure and the start of the breathing rhythm. Earlier seconds "at the surface" are a boat or a pole, not a whale. The table starts here.

| Tag | On the whale from second |
| --- | ---: |
| sw14_106a | 9,925 |
| sw14_114a | 3,050 |
| sw14_119a | 697 |
| sw15_078b | 642 |
| sw15_090c | 1,806 |
| sw15_091b | 5,373 |
| sw16_133b | 2,343 |

The other 20 start on the whale as far as we can see. The end comes from the floating posture for 24 tags and by eye for 100a. 061a and 078b end on the whale. [All times](deployments.csv).

## Where the tag moved on the whale

A whale lying level at the surface should read near 0°. We took the median posture near the surface between deep dives. A stretch is `moved` if that is more than 15° off, and a dive if either side is off or the two sides differ by more than 15°. The limit is ours. A real tilt of the animal is not excluded.

| Tag | Hours marked | Tag | Hours marked |
| --- | ---: | --- | ---: |
| sw15_090b | 9.0, the whole record | sw15_078c | 2.7 |
| sw15_090c | 5.8 | sw14_119b | 1.9 |
| sw16_115a | 4.7, the whole record | sw15_091b | 1.8 |
| sw15_078a | 3.4 | sw15_100b | 1.4 |
| | | sw15_061b | 0.9 |

**Leave out 115a, and the end of 090b from its last deep dive on.** They are the worst. In other `moved` stretches do not trust `descent`, `bottom`, `ascent` or `behaviour`. `phase_b`, `surface` and `shallow` come from depth alone and are not affected. `unknown` means under a minute near the surface on one side, mostly at the ends of records.

## Second rule for moved tags (22 December 2026)

**A second rule marks the same nine tags: 31.4 hours, 30.0 of them in common with the 31.6 above.** It was written after seeing the data, by someone who already knew this card's list, so it is not a blind confirmation. An earlier rule, fixed before the postures were opened but also with the list known, found seven of the nine. That earlier rule is not in this folder, and nothing here rests on it. The table is unchanged.

The rule compares the resting posture before and after each dive. A step is a change of 10° or more that does not come back. It marks the dive with the step, and any stretch between steps that is more than 15° off level. [Program](moved_again.py) and [output](moved_again.txt), totals and step times only.

- **Two smaller steps are new:** sw15_085a (12°, 2,693 to 4,938 s) and sw15_097a (11°, 434 to 3,375 s). They are not marked in `tag_position`.
- **Not every marked hour follows a move.** On sw15_090b, and on sw15_078c before 6,547 s, the frame was already off.
- **Another 37.7 hours are 7.5 to 15° off**, below the limit used here. They include all of sw14_114a and sw14_119a.

**Withdrawn on 23 December 2026, after review.** The first version of this section also said how the results of other pages change when these hours are corrected or left out, turn-sign (#309) among them, and that pitch and roll can be corrected stretch by stretch. This folder holds no list of pages, numbers, program or output for that, so nobody could check it. We take all of it back. No verdict on another page changes because of this card.

## Limits

- **One author wrote both methods**, and both use the same pressure.
- **27 files are not 27 whales.** Some were tagged [more than once](https://github.com/DenisSergeevitch/whales2human/pull/907). Count encounters or whales. No date is new: most of these deployments are also in S01 or S19A.
- **Waves and breathing rock a whale at the surface**, so strokes there are partly not strokes.
- **At the bottom the tag reads "on its side" 29% of the time and "upside down" another 29%.** Strokes taken from the usual pitch angle fade or change sign then. Method A reads them in the whale's own frame.
- The magnetometer of 114b rocks against gravity, so method B flips its sign. [T-429](../../theories/current/heard-call.md) found an unstable compass in 106b, 114b, 119b and 134a.

## Credit

Sound for the check: click lists by Tiago A. Marques and the tag teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), no licence, so totals only), codas ([S19A](../../SOURCES.md#s19a-retagged-deployment)), buzzes by Zaffina et al. ([S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes), CC BY 4.0) and clips ([S07](../../SOURCES.md#s07-wham-clips)). The clock of 091a and the first use of the click lists are from [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).

Recordings: Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The labels are our derived work, under the same terms. The authors have not endorsed them. The phase rule and the idea of vertical rest follow Miller et al. 2004 and 2008 as quoted in [Isojunno and Miller 2015](https://doi.org/10.1890/ES14-00130.1), full credit in [S1632L](../../SOURCES.md#s1632l-dive-phase-and-vertical-rest-rules). The other limits are ours.

@yesetsissenov with Claude Code (Opus 5.6).
