# Plan: when tagged whales lose each other, do they meet again more often than by accident?

Written on 23 December 2026, before any meeting after a loss was looked at. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

A sperm whale's hunting clicks can be heard by another whale at about [16 km](https://doi.org/10.1007/s00265-002-0548-1) (Madsen et al. 2002). The rhythmic calls, codas, carry about [4 km](https://doi.org/10.1242/jeb.246442) (Jacobs et al. 2024). So whales that are 40 km apart have, as far as we know, no sound to go by. (Slow clicks of large males carry further, up to 60 km or more.)

Two tagged whales that were within 16 km of each other are later more than 40 km apart. **What happens next?**

| Explanation | Meetings after such a loss, against chance |
| --- | --- |
| **Sound only.** Whales hold together by hearing each other. Out of earshot the tie is cut, and they meet only because they use the same waters | **1.0 times** |
| **Something else.** They know where or when to find each other: a fixed place at a fixed time, a planned route, a memory of the other's habits | **more than 1**. About 2.2 times if a lost whale turns back on one day in 20 |

This is the outcome "is the companion back in earshot", which the project has not used. Its bearing on the main question: a listener test takes two whales that act together and asks if a sound did it. If whales come together again from places where no sound reaches, acting together is no sign of listening.

## Closest results

- [Ortega-Ortiz et al. 2012](https://doi.org/10.1111/j.1365-294X.2011.05274.x) tagged the same 51 whales and found groups that travelled together for months. They did not ask whether lost whales meet again more than by accident. **I had read this before the plan, with one case:** two whales of 2002 were near each other again 90 and 130 days after tagging.
- [T-2405](https://github.com/DenisSergeevitch/whales2human/pull/2405) and [T-1929](../../theories/current/shared-turn.md): companions a few km apart act together within hours. Other whales, in the Gulf of California.
- In LOG.md, SOURCES.md, the theories and the open pull requests I found no test of meeting again, and neither of the two archives below.

## Data

| Archive | Whales | Positions | Version |
| --- | ---: | ---: | --- |
| [Sperm Whale Seismic Study, S-tag telemetry](https://doi.org/10.15468/7pe9cx), 2002 to 2005, CC BY 4.0 | 51 | 3,164, about one reporting day in four | table made by [fetch.py](fetch.py), SHA-256 `8463498e…` |
| Irvine et al., Gulf of Mexico 2011 to 2013, [GPS](https://doi.org/10.5441/001/1.44cb3946), CC0 | 17 with the next | 7,159 rows | SHA-256 `8ab1ac1e…` |
| The same, [Argos](https://doi.org/10.5441/001/1.tj291471), CC0 | | 3,964 rows | SHA-256 `6416b92f…` |

None of these encounters is in the [register](../../tools/encounter-register.md). All positions are from the northern Gulf of Mexico. There is no sound in them.

- Rows marked as outliers or not visible are dropped. Of Argos rows with a quality class only 3, 2, 1 and 0 stay. The archive of 2002 to 2005 gives no class, so all its rows stay, with the time as printed (`verbatimEventDate`).
- A season is the year of a whale's first position. Only whales of one season form pairs. A whale tagged again in the same season counts as one, in another season as another one.

## Rules

1. **Joint day.** Two whales have a joint day if a position of one and a position of the other lie at most 2.5 h apart (the rule of Ortega-Ortiz et al.). The two closest in time give the distance of that day.
2. **Together:** 16 km or less on a joint day.
3. **Lost:** after being together, two joint days in a row beyond 40 km. The loss dates from the second.
4. **Watched:** every later joint day up to 60 days after the loss, until they meet.
5. **Meeting:** the first watched day with 16 km or less. After it the pair is together and can be lost again.
6. A pause of more than 30 days without a joint day starts a pair afresh. So does the end of the 60 days.
7. **Score:** meetings divided by watched days, over all pairs.

**Chance.** Every whale's clock is moved by 0, 12, 24, 36, 48, 60 or 72 days, drawn at random, and all rules are run again. Pairs that keep their true difference are left out. This keeps where each whale goes and how often its tag reports, and breaks only *when*. Twelve days suit tags that report every third or fourth day. 999 draws. Expected meetings are the pooled rate of the draws times the true number of watched days.

**Lasting losses.** The same with a harder rule 3: four joint days in a row beyond 40 km, over 14 days or more. It is there against errors of position, see below.

## Decision

- **YES, they find each other:** more meetings per watched day than in all but 2.5% of the draws, and for lasting losses in all but 5%.
- **YES, BUT ONLY SHORT LOSSES:** the first holds, the second does not. Then errors of position explain it as well, and nothing is claimed.
- **NO, by accident:** otherwise, if the ratio to chance is 1.25 or less and at least 10 meetings are expected.
- **UNDECIDED:** anything else.

## What was looked at

Numbers of whales and positions, tagging times, and [how many pairs have a loss](counts.txt): 34 in 2002, 30 in 2003, 11 in 2005, 11 in 2011, none in 2004 and 2013. An earlier count with 10 km and 30 km also printed how long pairs could be followed after a first loss. With moved clocks a draw has 37 losses, 193 watched days and 7.3 meetings on average. **The true number of meetings and of watched days was not printed.** The distances 16 and 40 km, the 60 days and the steps of 12 days were chosen on counts with moved clocks, because a first version with 8.3 km had too few meetings by accident to be able to say no.

## Would it notice?

200 made-up archives each, with tags that report like the real ones ([output](test.txt), `lost.py test`).

| Made-up whales | Yes | No | Undecided | Only short losses |
| --- | ---: | ---: | ---: | ---: |
| Meet by accident only | 0% | 62% | 38% | 0% |
| A lost whale turns back to its group on 1 day in 50 | 2% | 46% | 50% | 2% |
| on 1 day in 20 | 46% | 2% | 38% | 14% |
| on 1 day in 10 | 80% | 0% | 4% | 16% |
| *Artefact:* 5% of positions wrong by about 50 km | 0% | 54% | 46% | 0% |
| *Artefact:* the same, and groups never break up | 4% | 5% | 50% | 40% |
| *Artefact:* 15% of positions wrong, groups never break up | 10% | 0% | 0% | 89% |
| *Artefact:* all whales share a yearly drift of 200 km | 0% | 52% | 48% | 1% |

- **A no would mean:** lost whales do not turn back as often as one day in 20. It would not exclude one day in 50.
- **The dangerous artefact is a wrong position.** Two whales that never parted look lost and found. The rule for lasting losses is there for this.

## Planned variants, none decides

Each season alone. Together within 8.3 km. Lost beyond 60 or 80 km. Positions 4 h apart. 30 or 120 days of watching.

## What it cannot show

- **No sound was recorded.** A no fits "sound only" and does not prove it. Whales without any tie would look the same.
- **A yes does not name the means.** Other whales between the two could form a chain within earshot. Food or an eddy could bring both to one place at one time.
- Tagged whales are a few of each group. A whale that lost a tagged one may be with others of its group all the time.
- Pairs share whales, so they are not separate cases. Moving whole whales in the draws allows for that.
