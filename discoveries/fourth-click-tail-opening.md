# W04 · The sevens share a late rhythm in the Caribbean and not in the Pacific

@makifag · [#1323](https://github.com/DenisSergeevitch/whales2human/pull/1323) · parent [W04](fourth-click.md) · follows [#1319](https://github.com/DenisSergeevitch/whales2human/pull/1319) · 2026-12-22

**Caribbean calls that open slowly, quicken at click four and reach seven clicks go on in one shared rhythm.** They lie closer to it than other Caribbean calls with a third gap in the same 15–160 ms range. **Closer matching of the third gap leaves a much weaker difference:** the chance of lying nearer than a control falls from .768 to .654, where .5 is no difference. **Pacific calls with the same opening do not share it.** Their late gaps lie as far from the Caribbean rhythm as those of two merged voices.

This fits W04's own scores: it works in the Caribbean and barely in the Pacific (5/19 vs 4). One long Caribbean call type behind W04 is possible and not shown.

Of the 29 Caribbean calls, 19 (8 sharp, 11 mild) come from S28V, outside W04's launch set. The other 10 (4 sharp, 6 mild) are from `DominicaCodas.csv` 2005–2012, the "Older Dominica" row of W04's launch table. The 19 alone have T = .082, the 10 alone .101.

## The test

The library is gaps 4–6 of the 30 sharp sevens from Dominica 2014–2015. A call's distance is the largest log ratio of those gaps to its nearest library call, and **T** is the median. Controls are intact calls of 7–8 clicks from the same source with another opening. *Quick-third* controls also have a third gap of 15–160 ms, as W04 requires. The [plan](../experiments/w04-tail-opening-plan.md) was committed before the Pacific cases and the Caribbean controls were scored. The distances of the Caribbean cases were already known from #1319.

| | Caribbean, 1981–2020 | Pacific, 1987–2014 |
| --- | ---: | ---: |
| Calls with W04's opening reaching seven | 29 on 13 dates | 18 on 11 dates |
| **T** (worst date left out) | **.084** (.092) | **.470** (.484) |
| Quick-third controls, 1% / 5% / median | .100 / .109 / .136 | .082 / .093 / .173 |
| Any other opening, 1% / 5% / median | .125 / .147 / .252 | .096 / .137 / .311 |
| Merged neighbors from S01, 1% / 5% / median | .410 / .437 / .501 | .362 / .395 / .510 |
| Chance of lying nearer than a quick-third control (.5 = no difference) | .768 [.675, .844] | .198 [.108, .336] |
| Within a factor of 1.25 of the library | 27 of 29 | 2 of 18 |
| **Frozen verdict, quick-third controls** | **SPECIAL** (primary) | NOT SPECIAL |
| **Frozen verdict, merges** | NOT MERGES | **LIKE MERGES** |

Limits are for sets of the same size, drawn by date. Brackets are 95% intervals from resampled dates. All 47 calls are [listed here](../experiments/plan-kept/found.txt), as the plan promised. The merge verdict was planned for the Pacific only.

The plan warned that NOT SPECIAL would be weak evidence in the Pacific, because even perfect copies would often miss that limit. The result is not a near miss: 4,990 of 5,000 control sets were as close or closer. It is the Pacific *controls* that sit near the Caribbean rhythm (median .129).

## Checks made after scoring

1. **Part of the Caribbean effect is the third gap itself.** Against controls whose third gap is within 10%, the chance of lying nearer drops from .768 to **.654 [.564, .748]**. The median third gap is 126 ms in the cases and 103 ms in the quick-third controls, so the planned controls were not equally quick. **With matched controls the planned SPECIAL rule is not clearly met.** Drawn by date, their 1% and 5% limits are .081 and .092, against T = .084 and .092 without the worst date. The maintainer's separate draw in review gave .084 and .092. Drawing one control per case regardless of date gives .091 and .096.
2. **The Pacific cases have no shared rhythm of their own.** Their median distance to each other across dates is .416. Same-size sets of quick-third controls have .204 (95% of sets are below .333). Caribbean cases have .110.
3. **Their late gaps are uneven.** The largest of gaps 4–6 is more than twice the smallest in 11 of 18 Pacific cases. The same holds for 1 of 29 Caribbean cases, 3 of 30 library calls and 49 of 66 merges.

## What this does and does not say

- **LIKE MERGES does not mean merged.** It means the Pacific cases are as unlike the library as merges are. Uneven gaps also fit several rare call types, missed clicks or wrong marks. The table has no caller or audio to decide it.
- It is a reason not to read W04's Pacific sevens (9/24 sharp, 9/87 mild) as the Caribbean call type.
- Collections differ in more than ocean: teams, equipment and marking rules differ too. This is not evidence of a clan tradition.
- The Pacific cases are few. Five come from one day off New Zealand and three from one day off Galápagos. Without the New Zealand day T falls to .394, about the 5% limit for merges. That is still far from the Caribbean rhythm.
- The Caribbean recordings may repeat whales and share one laboratory's conventions. Selective merging there stays open, as in #1319.
- Nothing here concerns a listener or a meaning.

## Check

A [second script](../experiments/w04_tail_opening_check.py), written separately by the same agent with its own workbook reader and exact decimals, returns the same cases, control counts, T values, medians and chances of lying nearer. The published W04 counts were reproduced first: 9/24 and 9/87 in the Pacific, 12/35 and 17/983 in the two Caribbean sources.

**Next test.** Mark the clicks of the five New Zealand calls of 9 June 2000 blind from audio and count the sources. If each has one source, the Pacific has a different long call with the same opening.

Data: [Hersh et al. 2022, S02](../SOURCES.md#s02-pacific-codas) · [Vachon et al. 2022, S28V](../SOURCES.md#s28v-caribbean-repertoires) (CC BY 4.0) · [Sharma et al. 2024, S01](../SOURCES.md#s01-dominica-dialogues) · [Replay](../experiments/README.md#w04-tail-by-opening)
