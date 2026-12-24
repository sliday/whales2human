# T-2551 · Plan: do sperm whales near each other take the same course in every sea?

Written on 24 December 2026, before the movement of any two whales was compared outside the Gulf of Mexico by this rule. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

Most positive results of this project come from one table or one sea, each with its own rules. So nobody can say what a **new** recording should show. This plan takes one standing result, fixes one rule, and measures it the same way in every open collection of tagged sperm whales with positions.

**The standing result:** whales near each other take the same course. [T-1929](../../theories/current/shared-turn.md) has it by the hour in the Gulf of California ("supported in one sea"). [T-2496](https://github.com/DenisSergeevitch/whales2human/pull/2496) has it by the day in the Gulf of Mexico (companions +0.86 on a scale from -1 to 1). [Shared course](../../discoveries/shared-course.md) in the README has it for minutes, "at one site".

| Explanation | Seasons outside the Gulf of Mexico | A new season |
| --- | --- | --- |
| **General.** It is a habit of sperm whales | alike, all by about as much | predictable, surely above chance |
| **Only here.** It belongs to the groups, water or tags of one gulf | near chance | no use |
| **Real, but it depends** on sex, prey or sea | some alike, some not | wide range |

**Why it matters for sound.** A listener test takes two whales that act together and asks if a call did it. It needs to know how alike two neighbours are anyway, in the sea of the test. No such number exists for a sea not yet recorded.

## Closest results and what is shared

- T-2496 (my own) asked whether *strangers* swim alike. Its Gulf of Mexico positions are used again here. It pooled its seasons and never said how much they differ, nor looked at another sea.
- T-1929 used the hour and a whale's *news*, not the day. Its four groups of 2007 and 2008 are used again here, with another measure. Its result was known: +0.70. So the Gulf of California is not a blind test, and a variant leaves it out.
- [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931): one pair of 2013, known.
- [T-2544](https://github.com/DenisSergeevitch/whales2human/pull/2544) used *dives* of four Bahamas whales, not positions. The **positions off the Bahamas and the Azores** have not been used in this project, as far as LOG.md, SOURCES.md and the open pull requests show.
- [Joining summary](../../theories/current/joining-summary.md) sets results on codas side by side. No page gives the range for a new collection.

That female groups travel together is well known from boats (for example [Whitehead 2016](https://doi.org/10.1111/mms.12338)). So "general" would not surprise a biologist. New would be the size, how much it varies, and the range to expect.

## Data

| Collection | Team, tags | Whales | File, SHA-256 |
| --- | --- | ---: | --- |
| Gulf of Mexico 2002 to 2005 | Oregon State University, Argos | 51 | [SWSS S-tags](https://doi.org/10.15468/7pe9cx), `8463498e…` |
| Gulf of Mexico 2011, 2013 | Irvine et al., GPS and Argos | 17 | [GPS](https://doi.org/10.5441/001/1.44cb3946) `8ab1ac1e…`, [Argos](https://doi.org/10.5441/001/1.tj291471) `6416b92f…` |
| Gulf of California 2007, 2008 | Irvine et al., GPS | 26 | [GPS](https://doi.org/10.5441/001/1.rj857167) `93ee6299…` |
| Bahamas 2009 to 2014 | Joyce, Durban, Claridge et al., Argos | 26 | [ARGOS.csv](https://doi.org/10.5061/dryad.14v89) `99f79aa8…` |
| Azores 2018, 2023, 2024 | Duffing Romero, Prieto, Pérez-Jorge, Silva, positions modelled every 6 hours | 13 | [repository](https://github.com/AzWhaleLab/Sperm-whale-habitats) at `8267fd88`, `4c1b2dde…` |

Full hashes are in [nextsea.py](nextsea.py), which stops if a file differs. Three teams, four seas. No date and no whale is known to be shared between two rows.

**Looked for and not usable:** Mauritius (21 whales, [paper](https://doi.org/10.1002/ece3.7154), the [archive](https://doi.org/10.5061/dryad.bnzs7h482) is not open), Norway (26 males, [closed file](https://doi.org/10.5281/zenodo.13879843)), Alaska (the [repository named in the paper](https://github.com/LaurenWild/UAF_PhD_Ch3) is empty).

## Rule, the same for every collection

1. **Positions.** Rows marked as outliers or not visible are dropped. Of Argos rows with a class only 3, 2, 1 and 0 stay. Azores positions stay if the model's own error is at most 15 km. A **season** is the sea and the year of a whale's first position.
2. **Moment.** A position of one whale and the nearest in time of the other, at most 3 hours apart. (T-2496 had 2.5. With 6 hours between Azores positions, 3 is the smallest that never misses a pair by its clock.)
3. **Step.** From a moment to the first later position of the first whale, 0.4 to 1.6 days on, that again has a position of the other, with 0.4 to 1.6 days for that whale too. The next step of the pair starts at or after the end of this one. The step counts if the whales are **within 20 km at its start**. What happens to the distance later plays no part.
4. **Movement.** Kilometres a day east and north, for each whale over its own times. Above 150 the step is dropped as a wrong position. Above 80 the length is cut to 80.
5. **Agreement.** The sum of the products of the two movements over the root of the summed squares, from -1 to 1. Nothing is taken away.
6. **Weight.** Steps of a season at most 3 days apart that share a whale are one meeting. Each day of a meeting counts one, however many pairs it has.
7. **Comparison: the same place on another day.** The single steps of two different whales of one season that set out within 20 km of each other but at least 2 days apart. This holds what coast, current and season do to anybody. One number for each sea, as for rule 5, taken away on the scale of Fisher's z. With fewer than 20 days it would count as 0.
8. **A season is a collection** if it has at least 5 days of meetings.
9. **Error of a season.** Leaving out one day at a time, on the z scale, and never below 1/√(2 × days).
10. **Pooling.** Seasons are drawn from a population of seasons (random effects). Spread by Paule and Mandel, error of the average by Hartung and Knapp. **Range for a new season:** average ± t(k-2) × √(spread² + error²), 95%.

## Decision

It uses only the seasons **outside the Gulf of Mexico**, because the day-long rule was made there and chosen for its result.

- **GENERAL:** the whole range for a new season is above 0, and the average is surely above 0.3 (the floor of T-2496).
- **ONLY HERE:** the upper end of the average is below half of the average of the Gulf of Mexico.
- **UNDECIDED:** anything else. That includes "real on average, but a new season may show nothing".

## Counts

[counts.txt](counts.txt). Of 3,469 steps of pairs that report together, 911 (26%) start within 20 km. These are the condition of the claim.

| Season | Near steps | Pairs | Meetings | Days | Counts |
| --- | ---: | ---: | ---: | ---: | --- |
| **Azores 2024** | 31 | 5 | 7 | 21 | yes |
| **Bahamas 2009** | 12 | 1 | 1 | 9 | yes |
| **Bahamas 2012** | 38 | 6 | 1 | 7 | yes |
| **Bahamas 2013** | 90 | 19 | 3 | 22 | yes |
| **Gulf of California 2007** | 88 | 24 | 2 | 17 | yes |
| **Gulf of California 2008** | 69 | 23 | 2 | 16 | yes |
| Gulf of Mexico 2002, 2003, 2011, 2013 | 572 | 78 | 46 | 146 | yes |
| Azores 2023, Bahamas 2011, Gulf of Mexico 2004, 2005 | 11 | 9 | 8 | 11 | no, too few days |
| Azores 2018, Bahamas 2010, 2014 | 0 | | | | no |

So **six new seasons in three seas** decide.

## What was already seen

- The results of T-2496 (Gulf of Mexico) and T-1929 (Gulf of California, by the hour).
- For the new seasons: numbers of whales, positions and steps, how fast single whales go (median 32 to 63 km a day in the six seasons that count), and **on how many days each pair was within 20 km**. One thing leaks: some pairs stayed near for a week or more (Bahamas 2009, 10 days. Bahamas 2012, up to 7. Azores 2024, one pair 21). Whales that go 40 km a day and stay that near must have moved much alike. **So a "yes" for some of these seasons was likely before the score.** Not seen: the size in any season, the comparison, and how much seasons differ.
- The paper on Mauritius says that eight whales left the island on one date. Not used.

## Would it notice?

200 made-up worlds each, on the real whales, days and position errors ([test.txt](test.txt)). Real movement is not used.

| World | General | Only here | Undecided |
| --- | ---: | ---: | ---: |
| **0.8 everywhere, no spread** | **100%** | 0% | 0% |
| **0.8 everywhere, seasons differ by 0.2 on the z scale** (0.71 to 0.86) | **94%** | 0% | 6% |
| 0.8 everywhere, seasons differ by 0.4 (0.60 to 0.90) | 44% | 0% | 56% |
| 0.5 everywhere, by 0.2 | 32% | 0% | 68% |
| 0.8 in the Gulf of Mexico, 0.4 elsewhere | 8% | 3% | 90% |
| **0.8 in the Gulf of Mexico, nothing elsewhere** | **0%** | **99%** | 1% |
| 0.8 in both gulfs, nothing off the Bahamas and the Azores | 0% | 0% | 100% |
| *Artefact:* 0.8 in the Gulf of Mexico, elsewhere no link but both positions share an error of 8 km | 0% | 41% | 59% |
| Whole tracks of whales that ignore each other, pulled home | 0% | 54% | 46% |
| The same with a shared drift and a steady course | 0% | 2% | 98% |

- **False "general": 0 of 200 in every world without a link outside,** including whole tracks with a common home, a common drift and a steady own course. Without the pull home, whales that ignore each other part so soon that 98% of worlds have too few near days to judge.
- The range for a new season held the true value of a further season in 86 to 98% of worlds, a little less than the 95% it promises.
- **Weak spot:** if seasons really differ by 0.4 or more, the rule mostly ends undecided although every season is alike.

## Planned variants, none decides

Without each sea. By archive instead of by season (five archives). Each season against the range given by the others. Within 10 km. Steps of 0.8 to 1.3 and of 0.4 to 0.8 days. Without Argos class 0. Direction only. Bahamas by sex.
**Time mirror:** near at the *end* of the step instead of the start, and the other whale's step a day before or a day after. If only a slow common course is at work, a day before and after will agree as well as the same day.
**Distance:** 0 to 5 up to 80 to 160 km. If whales far apart on the same day agree as well, being near is not the point.
Every meeting is listed.

## What it cannot show

- **No sound.** Alike does not mean that they hear or answer each other. Shared moving prey would do the same (T-2496 left that open).
- **Whales were tagged in company,** often on one day. "Near each other" is mostly "in one group".
- Tag, team, sea and sex change together. If the Bahamas differ, the cause stays open.
- Six seasons and twelve or so groups are few. The range for a new season leans on the assumption that seasons scatter evenly.
- It does not carry over to minutes or to depth.

## Added after the score, 24 December 2026

Nothing above was changed. A separate agent recounted the result from this text and found rules that only the program held. [What each reading gives](../../theories/current/next-collection.md#two-details-the-plan-left-open).

- **Rule 1.** The error of an Azores position is the root of the summed squares of its two axes. Each axis alone at most 15 km is an equally fair reading.
- **Rule 2.** "One whale", whose positions set the clock, is the one whose tag number sorts first.
- **Rule 7.** The error of the comparison is added to that of each season (root of the summed squares). A pair of steps is filed under the day of the step that the program meets first.
- **Rule 9.** Agreement is capped at 0.995 before it goes on the z scale.
- **Closest results.** Two papers on these very whales were missing: [Ortega-Ortiz et al. 2012](https://doi.org/10.1111/j.1365-294X.2011.05274.x) and [Irvine et al. 2017](https://doi.org/10.1002/ece3.3322) had already described tagged whales that travel together.

**Second note, 24 December 2026, after the review of @siriusfreak.** Again nothing above was changed. More rules were open than the first note says. The lower end is that of the range for a new season on the z scale. "General" needs it above 0, and the score has -0.084. [Program](method_choices.py), [output](method_choices.txt).

- **Rule 9, what is left out.** The text says one day, and that was done. One whole meeting at a time, with the same floor, gives **general** (+0.001).
- **Rule 6, the weight.** The text says each day of a meeting counts one, and that was done. Each step counting one gives **general** (+0.011).
- **Rule 7, the filing.** "The step that the program meets first" follows the order of rows in the source files. Filed under the earlier step: -0.227. Under the later: -0.118. Under the one met second: -0.186. All **undecided**.
- **Rule 1, the 15 km.** At 14 and 16 km -0.094 and -0.080, **undecided**. At 10 km +0.075, **general**. At 20 km Azores 2023 comes in and it is -0.913, **undecided**.
- **Rule 1, Argos classes.** The table of the Gulf of Mexico for 2002 to 2005 has no class, so nothing could be dropped there.
- **Rule 3, the length of a step.** 0.4 to 1.6 days sounds like a day. The median is 12 hours.
- **Data.** "Three teams, four seas" overstates how separate the seasons are. One university tagged both gulfs, and we did not check whether a whale was tagged in two years.
