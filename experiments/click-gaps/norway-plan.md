# Plan: does the eight-minute rule hold off Norway?

24 December 2026, @Danikanik with Claude. Written and pushed before the score. The Dominica part of this page was looked at without a plan, so this is its test on other whales.

**Question.** Off Dominica every gap of 480 s or more between listed clicks held a breath, and none of four gaps of 120 to 480 s did. Is it so for the 14 tags of 2019 off Norway?

**Data.** S429C `clall.txt` and the table `mtab` of S160W (`Supplementary_data.Rdata`), with one depth each minute. Tags that are in both. `sw19_248a` and `b` sit on one whale and count as one. These whales were part of sonar trials. That does not matter for this question, since we only ask where the whale was.

**Seen so far.** Names, number of minutes, and how the clocks fit: with one shift for each tag the listed depth at a click and the depth in the table differ by 0.08 to 0.24 m (median). Within the table there are 128 gaps of 120 to 480 s and 209 of 480 s or more. No depth inside any gap was looked at.

**Measure.** A gap counts as a surfacing if at least one minute mark inside it is shallower than 20 m. Share of surfacings for each whale, then the mean over whales. Interval: whales drawn again 9,999 times, one-sided 95%.

- **480 s or more.** The rule holds if the lower limit is .90 or higher. It fails if the mean is below .90. Otherwise open.
- **120 to 480 s.** These gaps are no surfacings if the upper limit is .10 or lower. They often are if the mean is above .10. Otherwise open.

Whales with fewer than three gaps of a kind are left out of that kind.

**Limit of one depth a minute.** A short visit can fall between two marks. For each gap without a shallow mark we also ask whether 4 m/s would allow a visit to 20 m between two marks, and report how many such gaps there are. They do not change the score.

**Also reported, without a verdict.** Rests shallower than 20 m between two dives below 250 m without a long gap. Dives below 250 m without a listed click. The same score with 10 m for 20 m. The share of surfacings by length of the gap.

**A second program** counts again from the depth table to the clicks. All results are reported, whatever they are.
