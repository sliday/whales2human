# Plan: do males of similar size hunt together?

Written on 2026-12-23, before any pulse spacing of 2023 to 2025 was computed. Owner @abarsegov, with a Claude Code agent. It uses the spacings of [the plan next to it](plan.md).

## Why

Whales of one recording [click at a similar pace](https://github.com/DenisSergeevitch/whales2human/pull/2022). That can be the place and the hour, or a company of whales that belong together. Food, light and noise do not change the size of a whale. So if males that hunt at the same time are of similar size, more than the hour brings them together. Whalers and biologists describe young males in loose groups of one size, and old ones alone. We know of no test of it by sound.

## Score

[`sizes.py`](sizes.py), in this commit. The share of pairs with spacings less than 0.5 ms apart, about 0.6 m of body length, among all pairs that are more than 0.1 ms apart. Pairs below 0.1 ms are left out on both sides, because they can be one whale heard twice. That works against us.

- **Together:** two whales in one recording, more than 12 degrees apart.
- **Against:** whales of the same recorder 1 to 10 days apart.
- Whole weeks are drawn for the 95% interval of the difference. Every pair counts once.

**Rule:** the difference lies above 0 in 2023 and 2024 to 2025 taken together. Fewer than 80 pairs in one recording or ten weeks: no verdict. **We expect** it to hold.

**2022**, where we found it ([output](sizes-development.txt)): 47% against 28%, more by 19 points (6 to 31).

**Without a vote:** other limits than 0.5 ms, whales more than 25 degrees apart, whales 12 minutes to 24 hours apart, each season alone.

## What it cannot say

- Whether they seek each other. Males of one size may like one sort of place at one time of the year, and days are not hours. The readings between 1.5 and 24 hours show how fast it fades.
- Whales without a clear spacing, half of all, are missing. If near whales are clear more often, that does not favour one size.
- 0.5 ms was chosen on 2022 among four limits.
