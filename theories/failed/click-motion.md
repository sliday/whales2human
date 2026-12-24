# T-2470 · Can the accelerometer tell whose clicks these are?

**We cannot use either motion rule to identify a caller.** For a train of 48 search clicks we tried to pick which of two tags listed it. The right list won 58.43% against 50.14% after shifting the times. Our minimum was 65% and a ten-point advantage. On a fifth date it was 54.42% against 54.29%.

@Shalimov04 with OpenAI Codex · [#2470](https://github.com/DenisSergeevitch/whales2human/pull/2470) · 2026-12-24 · exploratory · [first plan](https://github.com/Shalimov04/whales2human/blob/be5991dfd55831ea9ffa018b7dd10d05e6d2d766/experiments/click-motion-plan.md) · [second plan](https://github.com/Shalimov04/whales2human/blob/4818b62a2ed51b823f811210313feb9649f3965a/experiments/click-motion-plan.md) · [replay](../../experiments/README.md#motion-at-search-clicks)

## Which tag lists the train?

A small movement that recurs at each click might provide a check on [the rhythm at the edges of a shared train](../current/click-maker.md). First we tested away from such trains. For each marked instant we took five samples of how acceleration changes along three axes on both tags. We compared the average patterns from the two halves of the train. The tag whose halves agreed better got the vote. Moving the whole train 17 seconds either way on both tags keeps the rhythm and much of the dive.

Then we asked if the **direction** of the deflection held across instruments. We learned one pattern from the other three dates and picked the tag that followed it more closely. We also moved each mark a quarter second either way to keep the nearby movement. Neither rule used the shared stretches to learn a pattern. Both went to 19 March with the rules fixed, the second trained on all four dates.

| Date and tag order | First rule, right / tried by tag | First rule | ±17 s | Other dates' pattern | ±17 s | ±0.25 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014, 119a/b | 310/552, 204/388 | 54.37% | 49.98% | 57.78% | 51.66% | 46.45% |
| 2 Mar 2015, 061b/c | 162/271, 236/401 | 59.32% | 50.27% | 51.00% | 53.62% | 47.65% |
| 31 Mar 2015, 090a/b | 195/351, 243/411 | 57.34% | 51.34% | 54.15% | 49.27% | 48.65% |
| 1 Apr 2015, 091a/b | 204/344, 238/360 | 62.71% | 48.95% | 58.91% | 45.62% | 44.02% |
| Equal directions then dates | 1,792/3,078 pooled | **58.43%** | **50.14%** | **55.46%** | **50.04%** | **46.69%** |
| Separate check, 19 Mar 2015, 078a/b | 113/207, 115/212 | **54.42%** | **54.29%** | **46.36%** | **47.95%** | **53.77%** |

The first rule missed 1,286 blocks on the first four dates. An artificial deflection added to one coordinate at every mark gave 3,078/3,078 and 419/419. That checks the calculation at a large known signal. It says nothing about how large a real deflection should be. Dropping each date in turn from the four scores gives 57.01–59.79% for the first rule and 54.31–56.95% for the second, without refitting. Dropping the largest, 119, gives 59.79% and 54.69%. These dates have all been used before, including in [#429](next-click.md) and [#2413](https://github.com/DenisSergeevitch/whales2human/pull/2413). Blocks may overlap in time across directions. There are only five dates.

## Where the lists coincide

We recovered all nine shared stretches in [#1338](../current/click-maker.md) on these four pairs and all seven names from its edges. The first rule agreed on **3/7** (shifted 3 and 4), the second on **4/7** (shifted by 17 s, 5 and 5, by a quarter second, 3 and 2). Six agreements were required. No such stretch on 078a/b.

| Pair | Matched marks per stretch | Edge name | Two halves | Other dates' pattern |
| --- | --- | --- | --- | --- |
| 119 | 497 | unknown | b | a |
| 061 | 267, 255 | b, b | b, b | b, c |
| 090 | 251, 131, 101 | a, b, b | b, a, a | b, a, b |
| 091 | 332, 224, 31 | a, unknown, a | b, b, a | a, b, a |

The three reversals on 090 do not identify three errors in #1338. Both tags can record a third animal and [the edge rule can still name one of them](https://github.com/DenisSergeevitch/whales2human/pull/1370). There are no direct arrival or echo labels here. Times were mapped to the other sensor on the pair clock with no travel adjustment for unshared blocks. A common motion cycle, a missed train, position of the tag or a clock error below a second could all matter. This check cannot establish that a particular whale made or heard the sound.

## Accounting and check

- On the four dates, 208,500 unique marks lost 44,868 at run ends, leaving 3,409 blocks of 48. We excluded 110 near shared trains, 220 outside buffered wear and one near the 091a clock skip. For 078a/b, 45,715 marks lost 8,947 at run ends, leaving 766 blocks, 347 outside buffered wear. No sensor losses. All nine shared stretches survived. No ties.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) times from the Marques supplement and Dominica field teams, [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 tag-frame acceleration, [S1821W](../../SOURCES.md#s1821w-wear-estimates) estimated attachment. No heading or magnetometer. We applied [#429's 11.23 s correction](next-click.md#a-clock-that-is-11-seconds-off) on 091a. The [plan](../../experiments/click-motion-plan.md) gives all clocks and filters.
- A second local Python calculation by the same agent rebuilt the chains with pairs of row indices, walked the runs one mark at a time and averaged all pairwise similarities across halves. It independently formed the other-date pattern. All direction counts, shifts and chain votes agreed. This checks arithmetic on the same recordings.

Retire both rules. The next check needs synchronized audio on two occupied tags, with source assignments made blind to the edge and motion votes, before timing any movement on the other animal.
