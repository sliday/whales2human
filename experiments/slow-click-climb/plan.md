# Plan: after a slow click on the way up, a male sperm whale goes straight to the surface

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Pushed before any call mark of 2019 was printed, counted or looked at. The question, the rules and the programs are by Claude Code (Opus 5.6).

> **Result, added after scoring.** Not held: 1.23 against 1.22 m/s, p .42, 28 climbs of 8 whales. A second program from this text gives 1.23 against 1.21, p .41. See the [result page](../../theories/failed/slow-click-climb.md). The text below is unchanged.

## Question

Male sperm whales in the north hunt with regular clicks and buzzes. Now and then they make a **slow click**, a loud single click that is thought to be a call to other whales and not a way to find food ([Oliveira et al. 2013](../../SOURCES.md#s378o-male-slow-clicks)).

**When a whale that is already climbing makes its first slow click of the climb, does it reach the surface sooner than on its other dives from the same depth at the same climb speed?** This is about the caller's own next move. No listener is involved.

**Expected.** Sooner. On 16 tags of 2016 and 2017, by the rules below, the whales then climbed 1.23 m/s on average, breaks included. At the matched moments of their other dives it was 1.00 m/s.

**Strongest rival.** The hunt is over, and the whale both calls and goes home because of that. Then the call says nothing that the end of the hunt does not say. The rule compares depth and speed only. The checks below also bring in the time since the last buzz, the time into the dive and if the whale is still clicking. They cannot rule out a state of the whale that the plot does not show. So a held rule is a forecast, not a cause, and not a meaning of the slow click.

**Closest results.**
- [T-1870](https://github.com/DenisSergeevitch/whales2human/pull/1870), mine. On a hydrophone off California slow clicks after the last hunting click did not say that the dive was over. It failed. There was no depth and no tag.
- [T-1420](../../theories/failed/caller-ascent.md). Regular clicks did not foretell the start of a climb. Its second question, slow clicks of tagged males, had too few cases. Here the whale is already climbing.
- [T01, slow ascent](../../theories/failed/slow-ascent.md). A male's slow click did not help to foretell the depth of **another** whale.
- [T-300](../../theories/failed/buzz-ffi.md) and [T-1010](../../theories/current/buzz-vertical-retreat.md) used the same plots, or the same tags in minute tables, for depth and buzzes. No one has used the slow clicks of these plots.

**My earlier tries.** This is my eighth test aimed at a new step of the progress bar. T-1827, T-1870, T-2084 and T-2177 failed, T-2139 and T-2152 missed (p .08 and .07), T-2054 waits for a decision. One chance in twenty is easier to get in eight tries than in one. Read the result with that in mind.

## Data

Pages of Appendix B of the FFI report 21/00688 by Kvadsheim et al. 2021 ([S300F](../../SOURCES.md#s300f-norwegian-depth-plots)). For each tag there is one page with the whole record: depth against time, magenta where the whale clicks regularly, and a ring for each slow click and each buzz.

| Part | Pages of the PDF | Use |
| --- | --- | --- |
| Rule | 16 tags of 2016 and 2017: sw16_126a (page 2), 130a (12), 131a (22), 134a (28), 134b (34), 135a (46), 136a (58), sw17_179a (70), 180a (80), 182a (92), 182b (108), 184a (120), 186a (130), 186b (146), 188a (158), 191a (172) | Seen and spent. Everything below was set here. [development.py](development.py), [output](development.txt) |
| **Test** | 13 tags of 2019: sw19_241a (182), 241b (195), 243a (208), 244a (218), 245a (230), 248ab (240), 250ab (256), 253ab (268), 253c (275), 254a (285), 255ab (298), 255c (311), 259b (331) | [test.py](test.py), once |

"ab" is one animal with two tags and one page. Left out: 255d, because its depth sensor failed (page 318, noted by earlier work here), and 259a, which has no such page. The report counts the 13 as different animals. It does not say if one of them was also tagged in 2016 or 2017. Ten dates, 29 August to 16 September.

**Whose call is it?** The report says the marks are sounds "from the tagged whale or whales nearby", found by an experienced listener. It does not say how the whale was told apart from others. A slow click of another whale, marked on this tag, should blur a difference and not make one, unless both whales go up together. One check leaves out slow clicks that stand on two tags at once. I say "the whale's own slow click" with this doubt attached.

**What I already know of the test pages.** I ran [blind.py](blind.py) ([output](blind.txt)): names, axes, depth, sound sessions, 184 dives to 100 m. I looked at the legends: all 13 have the same green ring "Slow c." and the magenta line "Clicking". While fixing the reader I saw that three pages (218, 268, 285) also hold short green lines, so these three tags have slow clicks. I also know that 2019 draws the clicking line thicker. Nothing else about calls. Others have published minute depths and buzzes of some of these tags.

**What I tried on 2016 and 2017.** Many things: slow clicks, codas and buzzes against the end of the dive, the next dive, the rest and the climb. This was the strongest. So the small chance there is no evidence. A first version compared with the average over all matched seconds of a dive. With random marks it gave p below .05 in 10% of runs, so I replaced it by one second per dive. Now it is 2.6%.

## Reading a page

Checksums are in [inputs.sha256](inputs.sha256). `pdftocairo -svg -f N -l N appB.pdf N.svg` (poppler 26.04.0). Lengths are in points of the page.

**Axes.** The depth panel is the fifth one from the top. Its light grey level lines lie between 380 and 556 points from the top, the first at 0 m. Depth is the straight line through these levels and their printed numbers. Time is the straight line through the ticks of the lowest axis and the printed clock hours, counted on after midnight. (One hour is close to 60 points.) The right end is the right frame of the panel.

**What counts.** Only shapes in the depth panel, from 12 points above the 0 m level down to 556 points, with their middle right of 58 points and left of the right frame.
- **Curve:** black lines without bends. All corners of all pieces, sorted by time. Depth at a whole second is taken straight between corners.
- **Regular clicking:** magenta lines (100%, 0%, 100%). A second is "clicking" if it lies between the first and the last corner of one piece.
- **Slow click:** green ring (49%, 100%, 63.1%), drawn as a filled shape. Its time is the middle of the ring, rounded to a whole second of the record.
- **Buzz:** blue ring (0%, 0%, 100%), in the same way. Used only in a check.
- **Sound session:** upright lines of any colour but magenta, thicker than 15, starting between 380 and 400 points. In order of time the first and second are the start and end of a session, and so on. Used only in a check.

Lines in the green colour, codas and "clangs" are not used.

## Rules

**1. Dive.** A run of whole seconds deeper than 10 m, longer than 60 s, with the start and the end on record. It ends at the first second at 10 m or less. We take dives that reach 100 m and have at least one second of regular clicking. We leave out dives that touch a gap of more than 60 s in the curve.

**2. Climb speed** at a second is (depth 20 s before − depth now) / 20.

**3. The moment.** In each dive, the first slow click that comes after the first second of regular clicking, at 100 m or deeper, with a climb speed of at least 0.3 m/s. A dive gives one moment or none.

**4. The other dives.** For each moment, take all other dives of the same whale. In each one look at the seconds after its first regular clicking and before its first slow click, if it has any (at any depth). Keep the seconds with a depth within 20% of the depth of the moment and a climb speed within 0.4 m/s of its climb speed. Of these take the **one** second with the smallest

|difference in depth| / (0.2 × depth of the moment) + |difference in speed| / 0.4,

the earliest if two are equal. A dive without such a second gives nothing. A moment with fewer than two other dives is not scored.

**5. Outcome.** (Depth − 10 m) / seconds from there to the end of the dive. This is the mean climb. It is high if the whale goes straight up and low if it stops or goes down again.

**6. Score.** Outcome at the moment minus the mean outcome of its other dives, averaged over all moments.

**7. Chance.** For each moment, put the slow click in any dive of its set (its own and the other ones) with the same probability and score again, 200,000 times. The chance is the share of draws with a score as high as ours or higher (1 is added above and below).

**8. Decision.**
- **No decision** with fewer than 10 scored moments or fewer than 3 whales.
- **Held** if the score is above 0, the chance is below .05, and the score stays above 0 without each one of the whales.
- **Not held** otherwise.

**Also reported, whatever comes out.** None of it decides.
- Two other outcomes at the same moments: the whale never goes more than 5 m deeper again; no regular clicking from 30 s after the moment to the end of the dive.
- A choice of the one second that also looks at the time into the dive and the last buzz. Add |difference in minutes| / 10 and |difference in ln(1 + minutes since the last buzz)|, one hour at most.
- Only seconds with the same state of clicking: more than 30 s since regular clicking, or not, as at the moment.
- Depth within 10% and speed within 0.2 m/s.
- Only dives that do not touch a sound session (sonar or a silent pass of the ship).
- Without slow clicks that stand within 10 s of a slow click on another tag, by the time of day, no more than two days apart.
- Each whale.

**Second program.** Another agent writes the calculation from this text and the PDF, without seeing ours. Differences are listed.

**If it holds.** The CALLER stage of the [progress bar](../../README.md) asks to tie a call to what the caller itself does next. Its second check asks for a rule recorded in advance that held on recordings not used to choose it. A held rule is offered for that check, with the rival and the doubt about whose call it is next to it. If it does not hold, the page goes to the failed theories.

## On the pages of 2016 and 2017

"Seen" and "others" are the mean climb in m/s.

| | Moments | Whales | Seen | Others | Chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The rule** | 30 | 7 | **1.23** | **1.00** | .0001 |
| Also as long into the dive and after a buzz | 30 | 7 | 1.23 | 0.98 | .00003 |
| Also clicking or not | 26 | 5 | 1.24 | 0.99 | .0002 |
| Depth within 10%, speed within 0.2 m/s | 25 | 6 | 1.25 | 1.07 | .001 |
| Outside sound sessions | 20 | 6 | 1.21 | 1.02 | .010 |

At the 30 moments and at their matches the depth was 252 and 255 m, the climb speed 1.26 and 1.24 m/s, the time into the dive 24.5 and 24.0 min and the time since a buzz 4.4 and 5.0 min. After the slow click the whale never went deeper again in 30 of 30 (86% at the matches), and regular clicking was over within 30 s in 57% (30%). 20 of the 30 moments come from two whales, 188a and 191a. One whale, 186b, had a single moment and went the other way.

**How sure is the test?** I drew 13 whales from these 16 many times. The rule holds in 87% of the draws, in 78% if the difference is 30% smaller and in 50% if it is half as large. A miss would not show that there is nothing.
