# Plan · Does the order of codas have a direction?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · exploratory, on tables used many times before

## Question

If codas are combined by rules of order, some pairs should come mostly one way round: A then B, seldom B then A. Runs, moods and favorite types do not produce that. They look the same when a recording is played backwards. We ask if a direction seen on some days holds on **other** days.

Related: #1698 found too few cases to test if the order of two forms predicts which one returns. [T-1479](../theories/failed/greeting.md) compared the ends of a day with its middle. [T-607](../theories/failed/middle-order.md) reversed gaps inside one coda.

## Data and rules

**Main test:** [S02](../SOURCES.md#s02-pacific-codas) Pacific, in the order of `coda_number` (its last run of digits) inside `loc` and `date`, as T-1479 did. Days with fewer than 20 codas are left out, and 5 days that look sorted by click count: fewer than half as many falls in click count between neighbors as in the mean of 100 shuffles. Types are the published `coda_type`. A block is one clan on one day. A coda without a type or of another clan breaks the sequence. 185 blocks.

**Second set, reported without a verdict:** [S01](../SOURCES.md#s01-dominica-dialogues) dialogue table, each voice of an episode on its own, kinds as in [T-1560](../theories/current/agreement-scale.md). A block is one episode. Only 654 usable neighbors, too few (see below).

**Neighbors** are two codas in a row of different types. A pair of types counts if it occurs on two dates of the clan. The Pacific has 11,593 such neighbors.

## Score

For each date and pair of types, D is (A then B) minus (B then A), and M is their sum. The other dates of the clan give a **lean**: their D divided by (their M + 4). The score adds D × lean over dates, pairs and clans and divides by the sum of M × |lean|. We print it as a share of right guesses, 50% being none.

**Chance, without a model:** each block is played backwards or not by a coin, 10,000 times. This keeps every neighbor, run and count and removes only direction. One-sided p, limit .05.

**Prediction:** no direction shared between days.

If it is found, two rivals come before any rule of order: a slow trend through the day, which has a direction too, and numbering of codas that overlap. For the first we compare codas 5 places apart.

## Can the test see it?

Every block was turned by a coin, then some neighbors were put in one fixed order per clan. 40 worlds each, before any real score, limit .025.

| Neighbors in the fixed order | Pacific found | Dominica found |
| --- | ---: | ---: |
| 50% | 1 | 2 |
| 51% | 3 | 2 |
| 52% | 5 | 1 |
| 52.6% | 28 | 4 |
| 53.7% | 40 | 5 |

So the Pacific test would see even a loose habit if it held across a clan's days. A rule used by one group on one day would be missed.

## Limits

Catalogue order is taken as time order. Pacific neighbors often come from different whales, so this is the order in the group, not in one speaker. A second script without shared code will recount.

## Two more tables (23 December 2026)

Written after the Pacific result and before any direction in these two tables was scored. Only counts of files and neighbors and planted worlds had been looked at.

- **[S782M](../SOURCES.md#s782m-mediterranean-dialects) Mediterranean**, published types, two areas as groups, order by `codanum` inside a recording file.
- **[S28V](../SOURCES.md#s28v-caribbean-repertoires) Eastern Caribbean**, 1981–1995 and 2018–2020. The years 1996–2017 are left out: they overlap S01, and 2005–2010 are sorted by click count. Kinds as in the Dominica set above, one group, order by `coda#` inside a recording file.

A block is one recording file. Files of 10 calls or more are left out by the same rule for sorted days (13 and 26 files). Shorter sorted files cannot be recognized. Everything else is as above.

**Limit:** one-sided p .025 for each table. A table with p below it supports a direction, otherwise it is *not shown* there. No pooling with the Pacific.

Planted order that every neighbor obeys alike, 100 worlds each:

| Neighbors in the fixed order | 50% | 56% | 60% | 65% |
| --- | ---: | ---: | ---: | ---: |
| Mediterranean or Eastern Caribbean, the lower of the two | 0 | 51 | 100 | 100 |

So these tables can miss an order of 56 in 100 that the Pacific would show. They can answer for an order of 60 in 100 in all groups at once.

**Prediction:** no direction in either.

## Added 24 December, after the result

A rule of the program that this plan left out ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). In the second set, S01, calls of more than 10 clicks are all one kind, as in T-1560, whose plan did not name it. The main test uses the published types and is not touched. No result changes.
