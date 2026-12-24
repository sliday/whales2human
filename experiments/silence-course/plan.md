# Plan: does a whale leave its companion's course when the companion falls silent?

Written on 2026-12-24 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** In [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) we asked 27 things at once: nine sounds of a companion, three kinds of turning. The strongest cell said that a whale moves away from its companion's course after the companion has fallen silent. As scored the map missed its limit. With the depth records cut where tags had come off ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)) it passes, but not without one date and not in a second program. We called it a lead. A lead picked from 27 cells on five dates needs other dates.

**New dates.** 16 April 2014 (106a/b), 24 April 2014 (114a/b) and 10 April 2015 (100a/b), S06 and S429C. Our map left them out, because no shared clicks fix their clocks. [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) by @AndreyBobrov has since checked their tag-on times against the clocks of cameras: within each pair they agree to about two seconds. Other questions have used these dates. That their pairs swim a common course below 100 m is known from [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118). This question has not been put to them.

**Compass.** 106b and 114b have one axis with a wrong sign (#1613). We blame the accelerometer, as #2118 finds more likely, and repair by the method of #1613. The other reading is run as a check.

**Measure, unchanged.** The angle between the listener's course of the last minute and the caller's course of the last minute, less the angle between the listener's next three minutes and that same course of the caller. Below zero: the listener moves away. Taken out: the caller's own depth, speed and turn, the present angle, and a mean for each listener. Moments every ten seconds, not within 330 s after clicks listed on both tags.

**The rule.** One cell: "stopped clicking, 1 min" (silent for 30 to 90 s after steady clicking). Chance: each caller's record slid by 10 to 40 minutes, 4,999 times. **Repeated** if the effect is below zero with one-sided p ≤ .05. Otherwise **not repeated**.

**Second, deciding nothing.** "Clicking now", foretold above zero. Each date alone. Only moments when the listener itself clicks: a listener that has fallen silent too is about to rise and to turn for its own reasons. The magnetometer blamed. A second program with other code.

**What the program was checked on.** On the five old dates it gives −12.3 and +7.8 degrees on 24,887 moments, where the map gives −12.1 and +7.8 ([output](old-output.txt)).

**Power** ([output](plan-output.txt), records slid only). About 11,300 moments and some 24 silences. A change of −12 degrees is found in 70% of tries, −8 in 41%. So a miss would weaken the lead and not end it.

**What a yes would not show.** That the whale answers the silence. Both may come to the end of a hunt at the same time, and a common course ends with the hunt.
