# Plan: do two known whales of a family change their calls on the same days?

@makifag with Claude Opus 5.6 · 23 December 2026 · written before scoring

## Why

If calls go with occasions, whales that were together on a day should lean the same way on that day, each away from its own habit. [T-1756](../theories/current/topic-words.md) looked for bunching of types over whole days in clans and found that days mix whales, groups and moods. It asked for units with known callers. This test holds the caller fixed.

**What it cannot tell:** a shared lean may come from a shared occasion, from copying in an exchange, or from one whale's calls credited to two. No shared lean speaks against all three as large effects.

## What we saw before writing this

A count of named callers for each day, and for 23 days the four commonest types of each caller. No statistic was computed. Two whales (5722, 5981) visibly keep to one type. So this is exploratory, and the day table is not blind. Choices below follow the question and the earlier power check, which used only numbers of calls.

## Data

[S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`. Rows with one named caller (`IDN` not 0, not 9999, no slash or question mark) and a type without `NOISE`. A whale-day needs 3 calls or more, a whale 2 such days or more. A pair is two whales of one unit on one date. Dates are read in both formats of the file.

## Measure

1. For each whale-day: square roots of the shares of all types.
2. Subtract the mean over the days of that whale, days weighted equally.
3. For each pair on one day: the dot product of the two remainders. Sum over pairs.
4. Shared part = this sum divided by the sum of the products of the two lengths. 1 means the same lean, 0 none.

**Chance:** the days of each whale are shuffled among its own days, 10,000 times. One-sided p, because an occasion makes whales alike.

**Second shuffle:** only within the same whale and year. It removes slow change of a family's calls.

## Reading, fixed now

- **Shared days** if p ≤ .05 in both shuffles.
- **Shared years, not days** if only the first is ≤ .05.
- Otherwise **not shown**. Then the planted worlds say what is ruled out.

**Planted worlds.** Types are drawn for the real whale-days from each whale's own mix plus a lean of the day. The size of the lean is set so that the spread of days within whales equals the real one. A part of it (0, .25, .5, .75, 1) is common to all whales of the unit on that day. 400 worlds for each part. A part is *ruled out* if at least 95% of its worlds have a larger shared part than the real one. The test is *too weak* if it finds a part of .5 in fewer than half of the worlds.

**Also reported, deciding nothing:** the share of `1+1+3` alone, each unit alone, without each whale in turn, and at least 5 calls for a whale-day.

A second program without shared code recomputes the shared part and both p values.

## Added 24 December, after the result

Rules of the program that this plan left open ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). No result changes.

- Both p values compare the **sum** of step 3 with its shuffles, not the shared part of step 4.
- In the planted worlds the lean of a day is normal on the logarithm of the shares. Their p values use 999 shuffles, and *finds* means p ≤ .05 in both shuffles.
