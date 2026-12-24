# Plan: are rare coda types common types with one click missed or added?

**Exploratory, not a held-out test.** Every row of the Pacific table was read by many earlier pages, and we saw the median rhythm, size and dates of each type before writing this. No match between a rare and a common type had been computed when this plan was committed. The honest check here is planted worlds and shuffles, not fresh dates. The plan was committed locally and was not public before the score.

@yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · parent [T-1554, #1554](https://github.com/DenisSergeevitch/whales2human/pull/1554) · [program](rare_types.py)

**Question.** [S02](../SOURCES.md#s02-pacific-codas) lists 29 types of 4 to 9 clicks that each hold under 5% of the codas of their click count: 3,674 of 18,976 codas. (Two more labels, 3 rows, belong to another click count and are left out as slips.) How many of these codas could be a common type with one click missed, or one added, by the person or program that marked it?

This is about the table, not about meaning or listeners.

## What is new

| Nearest work | What it did | What is left |
| --- | --- | --- |
| T-1554, [#1554](https://github.com/DenisSergeevitch/whales2human/pull/1554), open | What missed clicks do to a slope | What they do to the list of types |
| [T-780](../theories/failed/splice-slot.md), [T-1308](../theories/failed/extra-mark.md) | Tried to repair single codas and failed | We repair none, we count |
| [T-867](../theories/current/six-deletions.md) | Which click of a six to delete to get a five | Asked of whole common counts, not of rare types |
| [T-1169](../theories/failed/coda-1169.md) | Whether rare types appear together | Took the types as given |

## Method

- **Common type:** at least 5% of the codas of its click count (59 types, 3 to 10 clicks). **Rare type:** under 5%, 4 to 9 clicks.
- **Match.** A rare coda matches if every gap is within 10% of a coda of one common type *on the same date* with one click left out (missed), or if leaving out one of its own clicks makes it equal such a coda (added). Tolerance and merging are T-1554's. The best parent and click is the pair matching the largest share of the type.
- **Independent worlds** (2,000 per type). The type is moved to a random rhythm in the cloud of the other types of its count. Its codas keep date, duration and scatter. The same search runs, best parent and click included.
- **Planted worlds** (100 per share, 0 to 100% in steps of 10). That share of the codas is replaced by real codas of one common parent (weighted by its codas on those dates) with one click missed or added. The source coda leaves the table. They give the chance of finding the effect, the right parent, and the share explained with 95% limits.
- **All types together.** The share of all rare rows matched is read against the same planted worlds.
- **Real control.** Common types go through the same search as if they were rare (400 worlds).
- **Rate.** Wrong counts reach at most 5% of codas on Dominica tags (T-1554). A parent must not need more. The number of rare rows that 5% wrong counts can make in the whole table is computed directly. No rate is known for the Pacific.
- **Same recordings.** The parent is chosen on *other* dates, then ranked among the common types of its count by how often it stands on the rare type's dates, against its share in the clan. The same within 5 places in a date's list.
- **Not possible.** The table has no loudness, no caller and no time of day. The list number follows recording order only as far as we can guess (neighbours share a type in 33% of cases, 19% if shuffled). So "same minutes" is only "near in the list", and distant or faint callers cannot be tested.

## What planted worlds showed (before any real fit)

First version: 5% false finds or fewer, but real errors at the largest share that dates allow (about half of the rows, as many rare codas have no such parent on their date) were found in only 52% (missed) and 56% (added) of worlds. Comparing with the whole clan in place of the date was no better (46% and 41%), so the date stays. The planted parent now weighs by its codas, and the reading of all types together was added. **So most single types cannot be cleared by this search.** The count that errors can make at a given rate does not depend on it.

That count is known already: a missed inner click lands nearest to a rare type in 33.8% of cases, an added inner click in 28.2%, end clicks in 15 to 19%.

## Reading, fixed now

| Result for a type | Reading |
| --- | --- |
| Best match no better than independent worlds (Holm over types and both directions, .05) | Not explained |
| Better than chance, parent needs a wrong count in more than 5% of its codas | Fits, too many to be errors |
| Better than chance, 5% or less | Can be errors. A real related rhythm would look the same |

The headline is the share of the 3,674 rows that can be errors. If common types pass the search as often as rare ones, a good match says that coda rhythms resemble each other and does not say that rare types are errors. If planted full shares are found in under 80% of worlds, "not explained" is reported as "not decided".
