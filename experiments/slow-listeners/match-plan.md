# Plan: do two whales that make slow clicks within minutes of each other do so at the same pace?

Written on 2026-12-23 after a look at 2023 and before any pair of 2022 or 2024 to 2025 was compared. Owner @abarsegov, with a Claude Code agent.

## Why

Hunting whales do not react when another whale begins to make slow clicks ([test](plan.md)). Yet now and then two whales make slow clicks in the same recording. Do they do it at one pace? The gap between slow clicks is steady within one bout and differs from bout to bout, 4.7 to 7.2 s in nine of ten. If two callers match it, one of them has listened.

## What 2023 shows ([output](match-development.txt))

Two bouts in one recording, from directions more than 15 degrees apart, both steady within 8%: 17 pairs in 12 recordings. In 65% of them the paces lie within 5% of each other. If the second bout comes from another day it is 25%. In recordings 20 and 40 minutes apart it is 40%, 1 to 4 hours apart 31%.

This was found while looking for something else and rests on few recordings. **It is likely to shrink.** We looked at two limits for the steadiness, 12% and 8%, and took the one with the larger difference.

## Rule, for 2022 (AMAR511) and April 2024 to April 2025 (AMAR370) together

- **Pair:** two bouts in one recording, more than 15 degrees apart, both steady within 8%.
- **Score:** the share of pairs whose middle gaps lie within 5% of each other, every recording weighing the same.
- **Chance:** the second bout of every pair is changed for one 3 to 30 days away, 2,000 times.
- **They match** if at most 2.5% of these draws score as high. Fewer than 15 recordings: no verdict.

Counted without looking at a pace: **35 pairs in 26 recordings** in 20 weeks. If the true share is 50%, the test finds it in about four of five cases, if it is 40%, in about half.

**We expect** it to hold, with a share of 40 to 55%.

**Seen before:** all bouts of these years, their number, and the spread of their gaps taken together. Not which bout goes with which.

## If it holds

It would show that two whales within hearing of one recorder make slow clicks at one pace. It would not show who follows whom, nor that they listen. Rivals, looked at without a vote:

- **One whale heard from two directions.** A whale moves less than 500 m in the five minutes between two bouts. More than 40 degrees apart it must be another whale, unless it is very near.
- **An echo.** It would keep one delay to the caller. In 2023 no pair did.
- **The same hour, not the other caller.** Then recordings 20 and 40 minutes apart should match as well.
- **Whales of one size.** The pace may go with size, and whales of one size may travel together. This test cannot tell.

## Outcome

Scored once on 2026-12-23, 08:55 UTC ([output](match-test.txt)). **Not confirmed.** In 27% of the pairs the paces lie within 5% (12 to 45%), against 23% with a bout from another day (p .29). Nor do 58 pairs that include less steady bouts match, 26 against 22%. The 65% of 2023 came from picking what stood out. We drop it.
