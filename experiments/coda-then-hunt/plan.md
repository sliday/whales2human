# Plan: a whale that calls on the way down starts hunting right after the call, on Azores whales

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Pushed before any Azores coda was compared with a start of hunting. The question, the rules and the programs are by Claude Code (Opus 5.6).

> **Result, added after scoring.** Not held: 13 starts right after a coda, 8.49 expected, p .074. A second program from this text gives the same. The first corner of every line lies .004 units before hour 0 and is left out by rule 1. With it kept: 14 against 8.83, p .051. See the [result page](../../theories/failed/coda-then-hunt.md). The text below is unchanged.
>
> **Correction, 23 December, after scoring.** The row "Without any one date" in the Dominica table left out blocks of ten days. By single dates: 112 to 127 starts, 19 to 24 against 6.3 to 8.1, .00001 or less. The rules of the Dominica count that this text lacks are on the result page.

## Question

A sperm whale leaves the surface in silence. Somewhere on the way down it switches on its search clicks, and the hunt begins. Some whales also call on the way down.

**When a descending whale has just made a coda, does its hunt start within the next 50 m or so more often than on descents that are just as deep and still silent?** This is about the caller's own next move. No listener is involved.

**Expected.** More starts right below a coda than the comparison gives. On Dominica, by the rules below, 24 of 128 hunts started so and about 8 were expected.

**Strongest rival.** The coda does not switch the hunt on. Two whales leave together, chat, and part for the hunt when the chat ends. Then the coda only marks the last moment together. On Dominica most of the tie sits in such exchanges (last table), and this test cannot take the two apart. Two simpler rivals are met by the comparison: that whales who call start hunting at the usual depth of calls, because every start is compared with descents still silent at the same depth, and that whales in company start higher in general, because only a **fresh** coda counts.

**Closest results.** [T-1284](../../theories/failed/sonar-on.md) asked if a companion's search clicks move the start of the listener's hunt (they did not). [B2 in T-429](../../theories/failed/thirty-checks.md) asked if a heard coda delays it (it did not). Both are about a listener. I found no test of the caller's own coda. [T-2139](https://github.com/DenisSergeevitch/whales2human/pull/2139) used the same drawing for codas at the surface and the next departure. It missed its threshold.

## Data

| Part | Recordings | Use |
| --- | --- | --- |
| Rule | 21 tags off Dominica, 2014 to 2016: depth ([S06](../../SOURCES.md#s06-depth-and-posture)), codas of the wearer ([S19A](../../SOURCES.md#s19a-retagged-deployment), `Focal` = 1), clicks ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) | Seen and spent. Everything below was set here. [dominica.py](dominica.py), [output](dominica.txt) |
| **Test** | Seven Azores tags, 2010: pm10_211b, 222a, 222b, 226a, 228a, 228b, 230a, five dates. Dive line and coda marks from Oliveira 2014 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), Figure III.2, page 68 of the file. Time and depth of each search click from S429C | [drawing.py](drawing.py), [score.py](score.py) |

The thesis gives a coda to the wearer when its angle at the two hydrophones of the tag fits the wearer's own search clicks. Uncertain codas were left out by its author. Sea, year, tag team and the way of marking codas all differ from Dominica.

**What I already know of the test recordings:**

- The drawing was used for [T-2139](https://github.com/DenisSergeevitch/whales2human/pull/2139): times of departures and codas at the surface.
- One case from the text of the thesis (chapter II): pm10_211b and a companion dived together, called at 100 m, and 27 s later 211b made "a few usual clicks", then went on clicking three minutes later. This may count for or against the rule. The gate "without 211" covers it. The thesis also says that codas come at the start of such joint descents, that first clicks come at 199 ± 120 m, and that 211b makes its 5Reg codas mainly on descents.
- By program, apart from each other ([blind.py](blind.py), [output](blind.txt)): 93 descents, 17 of them with a coda below the surface (211b 4 of 12, 222a 1 of 7, 222b 5 of 9, 226a 3 of 17, 228a 4 of 19, none on 228b and 230a), the depths of all marks together and the depths of all starts together. **No coda was set beside the start of its own descent.** The only runs of the rule were on starts shuffled among the descents of a whale.
- The two clocks are the same: click depths fit the drawn line best within one column. The two pairs of tags of one date (222a and b, 228a and b) do not list the same clicks.

## Rules

**1. The drawing.** Checksums are in [inputs.sha256](inputs.sha256). `pdftocairo -svg -f 68 -l 68 thesis.pdf page68.svg` (poppler 26.04.0). Units are those of the drawing before its own transform. Across, one unit is a **column** of 1.065 min: hour 0 is at 92.83 and one hour is 56.324 units. Positions across are rounded down. Down, 0 m and 1,000 m lie at 699.01 and 631.83 for 211b, 605.76 and 538.56 for 222a, 512.49 and 444.28 for 222b, 419.22 and 352.04 for 226a, 325.94 and 258.77 for 228a, 232.68 and 167.50 for 228b, 142.43 and 76.23 for 230a, straight in between and not rounded. Deeper is a smaller number, and one unit is about 15 m. An object belongs to the whale for which its height lies between 88 less and 7 more than the 0 m number. For a piece of line we take its highest point, for a circle its middle.

The dive line is the dark grey stroke (31% grey, width 0.14) without curves. A **point** of the line is a corner of its path as written in the file, nothing in between. The strokes of one whale follow each other in the order of the file. Codas are orange circles (87%, 49%, 0%), and the middle of a circle is its column and depth. All circles lie on whole rows of about 15 m. We leave out the legend (x above 1200 and y below 150), axis numbers (x more than 8 units before hour 0) and, for 230a, pieces of line that lie wholly between 210 and 272 units after hour 0: they are the dotted frame around missing sound. The record of 228a ends at 19.5 h. That of 230a is two pieces, 0 to 3:46 h and from 4:47 h on. Points and circles outside are not used. All limits here include their ends.

**2. Descents.** Surface is 22.5 m or less. A dive is a run of points deeper than that. We take dives that reach 300 m and have a surface point before them in the same piece. A **descent** goes from the column of the last surface point to the column of the first of the deepest points. Its **codas** are the marks in these columns, both included, that lie deeper than 22.5 m.

**3. Start of the hunt.** Clicks are the lines of `clall.txt` for the tag that have a depth, in time order. Their column comes from `sss` as in rule 1. A dive has the clicks from the column of the last surface point to that of the first surface point after the dive (or the last point of the piece). **The hunt starts at the first click after which 20 gaps in a row are each at most 2 s and have a median of at least 0.4 s.** (Codas have shorter gaps and longer silences.) Its depth is `z` of that click. No start if there is no such run.

**4. Cue.** A descent **has just had a coda** at depth *x* if one of its codas lies at least 7.5 and at most 52.5 m above *x*. On the drawing these are the three rows above the row of the start. The row of the start itself does not count, because there we cannot tell which came first.

**5. Score.** For every start at *x* = 30 m or deeper we take all descents of all whales whose own start is at *x* or deeper and whose deepest point is at *x* or deeper, this one included. There must be five or more. The share of them that has just had a coda at *x* is the chance that this start comes right after a coda, if codas mean nothing. The sum of the shares is what we **expect**. The chance of so many or more starts right after a coda comes from the exact distribution of a sum of unequal yes/no draws (one-sided).

**6. Decision.**

- **No decision** if fewer than 3 starts are expected right after a coda.
- **Held** if the chance is at most .05, at least 1.5 times as many starts came as expected, more came than expected without each one of the dates (222a and 222b are one date, 228a and 228b another), and more came than expected when descents are compared only within the same whale (two or more).
- **Not held** otherwise.

**Also reported, whatever comes out,** none of it decides: every line of the last table that the drawing allows: same whale only, without each date, only the five whales that call, other distances (−7.5 to 37.5, −7.5 to 52.5, 7.5 to 37.5, 67.5, 82.5 and 112.5 m), older codas only (one more than 52.5 m above and none from there to 7.5 m below), and the count for each whale.

**Second program.** Another agent writes the whole calculation from this text, without seeing ours. Differences are listed.

**If it holds.** The CALLER stage of the [progress bar](../../README.md) asks to tie a call to what the caller itself does next, and its second check asks for a rule recorded in advance that held on recordings not used to choose it. A held rule would be offered for that check. The start of the search clicks is used here as a behaviour, the start of the hunt. It is measured by sound, and a reader may weigh that.

## On Dominica

One tag of the 22 (sw16_134a) is left out because its click list and its depth record do not share a clock. Descents are drawn on the grid of the figure ([dominica.txt](dominica.txt)).

| | Starts | Right after a coda | Expected | Chance |
| --- | ---: | ---: | ---: | ---: |
| **The rule** | 128 | **24** | **7.9** | 2 in 10 million |
| Same tag only | 110 | 24 | 11.0 | .0000016 |
| Without 6 starts that stand on two tags ([T-1284](../../theories/failed/sonar-on.md#one-whales-clicks-on-two-tags)) | 122 | 18 | 6.1 | .000014 |
| Without them, same tag only | 104 | 18 | 8.8 | .0001 |
| Without any one date | 91 to 127 | 14 to 24 | 5.3 to 8.0 | .0005 or less |
| **Older codas only** | 128 | 10 | 11.3 | .71 |
| Own coda, none heard in the same stretch | 128 | 6 | 2.7 | .054 |
| Coda heard, none of its own | 128 | 4 | 2.9 | .33 |
| Both | 128 | 18 | 5.2 | .0000014 |

Of 36 descents with a coda, 24 go straight into the hunt. **A coda made earlier on the way says nothing. Only the fresh one does.** The distances were chosen here, so the numbers flatter.

**Chances.** On the Azores, codas and starts share the same depths, so about 8 starts are expected right after a coda by accident, and at most 17 can come. If a hunt follows the coda in 2 of 3 descents, as on Dominica, the test holds in 69% of 500 runs, in 44% if it is 1 of 2. With no tie it holds in 3% ([blind.txt](blind.txt)).

## Limits known now

Five whales call on the way down, on four dates. The drawing is a published figure read by program. A coda is placed to about 7 m, and time between coda and start is not measured. The Dominica descents are not independent: whales of one unit, sometimes two tags in one dive. Nothing here says that the coda causes the hunt.
