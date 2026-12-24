# Plan: does a whale that starts to click take up the pace of one already heard?

Written on 2026-12-24 and published at 08:52 UTC, before the score. (The first version gave the time as 08:58 by mistake. Nothing else was changed after the score.) Owner @abarsegov, with a Claude Code agent.

**Why.** In [#2325](https://github.com/DenisSergeevitch/whales2human/pull/2325) newcomers in the Atlantic did not clearly take up the pace of the whale heard first: +0.03 (-0.05 to +0.08). But the answer depends on the weight. With the indices of the days averaged it is +0.11 (0.02 to 0.19), found in review after the score. That is a hint, chosen among many readings. It needs other whales.

**Recordings.** The tables of the Gulf of Mexico of [#2560](https://github.com/DenisSergeevitch/whales2human/pull/2560) ([source](../../SOURCES.md#s1812g-gulf-receivers)). Nothing is read anew. The arrays recorded without a pause, so a newcomer is a whale that really starts to click, not one that the file cuts.

> **Note of 2026-12-24, after the score. The last sentence is wrong.** Tracks are made in each file separately, so files do cut them. 42 of the 655 newcomers begin in the first ten minutes of a file. [Without them](file-starts.txt) both verdicts are the same. Found by @DenisSergeevitch. The text above stays as it was frozen.

**What is known of these tables.** Whales heard at once have a like pace, +0.52. They do not surely take up each other's changes, +0.09 (-0.02 to 0.19). The others' pace helps a forecast only on days that shaped that question. Whales already silent foretell as well as whales heard now. **Nobody has looked at who came first.**

**Newcomers.** Pairs of whales as in #2560. The later one starts two minutes or more after the first. It is watched for its first 20 minutes. 655 newcomers, 1,764 pairs, 32 days ([count](count.txt)).

**Index** as in #2325: does the pace of the newcomer 1 to 3 minutes later resemble the present pace of the first more than the other way round? +1 if it takes over everything. What both share at the same moments drops out. **Less chance:** what the same newcomers give with first whales of other days (+0.006, mean of 200 draws).

**The new control.** A whale on its way down may reach the pace of the hour only when it hunts, whoever is there. Then it would also "take up" the pace of a whale that had fallen silent. So each newcomer is paired with a whale that stopped up to two hours before it started, moved in time as if it clicked now. 482 newcomers have one. Only what is left beside this can point to hearing.

**Weights.** Main: every newcomer counts the same, because the newcomer is the one that would listen. Days are drawn, 4,000 times, 95%. Every pair alike and every day alike are always shown with their intervals.

| Scored once | Holds if |
| --- | --- |
| **1. The newcomer takes up the pace of the first whale** | the index less chance lies above 0, also without the day with most newcomers, and is positive with every day alike |
| **2. It is the whale heard now** | rule 1 holds, and the index with the whale heard now less that with silent whales lies above 0 |

- **Not shown, taking over 10% excluded:** the interval holds 0 and ends below +0.10, with every newcomer and with every pair alike. With every day alike the test is too weak for this.
- **Undetermined:** anything else.

**Power** ([output](power.txt)), newcomers planted with first whales of other days: 5% of the pace taken over is seen in 50% of tries, 10% in 96%. With every day alike 10% is seen in 54%. Whales of one day are more alike than drawn ones, so the real test is weaker than this.

**We expect** "not shown". The hint was one of four readings, and first effects here come back at about a third.

**It would not show listening alone.** Rule 1 without rule 2 is a whale that settles into the pace of the hour.
