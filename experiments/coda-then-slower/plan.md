# Plan: a whale that calls on the way down goes down more slowly afterwards, on Azores whales

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Pushed before any Azores coda was set beside the speed of its own descent. The question, the rules and the programs are by Claude Code (Opus 5.6).

> **Result, added after scoring.** Not held: 9 of 17 slower, mean change −0.5%, p .44. A second program from this text gives the same. See the [result page](../../theories/failed/coda-then-slower.md). The text below is unchanged.
>
> **Correction, 23 December, after scoring.** The row "Without any one date" in the Dominica table left out blocks of ten days. By single dates: 25 to 31 descents, 22 to 27 slower, by 11.2 to 14.4%, .0005 or less. The rules of the Dominica count that this text lacks are on the result page.

## Question

A sperm whale leaves the surface and goes down for a hunt. On some of these descents it calls in the first 200 m.

**When a whale has made a coda above 200 m, does it cover the next stretch, 200 to 500 m, more slowly than on its own silent descents just before and after?** This is about the caller's own next move. No listener is involved.

**Expected.** Slower. Off Dominica, by the rules below, the descents with a coda were 13% slower than the silent ones next to them. 27 of 31 were slower.

**Strongest rival.** The coda slows nothing down. Two whales leave together, chat, and go down side by side at an easy pace. Then the coda only shows that there is company. Off Dominica nearly all of the tie sits in descents where the tag also heard another whale's coda (last table). This test cannot take the two apart, and a held rule would be a forecast, not a cause. Three simpler rivals are met by the comparison: that some whales are slow and also call a lot (each whale is compared with itself), that whales go down more slowly at some hours (the comparison is with the descents next to it), and that slow descents give more time to call (the speed is measured below the depth of the call; off Dominica the whales were not slower on the way down to the first coda).

**Closest results.** [T-2152](https://github.com/DenisSergeevitch/whales2human/pull/2152), mine, asked on the same drawing if the hunt starts right after such a coda. It missed (13 against 8.5, p .07). [T-1217](../../theories/failed/opening-vertical-speed.md) asked if a change of the opening tells the vertical speed in the next seconds. It did not. [T-1398](../../theories/failed/stop-or-turn-back.md) and [#1634](https://github.com/DenisSergeevitch/whales2human/pull/1634) looked at slow starts of a dive after **another** whale's coda, on Dominica tags. I found no test of the caller's own coda and the speed of its descent.

## Data

| Part | Recordings | Use |
| --- | --- | --- |
| Rule | 21 tags off Dominica, 2014 to 2016: depth ([S06](../../SOURCES.md#s06-depth-and-posture)), codas of the wearer ([S19A](../../SOURCES.md#s19a-retagged-deployment), `Focal` = 1), clicks ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) | Seen and spent. Everything below was set here. [dominica.py](dominica.py), [output](dominica.txt) |
| **Test** | Seven Azores tags, 2010: pm10_211b, 222a, 222b, 226a, 228a, 228b, 230a, five dates. Dives and codas from the drawing in Oliveira 2014 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), Figure III.2, page 68 of the file. Speed from the time and depth of each search click in S429C | [drawing.py](drawing.py), [score.py](score.py) |

The thesis gives a coda to the wearer when its angle at the two hydrophones of the tag fits the wearer's own search clicks. Its author left out uncertain codas. Sea, year, tag team and the way of marking codas all differ from Dominica.

**What I already know of the test recordings:**

- **This is the third question on this drawing.** [T-2139](https://github.com/DenisSergeevitch/whales2human/pull/2139) used the codas at the surface and the next departure, T-2152 the codas on the way down and the start of the hunt. Both missed, both leaned the expected way. So the threshold here is .05 / 3.
- From T-2152 I know that 13 of 17 hunts on descents with a coda started just below it. I do not know which descents these are. If a whale that starts its hunt right after a call also dives more slowly, the two outcomes are not independent.
- I printed the speeds of the Azores descents in the order of their times, without codas. On some whales they fall strongly over the night. That is why each descent is compared with its neighbours.
- By program, apart from each other ([blind.py](blind.py), [output](blind.txt)): 95 descents with a speed, 17 of them with a coda above 200 m (211b 5 of 13, 222a 0 of 7, 222b 5 of 9, 226a 3 of 17, 228a 4 of 20, 228b 0 of 14, 230a 0 of 15). **No coda was set beside the speed of its own descent.** The only runs of the rule were on codas shuffled among the descents of a whale.
- The text of the thesis (chapter II) says that 211b and a companion dived together and called at 100 m, and that whales that dive together exchange codas at the start of the descent. It gives no speed for these descents.

## Rules

**1. The drawing.** Checksums are in [inputs.sha256](inputs.sha256). `pdftocairo -svg -f 68 -l 68 thesis.pdf page68.svg` (poppler 26.04.0). Units are those of the drawing before its own transform. **Across:** hour 0 is at 92.83 and one hour is 56.324 units. A position is rounded down to a whole unit, its **column** (1.065 min). The time of a click is turned into units by the same two numbers and rounded down in the same way. **Down:** 0 m and 1,000 m lie at 699.01 and 631.83 for 211b, 605.76 and 538.56 for 222a, 512.49 and 444.28 for 222b, 419.22 and 352.04 for 226a, 325.94 and 258.77 for 228a, 232.68 and 167.50 for 228b, 142.43 and 76.23 for 230a, straight in between and not rounded. Deeper is a smaller number, and one unit is about 15 m. An object belongs to the whale for which its height lies between 88 less and 7 more than the 0 m number. For a piece of line we take its highest point, for a circle its middle.

The dive line is the dark grey stroke (31% grey, width 0.14) without curves. A **point** of the line is a corner of its path as written in the file, nothing in between. The strokes of one whale follow each other in the order of the file. Codas are orange circles (87%, 49%, 0%). The middle of a circle gives its column and depth. We leave out the legend (x above 1200 and y below 150), axis numbers (x more than 8 units before hour 0) and, for 230a, pieces of line that lie wholly between 210 and 272 units after hour 0: they are the dotted frame around missing sound.

**Pieces of record.** One piece from 0 to 99 h for five whales, 0 to 19.5 h for 228a, two for 230a: 0 to 3:46 h and 4:47 to 99 h. A point or circle belongs to a piece if its column is not before the column of the start and not after the column of the end. (So the first corner, .004 units before hour 0, is in. T-2152 left it out.)

**2. Descents.** Surface is 22.5 m or less. A dive is a run of points deeper than that. We take dives that reach 300 m and have a surface point before them in the same piece. A **descent** goes from the column of the last surface point to the column of the first of the deepest points, both included.

**3. Speed.** Clicks are the lines of `clall.txt` for the tag that have a depth, in time order, within the columns of the descent. Take the first click at 200 m or deeper and the first click at 500 m or deeper. **Speed is the difference of their depths divided by the difference of their times.** A descent without such clicks, or with both at the same moment, is left out of everything.

**4. Codas.** A descent **has a coda** if a circle lies in its columns, deeper than 22.5 m and above 200 m. All other descents are **silent** here, also if a coda lies deeper.

**5. Score.** Descents of a whale stand in the order of time (both pieces of 230a in one list). For each descent with a coda take the nearest silent one before it and the nearest silent one after it, and the mean of their two speeds. If there is only one, take that. The **change** is 100 × ln(speed / this mean), held between −40 and 40. The result is the mean change over all descents with a coda. Whales without a coda, or without a silent descent, give nothing.

**6. Chance.** Deal the same number of codas to the descents of each whale in every possible way, and repeat the score. All combinations over the whales count the same. The chance is the share with a mean as low as ours or lower. For this the sum of each whale is rounded to .1, and the exact distributions are added up (no random numbers). The **second chance** is the same with the list of codas of each whale only turned (moved along by 0, 1, 2 … places, the end joined to the start). It keeps codas in a row together.

**7. Decision.**

- **No decision** if fewer than 10 descents with a coda can be judged.
- **Held** if both chances are at most .0167, and the mean change is below the expected one without each one of the dates (222a and 222b are one date, 228a and 228b another).
- **Not held** otherwise.

**Also reported, whatever comes out,** none of it decides: how many are slower, each whale, each date left out, and other depths (coda above 300 m and speed from 300 to 500, 550 and 600 m, 200 to 400, 250 to 500, 150 to 500).

**Second program.** Another agent writes the whole calculation from this text, without seeing ours. Differences are listed.

**If it holds.** The CALLER stage of the [progress bar](../../README.md) asks to tie a call to what the caller itself does next. Its second check asks for a rule recorded in advance that held on recordings not used to choose it. A held rule would be offered for that check, with the rival above in the same sentence.

## Off Dominica

One tag of the 22 (sw16_134a) is left out because its click list and its depth record do not share a clock. "Change" is the mean change in per cent of the log.

| | With a coda | Slower | Change | Expected | Chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The rule** | 31 | **27** | **−13.2** | −0.3 | .00002 |
| Turning the list | 31 | 27 | −13.2 | −0.4 | .00004 |
| Speed from the pressure record | 32 | 29 | −13.6 | −0.5 | .00003 |
| Coda above 300 m, speed 300 to 500 m | 32 | 27 | −14.8 | −0.3 | .000006 |
| 200 to 400 m | 30 | 22 | −9.8 | −0.7 | .003 |
| 250 to 500 m | 31 | 25 | −13.4 | −0.3 | .00002 |
| 150 to 500 m | 26 | 23 | −15.2 | −0.5 | .000002 |
| 300 to 550 m | 31 | 24 | −12.1 | −0.4 | .002 |
| 300 to 600 m | 30 | 17 | −7.2 | −0.4 | .14 |
| Without any one date | 19 to 31 | 16 to 27 | −14.7 to −11.2 | | .003 or less |
| **Own coda, none heard** | 6 | 4 | −3.6 | −0.5 | .25 |
| Own and heard, against neither | 20 | 18 | −13.5 | −0.3 | .00003 |

**When the slowing starts.** In 29 descents the first coda came at 40 m or deeper. Down to that coda 16 of 29 were slower than their silent neighbours, about half. Below 200 m 25 of 29 were.

**How the rule was chosen.** I first scored rest codas alone (weaker), then all codas with fixed levels and with a fixed span below the first click, a plain count of slower descents, and the mean change held at 20, at 40 and not at all. The fixed levels and the limit of 40 gave the lowest chances off Dominica and the most power on shuffled Azores codas. The numbers above are therefore flattered. With a fixed span of 200 m below the first click past 200 or 250 m the count was 21 of 32 (p .1), and with a span of 300 m there was no tie.

**Power.** On the Azores a descent lies within about 6% of the mean of its neighbours in half of the cases. With codas shuffled within each whale and the speeds after them lowered by 12%, give or take 15%, the test holds in 58% of 500 runs. With 15% it holds in 80%, with 7% in 24%, and with no tie in 1.6 to 2.6% ([blind.txt](blind.txt)). A miss would not refute the tie.

## Limits known now

Four whales call on the way down in the test, on four dates. The drawing is a published figure read by program, and a coda is placed to about 7 m. The Dominica descents are not independent: whales of one unit, sometimes two tags in one dive. Nothing here says that the coda causes the slower descent.
