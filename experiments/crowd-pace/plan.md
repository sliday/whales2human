# Plan: do sperm whales click faster when more of them hunt around?

Committed on 2026-12-24, 06:22 UTC, before the pace of any test whale below was compared with the number of whales around it. The paces were used for other questions. Owner @abarsegov, with a Claude Code agent.

**Why.** Hunting whales of one hour share a click pace, in the Gulf of Mexico so closely that a companion's clicks foretell a whale's pace as well as its own do ([page](../../discoveries/pace-of-the-hour.md)). Neither the clock nor ships and air guns explain it. Off California [large companies clicked faster than small ones](https://github.com/DenisSergeevitch/whales2human/pull/1979), and taking the number of whales out left an uncertain rest. That was seen after the score. If company sets the pace, a listener needs to know no more than how many whales are around.

**Seen so far.** In the first 321 files of the Gulf of Mexico ([output](development.txt), 355 whales) the interval between clicks is 3.3% shorter for each doubling of the whales heard within half an hour (1.8 to 4.9). For whales with nobody else heard at the same time it is 6.4% (2.9 to 9.9). Off Virginia to Florida and at the Northeast Channel we had seen that taking the number of whales out hardly changes how alike two whales are. So we expect little there.

**Measure.** Middle interval between a whale's clicks, as logarithm, against log2(1 + other whales), within a recorder. In the Gulf of Mexico the others are those heard within half an hour of the whale, elsewhere those in the same recording. Intervals from 4,000 draws of whole days. Program: [crowd.py](crowd.py).

| Test | Whales | Held if |
| --- | --- | --- |
| **Main:** Gulf of Mexico, the other 636 files of 2018 and both arrays of 2019 to 2020 | 1,010 on 99 days | the 95% interval lies below 0, **and** so it does for the 199 whales with nobody else at the same time |
| Northeast Channel, 2022 to 2025 | 4,992 on 437 days | the 98.33% interval lies below 0 |
| Inside the Gulf of Maine | 1,885 on 280 days | the same |
| Off Virginia to Florida, 2017 to 2020 | 8,459 on 714 days | the same |

**Why the second condition.** Among many whales a program can mix up the clicks of two, and every mix-up shortens the interval. A whale heard alone, with others only before or after it, cannot be mixed up.

**We expect** the main test to hold with 2 to 4%, and none of the other three. **Would we notice?** With paces moved to other whales and an effect planted ([output](power.txt)) both conditions are met in 72% of draws at 3%, 35% at 2% and 2% at 0. The first condition alone: 99%, 83% and 5%.

**Without a vote:** whales far from any other in angle, others at the same time in place of half an hour, no large males (intervals below 0.8 s), companies of four or more, each array and year, every day once.

**What it cannot show.** Whether company makes a whale click faster, or good food brings both company and pace, or small whales keep larger companies. The new hours of 2018 lie between the first ones, partly with the same groups.
