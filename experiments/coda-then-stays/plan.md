# Plan: a whale that has just called at the surface does not leave on a deep dive, on Azores whales

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Pushed before any Azores departure was compared with a coda. The question, the rules and the programs are by Claude Code (Opus 5.6).

> **Result, added after scoring.** Not held: 1 departure after a coda, 3.95 expected, p .081. A second program from this text gives 1 and 4.00, p .077. "Point" in rule 3 was not defined, and another reading would have passed. See the [result page](../../theories/failed/coda-then-stays.md). The text below is unchanged.

## Question

On the Dominica tags a whale seldom started a deep dive right after a coda ([T-1577](../../theories/current/next-move.md)). Nine more tags held too few codas to repeat it ([T-1593](../../theories/failed/next-move-again.md)). What was missing, that page says, is recordings with depth and many codas at the surface. **A thesis from the Azores has a drawing of exactly that:** the dives of seven whales in August 2010, with every coda of the wearer marked on the line.

**When a whale at the surface has made a coda in the last four minutes, does it leave on its next deep dive less often than whales that have been up just as long?** This is about the caller's own next move. No listener is involved.

**Expected.** Fewer departures after a coda than the comparison gives. On Dominica, by the rules below, 2 of 120 departures came after a coda and about 10 were expected.

**Strongest rival.** A coda keeps nobody up. Whales call in the middle of a social rest and breathe just before a dive, so a coda only marks that the whale is not yet getting ready. A tag in air also hears few calls ([T-1487](../../theories/current/deaf-surface.md)), and a whale about to leave lies high in the water. On Dominica this rival takes away much of the effect: among moments alike in how much of the last four minutes the whale spent below 1 m, 1 departure came after a coda and 4.2 were expected (p .07). **The drawing cannot show depths of 1 or 2 m, so this test cannot rule the rival out.** It asks one thing: does the forecast work on whales, a sea and a year that had no part in choosing it?

**Closest results.** T-1577 (same tie, a fitted forecast, six Dominica dates), T-1593 (no decision). [T-958](../../theories/failed/azores-strokes.md) read depth and coda marks of the same thesis for 222a, 222b, 228a and 228b to forecast swimming strokes. It did not compare codas with departures.

## Data

| Part | Recordings | Use |
| --- | --- | --- |
| Rule | 22 tags off Dominica, 2014 to 2016: depth ([S06](../../SOURCES.md#s06-depth-and-posture)) and codas of the wearer ([S19A](../../SOURCES.md#s19a-retagged-deployment), `Focal` = 1) | Seen and spent. Everything below was set here. [dominica.py](dominica.py), [output](dominica.txt) |
| **Test** | Oliveira 2014 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), Figure III.2, p. 48 of the thesis and page 68 of the file. Tags pm10_211b, 222a, 222b, 226a, 228a, 228b, 230a, five dates in 2010 | The lines and marks of the drawing. [figure.py](figure.py), [score.py](score.py) |

The thesis gives a coda to the wearer when its angle at the two hydrophones of the tag fits the wearer's own search clicks right before and after it. Uncertain codas were left out by its author.

**What we already know of the test recordings:**

- From the text: 802 codas of five whales, none of 228b and 230a; surface times of 10 ± 6 min; two whales call much on the way down or up. 222a calls 5+1 and 228a calls 5Reg on reaching the surface.
- From the drawing, by program: the axes, the number of deep dives, and where marks lie in general. **In at least 7 rests a coda was made at the surface two columns or more after coming up and before the column of departure** (211b 2, 222b 2, 226a 1, 228a 2). These rests have 118 columns with a coda in the last four.
- **One hint about the outcome.** An early version of the count, without regard to depth, also took marks in the column of departure. It gave 12 rests with a mark five minutes or more after surfacing, against 5 without that column. So about seven rests have a mark in the minute of departure. We do not know how many of those are at the surface, where they would count against us, and how many on the way down. On Dominica there were nine such rests, one of them at the surface. The rule below counts the ones at the surface as departures after a coda.
- We have not looked at the picture, and no length of a rest, no time of a departure and no count of departures after a coda was printed.

## Rules

**1. The drawing.** Checksums are in [inputs.sha256](inputs.sha256). `pdftocairo -svg -f 68 -l 68 thesis.pdf page68.svg` (poppler 26.04.0) gives lines with whole-number steps. Units are those of the drawing before its own transform. Across, one step is a **column** of 1.065 min: hour 0 is at 92.83 and one hour is 56.324 units. Positions are rounded down. Down, one step is a **row** of about 15 m. 0 m and 1,000 m lie at 699.01 and 631.83 for 211b, 605.76 and 538.56 for 222a, 512.49 and 444.28 for 222b, 419.22 and 352.04 for 226a, 325.94 and 258.77 for 228a, 232.68 and 167.50 for 228b, 142.43 and 76.23 for 230a. Deeper is a smaller number. An object belongs to the whale for which its height lies between 88 less and 7 more than the 0 m number. For a piece of line we take its highest point, for a circle its middle.

The dive line is the dark grey stroke (31% grey, width 0.14) without curves. Codas are orange circles (87%, 49%, 0%), and the middle of a circle is its time and depth. All circles are 6 units wide and lie on whole rows. Dark grey circles are buzzes and not used. We leave out the legend (x above 1200 and y below 150) and, for 230a, pieces that lie wholly between 210 and 272 units after hour 0: they are the dotted frame around missing sound.

**2. Record.** The caption says that sound ends "at about 20 hours" on 228a and is missing from 3:46 to 4:47 h on 230a. The record of 228a ends at 19.5 h. That of 230a is two pieces, before and after the gap.

**3. Rests.** Surface is 22.5 m or less (rows 0 and 1). A deep dive is a run of points below that which reaches 200 m. A **rest** starts in the column of the first surface point after a deep dive. It ends in the column of the last surface point before the next deep dive, and this is the **departure**. Shallow dives in between belong to the rest. The last rest of a piece has no departure and stays open to the end of the line. Rests before the first deep dive are not used.

**4. Cue.** At a given age of a rest, in columns, the whale **has just called** if a coda mark at 22.5 m or less has an age of at least 2 and lies in this column or one of the 4 before it. Marks in the first two columns (0 and 1) do not count, because whales also call while coming up. A surface mark in the column of departure counts, although it may have come seconds before.

**5. Score.** For each departure at an age of 2 or more we take all rests of all whales that lasted at least that long, this one included, except open rests that end in that very column. There must be five or more, otherwise the departure is not scored. The share of them that has just called at that age is the chance that this departure comes after a coda, if codas mean nothing. The sum of the shares is what we **expect**. The chance of so few or fewer departures after a coda comes from the exact distribution of a sum of unequal yes/no draws (one-sided).

**6. Decision.**

- **No decision** if fewer than 3 departures are expected after a coda. This is the limit T-1593 asked for.
- **Held** if the chance is at most .05, at most half of the expected departures came, and without any one date (222a and 222b are one date, 228a and 228b another) still fewer came than expected.
- **Not held** otherwise.

**Also reported, whatever comes out,** none of it decides: the score without each date, and by whale; comparison with rests of the same whale only (three or more); with rests alike in having been below 22.5 m in the last four columns; without open rests; a coda in the last 2, 3, 5, 6 and 9 columns; codas from column 0, 1 and 5; one case per rest (does the whale leave within four columns of its first coda from column 2 on, against rests of that age without such a coda); every departure that came after a coda.

**Second program.** Another agent writes the whole calculation from this text, without seeing ours. Differences are listed.

## On Dominica

The same programs draw the Dominica depths on the grid of the figure, 1.065 min by 14.9 m, at twelve positions of the grid ([dominica.txt](dominica.txt)).

| | After a coda | Expected | Chance |
| --- | ---: | ---: | ---: |
| Planned rule, twelve grids | 1 to 2 | 9.7 to 10.4 | .0003 to .0025 |
| Without any one tag, first grid | 1 to 2 | 6.9 to 9.7 | .0007 to .028 |
| Same whale only | 1 to 2 | 6.2 to 7.1 | .004 to .015 |
| Coda in the last 6 columns | 4 to 6 | 11.0 to 11.9 | .008 to .047 |
| Coda in the last 9 columns | 10 | 11.7 to 12.3 | .30 to .37 |

So the drawing is fine enough for the effect, and the effect is short: it is gone after ten minutes. Four columns were chosen here, so these numbers are flattering. At one second, without the grid, 1 departure came after a coda and 9.6 were expected.

**False alarms.** When whales leave by the age of the rest alone and codas stay where they are, 4.3% of 2,000 pretended seas pass the gates for expected number, chance and half.

**Chances.** The Azores drawing has 118 columns with a fresh coda, Dominica 141. If about 8 departures are expected and a coda cuts departures to a fifth, as on Dominica, up to 3 may come and the test holds with probability about .9 (Poisson). With 5 expected it is about .7. If the cut is only to a half, it will mostly miss.

## Limits known now

Four or five whales call, on four dates, and one of them (222b) has almost half of the surface marks. The drawing is a published figure read by program, not the raw data. Nothing here separates the coda from the social rest in which it is made.
