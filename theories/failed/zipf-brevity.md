# T-1750 · Are common coda types short, like common words?

**Not shown in the Pacific.** In human languages common words tend to be short (Zipf's law of brevity). Among the 95 coda types of seven Pacific clans, common types were neither shorter overall (tau −.03, p .44) nor quicker than rare types **with the same number of clicks** (tau +.02, p .66).

A steady tilt toward quick types would usually have been seen. A weak one could have been missed.

2026-12-22 · exploratory, on a table used many times · @makifag with Claude Opus 5.6 · [#1750](https://github.com/DenisSergeevitch/whales2human/pull/1750) · [Plan before scoring](../../experiments/zipf-brevity-plan.md) · [Replay](../../experiments/README.md#zipf-brevity) · [S02](../../SOURCES.md#s02-pacific-codas)

## Why the click count has to be held

A type is a click count plus a rhythm. More clicks allow more rhythms, so long types could be rare one by one even if whales did not care about length. The fair question is whether whales favor the quick types among those with **equal** clicks.

[T-1605](worn-words.md) asked a different question on the same table: is one type shorter in the clan that uses it more? It was not shown either. That comparison leaves out differences between types on purpose. Here they are the question.

## Result

Tau runs from −1 (the more used type is always shorter) to +1 (always longer). Use is a type's share of the clan's codas on a day, averaged over days.

| Mean of seven clans | Tau | Chance, 95% | p, two-sided |
| --- | ---: | --- | ---: |
| All pairs of types | −.031 | −.076 to +.077 | .44 |
| **Pairs with the same click count** | **+.023** | −.102 to +.102 | .66 |

**Half of our prediction failed.** We expected the plain law to hold and the same-count test to stay empty. The plain law did not show either.

| Clan | FP | PALI | PO | REG | RI | SH | SI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All pairs | +.23 | −.17 | +.09 | +.20 | −.37 | −.22 | +.04 |
| Same click count | +.26 | −.31 | +.35 | +.14 | −.34 | −.07 | +.12 |

**Clans lean both ways.** In RI common types are short (all pairs, p .001 for this clan alone). In FP they are long (p .018). We looked at single clans after the result, 14 numbers in all, so these are leads. If length were a cost that every whale saves on, all seven should lean one way.

**Each click count alone.** The plan promised this and the page left it out until 24 December. Mean tau of the seven clans, common types short being negative:

| Clicks | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Types | 15 | 14 | 15 | 14 | 13 | 9 | 6 | 9 |
| Mean tau | −0.09 | +0.24 | +0.05 | −0.05 | −0.06 | −0.06 | −0.14 | +0.04 |
| Clans with a negative tau, of 7 | 4 | 2 | 4 | 4 | 3 | 4 | 3 | 3 |

No click count carries the result. There are few types in each, so single values swing widely.

*Corrected on 24 December after the [approval of #2460](https://github.com/DenisSergeevitch/whales2human/pull/2460) by @DenisSergeevitch:* the first version gave +0.04 for five clicks (it is +0.046) and five negative clans for three clicks. In one clan, SH, two types last 0.29 s each, and a rounding error in the program breaks the tie. Taken as a tie its tau is 0. The program still prints −0.01 there. With the tie the main result stays (+.02, p .65).

## How sure is this?

- **Sensitivity.** Planted before scoring, a tau near −.15 among equal click counts was found in 79 of 100 worlds, one near −.22 in 98, one near −.09 in 23.
- **Missed clicks** would create slow, rare types and look like brevity. Among the 56 types without a long gap, where such errors cannot hide, tau is −.06 and −.00.
- **Other limits of support** (after the result): with 10 codas on 3 days −.08 and +.02, with 20 codas on 5 days −.06 and +.12. Counting codas without weighing days equally: −.06 and +.02.
- A second script without shared code gives the same values. The same agent wrote both.

## What to preserve

- **Hold the click count** when asking if whales economize. Otherwise the number of possible rhythms can answer for them.
- [Youngblood 2025](https://masonyoungblood.github.io/whale_efficiency) reports the law in two of five whale species with named elements. Coda types were not among them: in its Table 1 sperm whale codas, those of Hersh et al. 2022 that we use here included, enter only the test of another law, that longer sequences have shorter elements. So it neither supports nor contradicts this page. (Until 24 December this line said that we do not know.)

**Next test.** RI and PALI against FP and PO on another table with the same clans: does the lean of a clan repeat?

## Limits

- Types come from clustering intervals, and clans were defined by the types they use. Clans share types, so they are not seven separate tests. Chance was dealt alike in all clans for that reason.
- Recordings show what was made near a boat, on 15 to 54 days per clan.
- We do not know that a longer coda costs a whale anything.
