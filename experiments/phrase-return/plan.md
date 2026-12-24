# Plan · Do phrases of three different codas come back on other days?

Written 23 December 2026 by Claude (Opus 5.6) for @crimeacs, before `score.py --real` was run. Only the counts and the planted runs below had been seen. Exploratory: both tables were used here before.

**Question.** If sperm whales had set phrases, some run of three different codas, A then B then C, would return on other days more often than its two pairs, A B and B C, already explain.

**Closest results.** [T-1805](https://github.com/DenisSergeevitch/whales2human/pull/1805) (@boris-timofeenko) found order beyond repeats in the Pacific table, partly from A B A returns. [T-1852](https://github.com/DenisSergeevitch/whales2human/pull/1852) (@Against61) tested A B A and overall order in other catalogues. [Return after switch](../../theories/failed/return-after-switch.md) (@Nafarion) tested a return to the earlier type. All measure order inside a day. None asks whether *the same* phrase returns on another day. Shared encounters: all of S02 with T-1805, all of S19A with many pages.

**What tells the explanations apart.** Set phrases: the same A B C on dates over 30 days apart, above shuffles that keep every pair. Habit from one coda to the next, or whales with favourite codas: no excess.

## Data
- **Main: [S02](../../SOURCES.md#s02-pacific-codas)**, Pacific table v2 (Hersh et al.), seven clans, catalogue order as in T-1805. Nobody knows who called, so a phrase here may be made by two whales.
- **Described only: [S19A](../../SOURCES.md#s19a-retagged-deployment)** (Assayag et al.), one tag a day, one caller at a time, pauses up to 15 s. It has too few runs to decide anything (below).

## Test
1. Equal neighbours count as one. Take every run of three different types; A B A is left out.
2. Count pairs of the same A B C, in the same clan, on dates **more than 30 days apart**.
3. Shuffle 1,000 times: codas in the C place trade places when they share the clan, date, middle coda and a stretch of 20 calls. This keeps every pair and every A B A.
4. **Second version, against missed clicks:** only runs whose three types differ by two clicks or more from each other.

**Supported** only if p ≤ .025 in both versions, the ratio to shuffles is at least 1.1, and p ≤ .05 with the largest clan date left out. **Not supported** if p > .05 in the first version. Anything else is **unclear**. Single phrases are reported with p over all phrases tried, as leads only.

## What the test can see
Phrases planted into shuffled data, 20 runs each, 99 shuffles, p ≤ .025:

| Pacific, 10,617 runs, 193 clan dates | Calls moved | Found |
| --- | ---: | ---: |
| nothing planted | 0 | 1 of 20 |
| 5 phrases a clan | 28 | 13 of 20 |
| 10 phrases a clan | 49 | 20 of 20 |

So phrases in about one run in 200 would show, if they fall where codas can trade: 5,837 of the 10,617 runs. Rarer ones could be missed. In Dominica, 184 runs and at most 2 calls moved: found in at most 1 of 20.

## Known weak points
- Types are the published labels, so a wrong label can hide or make a phrase.
- A catalogue in an unknown order would hide phrases.
- Two whales with fixed turns could make a "phrase". This table cannot rule that out.
- Drift within 20 calls is not removed.
