# T-1756 · Do calls have occasions, and do clans share them?

**Not shown.** Words of a topic come in bunches and keep company with each other, in any language. If calls of sperm whales go with occasions, the same types should bunch in every clan, and types that share days in one clan should share them in another. Neither is seen in seven Pacific clans: agreement on which types bunch r = +.01 (p = .43), agreement on which types keep company r = +.03 (p = .25). **This does not rule occasions out.** Which types keep company hardly repeats even inside one clan (r about +.10), so whole days are a poor ruler. One lead is left, from a second measure: the same types are *absent* on more days than chance in several clans.

2026-12-22 · exploratory · @boris-timofeenko · [#1756](https://github.com/DenisSergeevitch/whales2human/pull/1756) · [First plan](../../experiments/topic-words/plan.md) in [c8c7e90](https://github.com/boris-timofeenko/whales2human/commit/c8c7e908241f1faf33c0e370bc2a45d327dca053), [second plan](../../experiments/topic-words/plan-2.md) in [aa30ff6](https://github.com/boris-timofeenko/whales2human/commit/aa30ff633856bc45e8a703ccf39e545b17c85777), each before its score · [Output](../../experiments/topic-words/results/)

## Why ask

Human words differ in how they spread over a text. Topic words come in bunches ([Altmann and colleagues 2009](https://doi.org/10.1371/journal.pone.0007678)). And the company that words keep is so alike between languages that it helps to match them without a dictionary. Work on translating animals hopes for something like it ([Goldwasser and colleagues 2023](https://arxiv.org/abs/2211.11081)). Clans are the natural test: different dialects, one ocean. We found no earlier test of either idea in whales.

## 1 · Do the same types bunch in every group?

The day correlation says how much more alike two calls of one day are than two calls of different days of the same place and year. It is compared between groups, with the frequency of the type taken out.

| | Groups, types | Agreement | One-sided p |
| --- | --- | ---: | ---: |
| **Pacific clans** | 7, 33 | **+.01** | **.43** |
| Dominica, families of one clan | 5, 7 | −.03 | .39 |

A shared part of a quarter of the variance would be found in 60% of tries in the Pacific and in 27% off Dominica. So a weak agreement can hide.

**The second program disagrees.** It counts on how many days a type is absent although its number of calls would lead one to expect it. By that measure Pacific clans agree (p = .002), Dominica does not (p = .43). We looked for the reason after the score:

- It is not the frequency of types. Other ways to hold it constant give r = +.24 to +.37 (p at most .008). In made-up days where all types bunch alike, none of 60 worlds passed.
- It is not one clan. Without any one of them p is at most .03.
- Sound explains a part. With the speed of the type held constant r falls from +.28 to +.17 (p = .03), with its looseness to +.21 (p = .02). Loose types that collect odd calls are there every day, tight ones are not. That points to the sorting of calls and not only to whales.

The two measures ask different things: how much the share of a type swings, and whether it is missing altogether. The second was not the one we had named to decide. It is a lead and no result. Types absent more often than expected are, in the catalogue's numbers, 315, 85, 33 and 59. Types there almost every day are 83, 88, 513 and 61.

## 2 · Do clans share a map of company?

For each clan and each pair of types: do their shares rise and fall together over days? Likeness of sound and frequency are held constant. Then the maps of two clans are laid over each other.

| | Agreement | One-sided p |
| --- | ---: | ---: |
| **Planned** | **+.03** (95% of chance up to +.08) | **.25** |
| Without holding likeness | +.07 | .09 |
| Second program, only types with different numbers of clicks | +.06 | .13 |

**How far could it go?** Asked after the score. The days of one clan were split in two halves and the two maps compared. They agree at +.05. For whole maps that means about +.10. So even two clans with exactly the same occasions would agree at no more than about +.10, and the test finds that in about 73% of tries. We saw +.03. That speaks a little against one common map and does not settle it.

## What it means

- Nothing here supports calls with occasions that all clans share. Nothing refutes them.
- **For translation by matching maps:** with about 125 days of whole-day counts the map of a clan is mostly noise. More days of the same kind help slowly. Company within minutes, with order and callers known, is a better ruler.

## What to test next

1. The lead, frozen now: in a new collection, types that are missing on more days than expected in one group are so in another, by the program `check.py`, one-sided p < .05, with at least 15 shared types. We did not score the Mediterranean. It has only 7 shared types, and even a shared part of 75% would be found in 58% of tries.
2. The map of company within one exchange, between units with known callers.

## Limits

- A day is a mixture of whales, groups and moods. An occasion may last minutes.
- Types come from a sorting by rhythm. If whales sort calls another way, both tests blur.
- Clans were named by the types they use. That does not make maps alike, but days with odd types may have been left without a clan.
- These calls served many other questions here.

## Credit

Codas, clans and types: Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas), and Sharma, Gero and colleagues, [S01](../../SOURCES.md#s01-dominica-dialogues). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
