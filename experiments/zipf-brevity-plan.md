# Plan · Are common coda types short?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · exploratory, on a table used many times before

## Question

In human languages common words tend to be short (Zipf's law of brevity). [Youngblood 2025](https://masonyoungblood.github.io/whale_efficiency) reports the law in two of five whale species with named elements. We found no test of it on codas in this project. We do not know whether that paper scored coda types.

**The plain law can be empty.** A type here is a click count plus a rhythm. More clicks allow more rhythms, so each long type gets a smaller share even if whales did not care about length. The real test is **among types with the same click count**: are the common ones quicker?

Related: [T-1121](../theories/current/coda-1121.md) compared the use of one type by two clans with its duration in each. Here we compare types within a clan.

## Data and rules

- [S02](../SOURCES.md#s02-pacific-codas) Pacific table, SHA-256 checked in the script. Rows with a clan, a type and 3 clicks or more. 22,829 codas, seven clans.
- **Type**: click count with the published `coda_type`. **Day**: `loc` with `date`.
- **Use** of a type in a clan: its share of the clan's codas on a day, averaged over all the clan's days, including days without it. A type counts in a clan with 5 codas or more on 2 days or more.
- **Duration** of a type: median over all its codas in all clans of the summed gaps.
- 95 types remain, 30 to 71 per clan.

## Score

For each clan take all pairs of its types and count (longer is more used) minus (longer is less used), divided by the untied pairs. Average the seven clans. Negative means brevity.

1. **Plain law**: all pairs of types.
2. **Same count**: only pairs with equal click count. This is the main test.

Chance: the durations are dealt anew to the types, 20,000 times, in the same way for all clans, for test 2 only inside a click count. Two-sided p, limit .025 for each test.

**Prediction:** the plain law holds and the same-count test does not show brevity.

## Can the test see it?

The real use of types was dealt anew inside each click count and tilted toward quick types, 100 worlds each, before any real tau was computed.

| Tilt, in log use per SD of duration | Median tau | Found |
| --- | ---: | ---: |
| 0 | −.00 | 3 |
| .15 | −.09 | 23 |
| .30 | −.15 | 79 |
| .45 | −.22 | 98 |

A tau near −.15 would usually be found, −.09 usually not.

## Checks

- **Missed clicks.** A coda with a missed click becomes a slow, rare type one click shorter, which would look like brevity. We repeat both tests on types whose longest median gap is under 1.5 times their middle median gap.
- Each click count alone. A second script without shared code.

Limits: types were made by clustering intervals, clans were defined by their types, clans share types, and recordings are what people happened to collect. Duration is not proven to be a cost for the whale.

## Added 24 December, after the result

A rule of the program that this plan left open ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)): the two-sided p counts the shuffles that lie at least as far from the **mean of the shuffles** as the real value, not from zero. No result changes.
