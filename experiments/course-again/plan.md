# Plan: do companions change course together within ten minutes, on three dates that did not suggest it?

Written on 2026-12-24 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** In [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) companions off Dominica changed course together within some ten minutes. It is one of the few things about pairs that passed our tests. But the version that we now believe, whole compasses only, was chosen after the score, and its four dates are uneven: 1 April 2015 alone shows next to nothing. It has not been put to dates that did not suggest it.

**New dates.** 16 April 2014 (106a/b), 24 April 2014 (114a/b), 10 April 2015 (100a/b), S06. We had left them out because no shared clicks fix their clocks. [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) by @AndreyBobrov has since checked them with cameras, to about two seconds. Other questions have used these dates. Records end where a tag came off ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). The compasses of 106b and 114b are repaired with the accelerometer blamed (#1613, [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)).

**Measure, unchanged.** A course is the mean direction of the body along the surface over ten minutes, with length one. News is what the whale's own last ten and thirty minutes do not foretell about its next ten. The score is the agreement of the two whales' news at the same time, −1 to 1. The weights are frozen from the six old pairs: .48 and .32.

**Chance.** The second whale is moved round its own record by half an hour or more, 9,999 times. So two whales that swim north all day score nothing.

**Rule.** Agreement above chance with p ≤ .05: **repeated**. Otherwise **not repeated**.

**Power** ([output](plan-output.txt), whales of different dates side by side). 175 moments every five minutes. With 20% of the news in common, the size on the old pairs, the test says yes in 92% of made-up seas, with 10% in 39%, with none in 2%. **So a no would count against the old result.**

**Second, deciding nothing.** Each pair alone. Windows of 5, 20 and 30 minutes. Own weights. The magnetometer blamed. A second program with whales of other dates as chance.

**What the program was checked on.** The six old pairs with whole compasses give +.207, p .0001, 404 moments ([output](old-output.txt)), as in #1931 with the records cut (+.204).

**Seen before writing this.** That the courses of these pairs are alike below 100 m (cosine +.65, +.47, +.56), from [#2420](https://github.com/DenisSergeevitch/whales2human/pull/2420) today and from #2118. A shared course does not mean shared changes, and the chance here keeps a lasting one. In #1363 by @tutaf the same three pairs did not dive in step (−.05). No news of any two whales.

**What a yes would not show.** That one whale follows the other, or how. Shared prey or one current would do.
