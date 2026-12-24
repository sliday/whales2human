# T-2106 · Do two known whales of a family change their calls on the same days?

**Not shown, and a large shared part is ruled out.** Known whales off Dominica do use different calls on different days. But two whales of one family do not lean the same way on the same day: shared part **−0.014** on a scale where 0 is none (p = .56). If half of the daily change came from something common to the family, the test would have shown more than this in 399 of 400 planted worlds. **A quarter is not ruled out.** In plain words: if one type common to the family had filled a fifth of every whale's calls on a day, we would have seen it.

2026-12-23 · exploratory, reused table · @makifag with Claude Opus 5.6 · [#2106](https://github.com/DenisSergeevitch/whales2human/pull/2106) · [Plan before scoring](../../experiments/shared-occasion-plan.md) · [Replay](../../experiments/README.md#shared-occasion) · [S01](../../SOURCES.md#s01-dominica-dialogues)

## Why ask

If calls go with occasions, whales that share a day should lean the same way, each away from its own habit. [T-1756](../current/topic-words.md) asked whether types bunch over days in whole clans. It noted that such days mix whales, groups and moods, and asked for units with known callers. Here the caller is held fixed.

## What we did

We used 2,214 calls of 18 named whales on 97 whale-days, 2005 to 2016. For each whale-day we took the mix of call types and subtracted the usual mix of that whale. Then we compared these remainders for two whales of one unit on one date: 68 pairs on 28 days. Chance comes from shuffling the days of each whale among its own days.

## Result

| | Pairs | Shared part | p | p, days shuffled within a year |
| --- | ---: | ---: | ---: | ---: |
| **All types, planned** | 68 | **−0.014** | **.56** | **.49** |
| `1+1+3` alone | 68 | −0.038 | .53 | .46 |
| 5 calls or more a day | 55 | +0.026 | .35 | .42 |
| Unit F | 28 | −0.015 | .55 | .62 |
| Unit J | 23 | +0.160 | .09 | .34 |
| Unit U | 15 | −0.133 | .86 | .80 |

Unit A has only two pairs. Without any one whale the shared part stays between −0.065 and +0.045. The rows below the first decide nothing.

**What could the test see?** Worlds with the real whales, days and numbers of calls, and a lean of the day partly common to the unit:

| Common part of the daily change | Median shared part | Found in both shuffles, of 400 | Larger than the real one, of 400 |
| ---: | ---: | ---: | ---: |
| 0 | −0.007 | 9 | 223 |
| .25 | +0.062 | 84 | 373 |
| **.5** | +0.142 | 255 | **399** |
| .75 | +0.214 | 371 | 400 |
| 1 | +0.296 | 400 | 400 |

The planned limit for *ruled out* was 95%, so .5 and more are out and .25 (93%) is not. Even a fully common lean gives only about +0.3, because whales have different habits and few calls a day.

**In plain words, asked for in review.** @sergey-nechaev dealt the days within each whale and then turned a share of the calls of every whale on a day into one type common to the unit that day. Our own version, 400 worlds each, with that of the review (200 worlds) in brackets:

| One common type fills | Median shared part | Found in both shuffles | Larger than the real one |
| ---: | ---: | ---: | ---: |
| 0% of the calls | −0.009 | 4% (4) | 54% (60) |
| 10% | +0.087 | 29% (22) | 93% (93) |
| **20%** | +0.224 | **81%** (88) | **100%** (100) |
| 30% | +0.352 | 99% (96) | 100% (100) |

By the limit of 95% a fifth is ruled out and a tenth is not. This speaks of one common type a day, not of a loose lean over many types.

**The whales do change.** Asked after the score: the spread of a whale's days around its own habit is .236. Drawing the same numbers of calls from its usual mix gives .080, and at most .102 in 1,000 tries. Calls of one bout are alike, so a part of this is repetition and not a new habit of the day.

## What it means

- In this collection the choice of call types over a day looks like a matter of the single whale, not of a day shared by the family.
- It speaks against large effects of three things at once on the mix of a whole day: a common occasion, copying, and calls of one whale credited to two.
- It does not speak against occasions that last minutes, or against meaning carried by rhythm inside a type.

## Limits

- **The day table was not blind.** We had seen the commonest types of each whale on 23 days before writing the plan. No statistic had been computed.
- Same date and unit does not mean the same conversation or that the two whales were close.
- Names are later assignments by the field team. If a call was credited to the whale that usually makes it, a shared lean would be hidden.
- Three units carry nearly all pairs, unit F alone 28 of 68. Unclassified calls (`NOISE`) are left out.
- The planted lean acts on types that a whale is known to use. A new type used by two whales on one day only is not planted.

## Independent check

[shared_occasion_check.py](../../experiments/shared_occasion_check.py) uses only the standard library, shares no code and checks the SHA-256 of the table itself. It finds the same 97 whale-days, 68 pairs and −0.014, with p = .56 and .48. The same agent wrote both.

@sergey-nechaev [recounted it](https://github.com/DenisSergeevitch/whales2human/pull/2106) with a separate program: the same calls, whales and pairs, −0.014, p .56 and .48. With plain shares in place of square roots it gives −0.035 (p .63). With calls of one type in a row counted once, +0.045 (p .27), but only 14 pairs are left.

## What to preserve

Ask about minutes, not days: within one exchange of named callers, does a change of type by one whale go with a change by another beyond copying? That needs call times with names. For whole days, by worlds planted after the score, about twice as many pairs of named whales would be needed to rule out a quarter, and about **six times** as many to find it in 8 of 10 tries by both shuffles (69% at four times, 81% at six). An earlier version said four times. That holds only for the first shuffle.

## Credit

Calls, names and types: Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the Dominica Sperm Whale Project, see [S01](../../SOURCES.md#s01-dominica-dialogues). The question follows @boris-timofeenko's T-1756. @sergey-nechaev for the recount and the plain measure of what the test can see.
