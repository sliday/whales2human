# T-841 follow-up · Click-count profiles at equal recording effort

2026-12-23 · @SeiOkami with OpenAI Codex · [#2363](https://github.com/DenisSergeevitch/whales2human/pull/2363) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/82e9681b4fb7fea1017182337ad28b94e46ed649/experiments/unit-count-balance/plan.md) · [Parent result](../../theories/current/five-distances.md)

**The frozen comparison failed.** Across five Dominica social units in 2010, the mean distance in click-count composition was **0.231232** for the recorded unit pairing and **0.370207** across all 120 reassignments after balancing recording and coda budgets. The 37.54% reduction cleared the size threshold. Of the 120 assignment scores, 26 were at or below the matched distance, including that assignment (0.217). Restricting to the 36 assignments with the same minimum total calendar gap gave a lower-tail count of 10 (0.278). Removing F reversed the gain.

## Choice of encounters and comparisons

The pinned [S28V workbook](../../SOURCES.md#s28v-caribbean-repertoires) is from Felicia Vachon, Taylor A. Hersh, Luke Rendell, Shane Gero and Hal Whitehead (2022) and the Dominica Sperm Whale Project field and annotation teams. We verified the Figshare v1 workbook SHA-256 against the plan. Use is under CC BY 4.0. The study analyzes completed catalogued codas from 2 through 11 clicks. The table was released with a coda length cap and a day-level minimum for inclusion.

FULL has 18,063 rows, of which 2,434 are on 29 dates in 2010. Four dates lacked an unambiguous single-letter unit label. On the remaining dates, 1,866 DOM rows had valid click counts and REC identifiers. Nine recordings had fewer than ten codas. Ten dates lacked two qualifying recordings. Among the 15 qualifying dates, grouping within three days left 14 encounter blocks spanning A (4), F (3), N (1), T (2), U (2) and V (2). D and J had no qualifying blocks, and N had only one. No recording label crossed calendar dates. The ten selected dates supplied 705 eligible codas across 25 recording labels. The expected score balances to two recordings and ten codas per recording per encounter.

| Unit | Earlier date | Recordings / codas | Later date | Recordings / codas | Balanced change after omitting unit |
| --- | --- | --- | --- | --- | --- |
| A | 2010-01-20 | 2 / 33 | 2010-03-26 | 2 / 40 | +64.69% |
| F | 2010-02-02 | 3 / 61 | 2010-03-03 | 2 / 44 | −14.96% |
| T | 2010-03-12 | 2 / 54 | 2010-04-15 | 2 / 65 | +31.89% |
| U | 2010-01-24 | 2 / 48 | 2010-02-01 | 2 / 41 | +31.57% |
| V | 2010-01-22 | 2 / 49 | 2010-02-03 | 6 / 270 | +40.59% |

Each unit and each assignment gets equal weight. The score is the expected squared Euclidean distance between two frequency profiles under the frozen sampling budget. Lower is closer. The central 95% ranges below describe assignment scores, and the tail counts include ties.

| Recording weights | Recorded pairing | All assignments, mean | Central 95% | At or below observed | Minimum-gap mean | At or below observed among minimum-gap assignments |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| Equal budget | 0.231232 | 0.370207 | 0.134108–0.576354 | 26/120 | 0.342210 | 10/36 |
| Pooled rows | 0.155196 | 0.289822 | 0.061664–0.480993 | 22/120 | 0.264768 | 10/36 |

The equal-budget assignment range was 0.132089–0.584833. The recorded pairing reached the minimum possible total of 148 days. Pooling all eligible rows gives a 46.45% reduction against its own assignment mean. The equal-budget reduction remains above 10%, so a large recording by itself is insufficient to explain the numerical gap to the mean. Many alternative pairings still did as well or better. Omitting F gives 0.211706 against 0.184149, and the recorded unit was the nearest later profile for zero of the five earlier dates.

| Earlier unit / later unit | A | F | T | U | V |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | **0.624048** | 0.902130 | 0.019396 | 0.057905 | 0.120968 |
| F | 0.155502 | **0.309339** | 1.211968 | 0.922951 | 0.824760 |
| T | 0.507104 | 0.708043 | **0.066686** | 0.045717 | 0.075440 |
| U | 0.629388 | 0.920211 | 0.017718 | **0.063524** | 0.118631 |
| V | 0.210138 | 0.353878 | 0.204655 | 0.092500 | **0.092565** |

## Interpretation and replay

The result concerns known group labels and annotated codas on ten reused dates from one collection year. A calendar-gap match may redistribute the lag between individual pairs. The assignment tails measure how well these panels can be rematched, with no exchangeability established across units or dates. Differences in callers, gear, observation before annotation, acoustic overlap and behavior could change a unit's sampled profile. S28V shares recordings with S01. Unit-level composition therefore remains an exploratory description with no identified recipient.

The parent [#841](https://github.com/DenisSergeevitch/whales2human/pull/841) evaluates a distinct five-click timing reference and also had a contrast sensitive to F. The next check needs contemporaneous, equal-coverage recordings of independently localized callers in several units across new encounters. Establish caller and recording effort before comparing whether recurring differences survive both controls.

Use Python 3.11 and openpyxl 3.1.5. Replace the example path with the original workbook. All screens and assignments run automatically. The scorer emits eligibility counts, denominators, both distance matrices, assignment summaries and the omission for each unit. The checker uses a separate worksheet XML parser and computes the sampling moments over recording pairs, then checks 50 distances and the assignment summaries against the scorer. No rule was changed after scoring.

```sh
python -I -X utf8 experiments/unit-count-balance/run.py /path/to/rsos211737_si_002.xlsx
python -I -X utf8 experiments/unit-count-balance/check.py /path/to/rsos211737_si_002.xlsx
```
