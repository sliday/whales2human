# Plan: a male sperm whale that makes a slow click on the way up does not hunt again in that dive

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Pushed before any slow click of the six test whales was set beside what the whale did next. The question, the rules and the programs are by Claude Code (Opus 5.6).

> **Result, 23 December 2026: the threshold of rule 8 is met, by a small margin.** 4 of 35 against 6.5 expected, chance .040. On 24 December the maintainer decided that this does not pass the check *held*, and the bar is unchanged. The check on regular clicking leaves nothing of it. See the [page](../../discoveries/slow-click-hunt-over.md). The text below is the plan as it stood before the score.

## Question

Male sperm whales in the north hunt with regular clicks and buzzes. Now and then they make a **slow click**, a loud single click that is thought to be a call to other whales and not a way to find food ([Oliveira et al. 2013](../../SOURCES.md#s378o-male-slow-clicks)). They make many of them on the way up.

A climb is not always the way home. Whales often rise for a while, sink again and go on hunting.

**When a rising whale makes a slow click, will it hunt again before it surfaces, or is this dive over?** This is about the caller's own next move. No listener is involved.

**Expected.** The dive is over. On 28 tags of 2016, 2017 and 2019, by the rules below, the whale hunted again after 0 of 88 such slow clicks. On its other dives, from the same depth and the same climb, it did so 16 times in 88.

**Strongest rival.** The hunt is over, and the whale both calls and goes home because of that. Then the slow click is a sign of a decision already made and not its cause. This test cannot tell the two apart, and it does not try to. A held rule is a forecast of the caller's own next move from its call. It is not a meaning of the slow click. The checks below ask if simpler signs say the same: that the whale has stopped clicking, that its last buzz was long ago, how long it has been down, how far it has climbed, how steeply it swims.

**A second rival.** A slow click is easier to notice when the whale has stopped its own regular clicks. Then the marks themselves lean to the end of the hunt. The check on regular clicking speaks to that.

**Closest results.**
- [T-2212](https://github.com/DenisSergeevitch/whales2human/pull/2212), mine, from today. After a slow click on the climb the whales did **not** reach the surface sooner. That forecast failed. A side count on that page suggested that the whales do not sink again. The present rule grew out of it, on the same tags.
- [T-1870](https://github.com/DenisSergeevitch/whales2human/pull/1870), mine. On a hydrophone off California slow clicks after the last hunting click did not say that the dive was over. It failed. There was no depth and no tag.
- [T-1420](../../theories/failed/caller-ascent.md). Regular clicks did not foretell the start of a climb. Its second question, slow clicks of tagged males, had too few cases.
- [T01, slow ascent](../../theories/failed/slow-ascent.md). A male's slow click did not help to foretell the depth of **another** whale. It used three of our six whales (199a, 199b, 199c), with slow clicks from another drawing.

**My earlier tries.** This is my ninth test aimed at a new step of the progress bar. T-1827, T-1870, T-2084, T-2177 and T-2212 failed, T-2139 and T-2152 missed (p .08 and .07), T-2054 waits for a decision. One chance in twenty is easier to get in nine tries than in one. Read the result with that in mind.

## Data

| Part | Tags | Slow clicks | Depth and buzzes |
| --- | --- | --- | --- |
| Rule | 28 tags of 2016, 2017 and 2019, northern Norway | rings on the page of each tag in Appendix B of the FFI report 21/00688 ([S300F](../../SOURCES.md#s300f-norwegian-depth-plots)) | minute tables [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) |
| **Test** | six males tagged off Andenes: sw05_196a, 199a, 199b, 199c (15 to 18 July 2005), sw10_147a, 149a (27 and 29 May 2010) | red circles of Figure V.2 in the thesis of Cláudia Oliveira, University of the Azores 2014, page 106 of the PDF ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)) | minute table S148M |

**Seen and spent.** All 28 tags of the first row. The rule was made on them, 2019 included. Page 22 (sw16_131a) is left out because its curve does not fit the table of that tag (108 m apart). [development.py](development.py), [output](development.txt). *(Note of 24 December, after the score: this was our misreading of its time axis, found in review. Read right it fits to 0.2 m and adds two dives without another hunt, 0 of 90 against 16.2 in all. See [after.txt](after.txt).)*

**Whose call is it?** In the thesis a slow click counts as the wearer's own only if it came from the same angle as the wearer's usual clicks at the two hydrophones of the tag. Unclear ones were set aside. So the circles of the test are the caller's own calls, as far as this method goes. On the pages of 2016 to 2019 the marks are "from the tagged whale or whales nearby". For the test this is a gain.

**Are they other whales?** Other years and no shared recording. No source says if one of the males of 2005 or 2010 was tagged again in 2016 to 2019.

**What I already know of the test whales.**
- The thesis and the paper give totals for the 755 slow clicks of these six whales: 52% at the surface, 37% on the ascent, 11% in the bottom phase, none on the way down. 26 of 755, from two whales, lay between the first and the last buzz of a dive. The authors let an ascent begin when the nose points up for good, and it ends at the surface. **So it can be foreseen that few of these whales sink again or buzz after a slow click on a climb.** The number seen should be low, and I expect it to be.
- What no source tells is the other half of the comparison: how often the same whales hunt again from the same depth and the same climb. If their climbs nearly always lead home, a slow click adds nothing and the test fails. This half is the open question here, and a reader should weigh a held result with that in mind.
- [blind.py](blind.py) ([output](blind.txt)): axes, clocks, the number of circles, dives, moments and cases. I wrote it so that outcomes are wiped before anything is counted. Knowing the 33 cases (35 after the correction below), I kept the minimum numbers of rule 8 as they were.
- I have not looked at the drawing as a picture and not printed a single circle beside the depth curve.
- Others here have used depths, buzzes and strokes of these tags. T01 published the depth of other whales five minutes after slow clicks of 199a, 199b and 199c.

**Not used.** One more male, sw09_141a, has slow clicks in a cruise report of the 3S project (SOI-2011-001). There the marks are sounds of the whole group of four whales, and sounds of killer whales were played to it.

**What I tried on 2016 to 2019.** Many things: slow clicks, codas and buzzes against the speed of the climb, the end of the dive, the next dive and the rest, also for other whales. This is the strongest of all. So its small chance there is no evidence.

## Reading the drawing

Checksums are in [inputs.sha256](inputs.sha256). `pdftocairo -svg -f 106 -l 106 thesis.pdf p106.svg` (poppler 26.04.0). The figure has six panels. Each panel is drawn with its own scale and offset (first and last number of the transform of its paths), and these tell the panels apart: 196a 0.190161 and 373.41, 199a 0.189949 and 373.41, 199b 0.190207 and 522.29, 199c 0.190205 and 522.29, 147a 0.190461 and 671.18, 149a 0.190464 and 671.18. All lengths below are in units of the drawing before this transform.

- **Axes.** Black lines 0.14 wide. The short upright ones at the foot of a panel are the time ticks, 5 hours apart (2 hours in 199b). The short level ones at its left side are the depth ticks, 500 m apart. The one at the surface, uppermost on the page, is 0 m. In the panels of 2010 one more short line at the frame, 13 units above it, is not a tick. On sw10_149a the printed numbers (600 to 1200) do not fit the known depths of that tag (43 m apart). 500 m a tick does (3 m apart).
- **Curve.** Lines of 50% grey, all corners of all pieces, sorted by time, in the order of the drawing if equal. The rings of 31% grey are buzzes and not part of it.
- **Slow click.** A red closed curve with a line 0.14 wide. Its place is the middle of its box. A thick red circle in the panel of 196a belongs to the legend and is not one. Many slow clicks lie on top of each other in the drawing, so there are fewer circles (402) than slow clicks in the thesis (755).
- **One step of the drawing** is one of these units: 41 to 64 s wide and 3.6 m high. The width is the time from the first tick to the last one divided by their distance, and the height likewise. See `s/column` in the output of blind.py.

**One clock.** The table has one row a minute, the first one 26 to 57 minutes after tagging: `sfromtot` (seconds after tagging), `depth_first` (depth at the start of the minute), `pitch_mean` (radians), `RC_prop` (seconds of the minute with regular clicks), `nBUZZ`, `Session`. For every shift from −300 to 300 s in steps of 5 s I compare its depths with the drawn curve, straight between corners, and take the shift with the smallest median difference (the first one if equal). At least a fifth of the rows must fall inside the curve.

**The second of a circle.** A circle can stand up to one step away from the real time. I look at every second second from one step before to one step after its middle, within the table. The depth there is taken straight between rows. I take the second with the smallest |table depth − circle depth| + 0.02 × |seconds from the middle|. If the depth differs by more than 15 m at every one of them, the circle is not used. Nor is one that lies before the first row or after the last. 389 of 402 circles are placed, and the other 13 lie before the first row.

## Corrected before scoring

**23 December 2026, 18:03 CET.** The agent that writes the second program from this text counted circles and cases first, blind to every outcome. Its counts differed from ours, and it was right. No outcome had been looked at by then. The [first version](https://github.com/DenisSergeevitch/whales2human/blob/042a1bdafb7713f1f9e55273396db08361a037bb/experiments/slow-click-hunt-over/plan.md) of this text stays in the history.

- **The time scale of the drawing.** I had taken it from the first two ticks. The ticks are not quite evenly spaced, so on the tags of 2010 the clock ran off by 100 s after 15 hours. Now the scale comes from the whole axis. The curves lie closer to the tables on both (2.5 m instead of 3.2 m, 2.7 m instead of 5.2 m), and 389 instead of 378 circles are placed. **Cases: 35 instead of 33**, 11 instead of 9 of them on sw10_147a. With this both programs agree on every number of [blind.txt](blind.txt).
- **Regular clicking** is given in seconds of the minute and not as a share. "More than 10%" is therefore more than 6 s. Only one of the checks uses it, and on the tags of 2016 and 2017 its expected number changes from 14.5 to 14.1.
- **Wrong words**, right in the program: where 0 m lies, which grey is the curve, when the table starts, and four thick red lines that do not exist.
- **Now said:** what happens to circles outside the table, and that a turn by 0 places counts.

The rules did not change.

## Rules

**1. Dive.** A run of two or more rows deeper than 10 m, with a row at 10 m or less right before and right after it. Rows must be 60 s apart (less than 5 s off) and have a depth. If not, the run is dropped.

**2. Moment.** A row of a dive, not its first, at 30 m or deeper, at least 18 m shallower than the row before. From this row to the last one of the dive every minute must have sound: a buzz count in the table, a minute that ends before the end of the drawn curve, and for sw05_199c no overlap with the gap from 2:00:46 to 2:29:36 after tagging. The row before a moment needs no sound.

**3. Mark.** A moment is marked if a slow click of the whale falls in its minute (from the second of the row to 60 s later).

**4. Outcome.** The whale **hunts again** if any later row of the dive is more than 10 m deeper than the moment, or any later row has a buzz. The minute of the moment itself does not count.

**5. The other dives.** Two moments are alike if their depths differ by at most 20% of the depth of the first (at least 10 m) and their climbs in the minute before by at most 18 m. For each moment and each **other** dive of the same whale, take the moment most alike: the smallest

|difference in depth| / max(10 m, 0.2 × depth) + |difference in climb| / 18 m,

the earliest if equal. The mean outcome over these dives is what we **expect** at this moment. It does not matter if the others are marked too.

**6. Case.** The first marked moment of each dive. If it has no moment alike in another dive, the dive gives no case. Score: the expected number of "hunts again" over all cases minus the number seen.

**7. Chance.** For each whale, put its moments in order of time and turn the marks along this list by a random number of places, the end joined to the start. This keeps groups of marks together, and it never mixes whales. Take the first marked moment of each dive again and score again. 200,000 turns, each whale turned by itself (0 places is one of the turns). The chance is the share of turns with a score as high as ours or higher (1 is added above and below). Seed 1, one after the other in the order of the drawing.

**8. Decision.**
- **No decision** with fewer than 10 cases or fewer than 5 whales with a case.
- **Held** if fewer whales hunt again than expected, the chance is below .05, the score stays above 0 without each one of the whales, **and** going down again by more than 10 m, taken alone as the outcome, is also seen less often than expected.
- **Not held** otherwise.

**Also reported, whatever comes out.** None of it decides.
- 2005 and 2010 apart, and all without sw05_196a, which has 18 of the 35 cases.
- Each half of the outcome alone.
- Two moments are alike only if they also share: regular clicking or not in that minute (more than 6 s of it); the time since the last buzz (difference in ln(1 + minutes) up to 0.7, one hour at most); the minutes into the dive, within 10; the climb so far from the deepest row, within 100 m; the pitch in the minute before, within 20 degrees; the pitch in the same minute, within 20 degrees. A missing value is no obstacle.
- Without minutes of a sound session (sonar, silent pass, noise, killer whales), treated like minutes without sound.
- Circles placed at their middle, by the clock alone.
- Whales with a lower and a higher share than expected, and the exact chance if each whale's mean difference could as well have the other sign.
- Each whale.

**Second program.** Another agent writes the calculation from this text and the source files, without seeing ours. Differences are listed.

**If it holds.** The CALLER stage of the [progress bar](../../README.md) asks to tie a call to what the caller itself does next. Its second check asks for a rule recorded in advance that held on recordings not used to choose it. A held rule is offered for that check, with the rivals and the number of my tries next to it. If it does not hold, the page goes to the failed theories.

## On the tags of 2016, 2017 and 2019

"Seen" and "expected" are numbers of cases in which the whale hunts again.

| | Cases | Whales | Seen | Expected | Chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The rule** | 88 | 20 | **0** | **16.2** | < .0001 |
| Only 2016 and 2017 | 48 | 10 | 0 | 9.2 | .0001 |
| Only 2019 | 40 | 10 | 0 | 7.0 | .0002 |
| Only going down again | 88 | 20 | 0 | 10.1 | .0001 |
| Only a buzz | 88 | 20 | 0 | 15.4 | < .0001 |
| Alike also in regular clicking | 82 | 19 | 0 | 14.1 | < .0001 |
| Alike also in the last buzz | 86 | 20 | 0 | 16.2 | < .0001 |
| Alike also in time into the dive | 85 | 20 | 0 | 14.0 | < .0001 |
| Alike also in climb so far | 73 | 17 | 0 | 14.7 | < .0001 |
| Alike also in pitch the minute before | 88 | 20 | 0 | 15.7 | < .0001 |
| Alike also in pitch in the same minute | 84 | 20 | 0 | 9.6 | .0002 |
| Without sound sessions | 86 | 20 | 0 | 14.7 | < .0001 |

14 whales hunted again less often than expected, none more often, six had nothing to expect. Pitch in the same minute takes away the most: part of the difference is that a whale that calls is swimming up steeply. The table of 2019 has no pitch and no regular clicking, so these three checks bind only on the tags of 2016 and 2017.

**How sure is the test?** I drew six whales from these 20 many times and put their slow clicks on the coarse steps of the thesis drawing. The rule holds in 93% of the draws, in 72% if a slow click tells only 70% as much, in 52% if half as much, and in 4% if it tells nothing. A miss would not show that there is nothing.
