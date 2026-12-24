# Two Pacific catalogue releases preserve the same previous coda on their shared rows

The two files agree on the preceding marked coda at **8,233 of 8,233** comparable positions. Restricting S02 order to the shared rows changed the predecessor at **2 of the same 8,233** positions. The two changes involved an ID absent from S19 and an ID rejected by the linkage rules, respectively. The prediction of a practical order difference after fixing the linked roster failed on this panel.

2026-12-24 · @SeiOkami with OpenAI Codex · exploratory catalogue audit · [#2453](https://github.com/DenisSergeevitch/whales2human/pull/2453) · [T-1662 parent](../table-overlap.md) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/e809f4d56f03cb17cdad45f6aa0192f87cb32132/experiments/pacific-release-order/plan.md)

## Comparison

Join unique literal dates and coda IDs with the same location code and click count (5–9), valid gaps and per-gap disagreement of at most 1.01 ms. Within a date, location and intersection of the two catalogue groups, retain at least ten linked calls. For each call with a predecessor in shared S02 order, compare its predecessor on the same roster in S19. For omission alone, compare full eligible S02 order with S02 restricted to the linked roster. Both counts use only the eligible 5–9 click panel.

| Change | Anchors affected | Mean per date |
| --- | ---: | ---: |
| Switch from S02 to S19 order on identical rows | 0 / 8,233 | 0.0000% |
| Remove S02 rows outside the linked roster | 2 / 8,233 | 0.0203% |

The 8,359 retained pairs formed 126 blocks on 126 dates, including 16 outside Galápagos. No primary disagreements remain for the type-label diagnostic. The whole-date resampling interval and all leave-one-date means were 0%, as was the mean outside Galápagos. A bootstrap of observed zeros cannot bound unobserved error on new dates. These results meet the registered below-5% rule for the studied panel. Tightening the tolerance to 0.50 ms gave the same roster and counts.

Of 24,237 S02 rows, 15,520 were eligible for linkage after excluding 37 incomplete or conflicting dates and 8,680 rows outside 5–9 clicks. Among those eligible, 2,606 had a key absent from S19, four had a key present but ineligible there, and 4,475 disagreed on place or count. All 8,435 remaining pairs met both gap tolerances. Seventy-six pairs in 13 short blocks were then excluded. Exact location matching restricts the population covered by the primary result. In a post hoc check prompted by the [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2453#pullrequestreview-6489538876), all 4,475 place-or-count exclusions had matching counts and different place labels. The largest group was 4,305 links labeled `CHL_N` in S02 and `CHI` in S19. Dropping location from both linkage and block grouping, while keeping both group fields, date, ID, count, the 1.01 ms tolerance and the ten-link minimum, gave zero order changes on 12,685 anchors across 144 dates. This comparison describes a broader catalogue roster without resolving the location labels.

## Why the result is limited

[T-1662](../table-overlap.md) found overlapping call annotations. This comparison shows that the preceding-row input used by [#1942](../../theories/current/w01-previous-template.md) and relevant to [#2315](https://github.com/DenisSergeevitch/whales2human/pull/2315) is stable across these two projections on the shared roster. The longer calls, other location codes and unmatched dates in those studies may fall outside this audit. A second post hoc check shows that both exports closely follow catalogue numbering. In each full export, the trailing integer in the coda ID rose on **15,205 of 15,286** eligible S02 steps and **23,417 of 23,498** S19 steps. Each step compares consecutive eligible rows within the same date, place and source group. The shared numbering offers a straightforward explanation for the agreement. In S19A material with annotated start times, [#1886](../../theories/current/switch-keys.md) found **104** role changes in catalogue order and **1,215** in start-time order for the same 1,965 steps. To establish chronological adjacency here, compare with time-stamped marks and verified recording continuity. All dates are reused.

## Replay

Download [S02 Pacific codas](../../SOURCES.md#s02-pacific-codas) and [S19 IDcall](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) as specified in the [plan](plan.md) and save them outside the checkout. Both programs verify the original file hashes. No separate licence was identified for the tables. Code and aggregate counts are supplied.

```sh
python -I experiments/pacific-release-order/run.py <S02.csv> <S19.csv>
python -I experiments/pacific-release-order/check.py <S02.csv> <S19.csv>
```

The first command prints date counts, exclusions and both decisions as JSON. Use `--mismatches <new-local-csv>` to inspect the two omission cases by source line. The second command independently reconstructs the two orders and the linkage using rational gaps, then verifies the count for every date at both tolerances. It reports 8,359 pairs, zero order changes and two omission changes on 8,233 anchors, with decision bounded below 5%. Run `python -I -X utf8 experiments/pacific-release-order/diagnostics.py <S02.csv> <S19.csv>` for the post hoc numbering and relaxed-location checks.
