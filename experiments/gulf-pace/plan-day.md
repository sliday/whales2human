# Plan: do whales in the Gulf of Mexico click faster by day too?

Committed on 2026-12-24, 05:51 UTC, before the pace of any whale of these arrays was sorted by the hour of the day. The paces themselves were used for the plans before this one. Owner @abarsegov, with a Claude Code agent.

**Why.** Whales heard at once in the Gulf of Mexico have a similar pace, and it lasts for about an hour. We do not know what sets it. The clock is one candidate. [At two of four regions](https://github.com/DenisSergeevitch/whales2human/pull/2273) hunting whales leave less time between clicks by day: 9% at the entrance of the Gulf of Maine, 4% off Virginia to Florida. Inside the Gulf of Maine and in the Pacific that was not confirmed.

**Measure, the same as there.** Logarithm of a whale's middle interval between clicks, less the mean of all whales of that array within 7.5 days (five or more). Mean from 6 to 15 hours less mean from 18 to 24 hours, mean solar time. Interval from 4,000 draws of whole weeks. All four tables: Canyon 2018 (first files and the rest), Canyon and Slope 2019 to 2020. Program: [day.py](day.py).

**One test.** Held if the 95% interval lies below 0. The opposite if it lies above 0. Fewer than ten weeks with whales on either side: no verdict.

**We expect** that it holds, with about 4 to 9%. With the clock of every week turned by a random amount ([output](power-day.txt)) the rule is met by chance in 3% of draws. It would find 4% in 57% and 9% in 99% of draws. So "not confirmed" would speak against 9% and leave 4% open.

**Without a vote:** every day counted once. 2018 and 2019 apart. Intervals below 0.8 s only. The curve of the day in steps of three hours. How alike whales heard at once are before and after a curve of the day is taken out, fitted without the week in question.

**What it cannot show.** Why, and whether the same whales change or others take their place.
