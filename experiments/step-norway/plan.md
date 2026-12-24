# Plan: do male sperm whales off Norway turn more slowly when their clicks are further apart?

Written on 2026-12-23 by an AI coding agent under the direction of @boris-timofeenko, before any turning of these whales was set against their clicks.

**Question.** Off Dominica a searching sperm whale turns its nose sideways more slowly when its clicks are further apart, so that the step from click to click stays about even ([T-1894](../../theories/current/scan-step.md)). All that rests on 20 to 23 tags of females and young from one island. Does it hold for other whales in another sea?

**Data.** The table of click trains of Isojunno and colleagues (S299R): males off Norway in 2016 and 2017, 15 tags. For each train of usual clicks it gives the start, the length, the median gap, the number of clicks, the depth, the pitch and the heading of the whale at its start. Only rows marked `BP`, before any sonar. The table has served other questions here. We know of none that set heading against the gap.

**The measure is coarser than off Dominica.** There the nose was followed second by second. Here only the heading at the start of one train and of the next is known, some 50 s apart. **Tried on Dominica first:** the turn between moments 20, 40 and 60 s apart, as log(turn + 3 degrees), goes with the log of the gap with slopes of −0.70 (−0.88 to −0.52), −0.72 (−1.08 to −0.38) and −1.16 (−1.63 to −0.67). So the tie can be seen in this way, and it comes out weaker than −1.

**Who qualifies.** Trains of 8 clicks or more with a median gap of 0.25 to 3 s, below 50 m, pitch within 60 degrees at both ends, 15 to 120 s to the start of the next row. The time between is the train and the pause after it. A chase that follows begins after it, so none lies within. Dives (no silence of 300 s) with 5 such trains, tags with 40.

**Score.** Within dives: log(turn + 3 degrees), the turn times the cosine of the pitch, on the log of the gap. Taken out: log of the time between, depth and its square, time in the record, pitch with and without sign, and whether a chase comes right before or after the train. Mean over tags, weighted by the root of their trains. Chance: the turns of each dive moved round against its clicks.

**Vote:** slope below zero, one-sided p < .025, and the 95% interval over dates below zero.

- Passes and lies between −0.4 and −1.6: the tie of T-1894 holds in another sea and the other sex, at the size seen off Dominica.
- Passes above −0.4: a weaker tie.
- Fails with an interval above −0.4: it is a matter of Dominica.

**The rival that Dominica could not test is prey.** A whale near prey clicks faster and turns more. The lists of Dominica hold no buzzes. Here the chases are marked, so the vote has them taken out, and the score without this is shown beside it. If the tie is made by prey it fades with them.

**What this cannot tell:** scan or gaze, and whether the step is even in the strict sense, since the turn is known only over 50 s.

**Power, before the score:** 10 tags on 8 dates, 2,092 trains, median gap 0.62 s, 52 s between headings, a turn of 10 degrees in the median. A true slope of −0.3 is found in 84% of made-up sets, −0.5 in 99%, with 2% false alarms.

**Second program.** No shared code: pairs of trains of one dive with like depth, like time between and like pitch, and gaps that differ by 10% or more. How often does the one with the longer gap go with the smaller turn a second?

---

**Note of 2026-12-23, after the score,** asked for by @YevgeniyMovsesov. The trial on Dominica was run before this plan with a program that was not in the commit. It is `coarse.py` now, unchanged in what it does: stretches one after the other, deeper than 200 m and than *half* the greatest depth of the dive (the later programs use 70%), the net change of bearing *not* reduced by the tilt, 8 clicks or more, and no gap below 0.25 or above 4 s that starts within. Depth, place, its square, and the tilt with and without sign are taken out within dives. The interval draws tags and not dates.

**Second note, of 2026-12-24, after the score.** "Only rows marked `BP`, before any sonar" was wrong as a description of the table: `BP` rows also stand between and after the exposures. @DenisSergeevitch found it. What the plan asks for is time before any sonar. `before_sonar.py` cuts each tag at its first row of `CAS`, `HPS` or `MPS`. Rows after an approach without sonar (`NS`) are kept. All programs were run again on the cut table, unchanged. Both versions of the vote pass.
