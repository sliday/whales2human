# Plan: do two sperm whales that merely pass near each other swim alike?

Written on 24 December 2026, before the movement of any two whales was compared. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

Tagged whales a few kilometres apart change course together ([T-1929](../../theories/current/shared-turn.md), four groups in the Gulf of California, and one pair in the Gulf of Mexico in [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931)). The page names what it could not rule out: **company**, or **something in the water that both share**, such as moving prey. It adds: "Pairs were tagged near each other, so nearly all are companions. Whether strangers that meet would turn together is not known."

Strangers that meet split the two.

| Explanation | Companions | Strangers at the same distance |
| --- | --- | --- |
| **Place.** Water, prey, shore or weather moves whoever is there | alike | **as much alike** |
| **Company.** They keep to each other | alike | **not alike** |

Why it matters here: a listener test takes two whales that act together and asks if a sound did it. If any two whales in one place move alike, acting together needs no listening at all.

**One difference from T-1929.** There the step was an hour. These tags report a few times a day, so the step here is about a day. The answer is about the course of a day and does not carry over to the hour.

## Closest results and shared encounters

- [T-1929](../../theories/current/shared-turn.md) tested the *lasting* features of a place: whales on the same spot on *another* day. Moving prey escapes that test. Other whales than here.
- [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) used the GPS file of 2011 and 2013. Its one pair (2013) is among the companions here, and its agreement by the hour was known to me (+0.71). It is no stranger pair.
- [#2418](https://github.com/DenisSergeevitch/whales2human/pull/2418), my own, used the same three files and asked if lost whales meet again. It did not look at how whales move once they are near.
- [Ortega-Ortiz et al. 2012](https://doi.org/10.1111/j.1365-294X.2011.05274.x) found lasting companions among the whales of 2002 to 2005.
- I found no test of strangers against companions in LOG.md, the theories or the open pull requests.

## Data

| Archive | Whales | Version (SHA-256) |
| --- | ---: | --- |
| [Sperm Whale Seismic Study, S-tag telemetry](https://doi.org/10.15468/7pe9cx), 2002 to 2005, CC BY 4.0 | 51 | table made by [fetch.py](fetch.py), a copy from #2418, `8463498e…` |
| Irvine et al., Gulf of Mexico 2011 and 2013, [GPS](https://doi.org/10.5441/001/1.44cb3946), CC0 | 17 with the next | `8ab1ac1e…` |
| The same, [Argos](https://doi.org/10.5441/001/1.tj291471), CC0 | | `6416b92f…` |

Full hashes are in [passing.py](passing.py), which stops if a file differs. Rows marked as outliers or not visible are dropped. Of Argos rows with a quality class only 3, 2, 1 and 0 stay. A season is the year of a whale's first position. No sound, no depth.

## Rules

1. **Moment.** A position of one whale and the nearest in time of the other, at most 2.5 hours apart. A pair's first such moment opens a step.
2. **Step.** From that moment to the first later position of the first whale, 0.4 to 1.6 days on, that again has a position of the other within 2.5 hours, with 0.4 to 1.6 days for the second whale too. The next step of the pair starts at or after the end of this one. Only steps that start **within 20 km** count (hunting clicks carry about [16 km](https://doi.org/10.1007/s00265-002-0548-1)).
3. **Class, from the past only.** A joint day is a day with a moment, its distance that of the two positions nearest in time. Take the joint days from 30 days to 1 day before the step.
   - **Companions:** within 20 km on at least half of them.
   - **Strangers:** within 20 km on at most a quarter, and beyond 40 km at least once.
   - Left out: no past joint day, or anything between. Also strangers tied through other whales: whales are joined by the companion steps that began in the last 5 days, and two strangers in one such group do not count.
4. **Movement.** Kilometres a day east and north, for each whale over its own times. A step with either whale above 150 km a day is dropped as a wrong position. Above 80 the length is cut to 80.
5. **Agreement.** The correlation of vectors: the sum of products over the root of the summed squares, from -1 to 1. No mean is taken away, so a common drift counts as place.
6. **Meeting.** Steps of one class in one season at most 3 days apart that share a whale. For strangers also if a whale of one is a companion of a whale of the other in that season. **Each day of a meeting counts one,** however many pairs it has.
7. **Same distances.** Companions are weighted to the strangers' share of 0–5, 5–10 and 10–20 km.
8. **Uncertainty.** Days of meetings are drawn again with replacement, 10,000 times, 95%.

## Decision

- **NOTHING TO EXPLAIN:** the interval of companions reaches 0, or their agreement is below 0.3.
- **COMPANY:** the interval of companions less strangers is above 0, and strangers have at most half of the companions' agreement, also without their longest meeting.
- **PLACE:** the interval of strangers less *half* of companions is above 0, and strangers without their longest meeting still have more than half.
- **UNDECIDED:** anything else.

## Counts

[counts.txt](counts.txt), from `passing.py counts`. Steps that start within 20 km: 562.

| | Steps | Pairs | Meetings | Days of meetings |
| --- | ---: | ---: | ---: | ---: |
| Companions | 401 | 48 | 39 | 130 |
| **Strangers** | **66** | **29** | **13** | **21** |
| No past, between, tied | 50, 43, 2 | | | |

**So 12% of the near steps test the claim.** The 13 meetings of strangers fall in five seasons (5, 5, 1, 1, 1). The longest, in 2011, holds 6 of the 21 days.

## What was already seen

Numbers of whales, positions and steps, distances at the start of steps, the classes, and how fast single whales go (median 48 km a day) and keep their course from day to day (likeness 0.03 to 0.12 by season, so a whale's own habit cannot make two whales alike).
**One thing leaks.** While counting I printed the start distances of the 2011 strangers. Two groups were 2 to 19 km apart on each of six days in a row. Whales that travel 48 km a day and stay that near must have moved alike. That is why both verdicts also have to hold without that meeting. After that printout I still changed the rules: one past joint day is enough instead of two, a stranger must have been beyond 40 km, strangers tied through other whales are left out, and each day of a meeting counts one. I made these changes to count more separate meetings and to give that long one less weight (6 of 21 days instead of 41 of 70 steps). The limit of 0.3 was added after a run on made-up tracks gave too many false alarms.

## Would it notice?

Made-up movement on the real dates, distances and classes, 200 worlds each ([test.txt](test.txt)).

| World | Company | Place | Undecided | Nothing |
| --- | ---: | ---: | ---: | ---: |
| No link | 0% | 0% | 0% | 100% |
| Place only, 0.7 of the movement | 0% | **89%** | 11% | 0% |
| Place only, 0.5 | 2% | 60% | 38% | 0% |
| Company only, 0.7 | **98%** | 0% | 2% | 0% |
| Company only, 0.5 | 90% | 0% | 10% | 0% |
| Half place, half company | 41% | 6% | 54% | 0% |
| *Artefact:* company 0.7, a third of the strangers are really companions | 70% | 1% | 29% | 0% |
| *Artefact:* no link, both fixes share an error of 8 km | 3% | 10% | 29% | 58% |
| *Artefact:* company 0.7, both fixes share an error of 8 km | 66% | 2% | 32% | 0% |

**False alarms on whole made-up tracks,** with classes and distances found afresh, for whales that ignore each other: "company" in 1.5% of 200, and in 5% if each whale kept its course from day to day far more than real ones do (0.6). Those tracks give fewer days of companions than the real ones.

- A mixture of both mostly ends undecided. "Company" then means "more than half", not "only".
- Weak agreement (0.3) is not decided.

## Planned variants, none decides

Without each season. Start within 16 or 25 km, or 20 to 40 km apart. Steps of 0.8 to 1.3 and of 0.4 to 0.8 days. Direction only. Time run backwards: classes from the future, steps into the past. Strangers against courses turned at random. Every meeting of strangers, and agreement by distance, listed.

## What it cannot show

- **No sound was recorded.** "Company" would not say that they hear each other, nor who leads.
- Companions may be alike in sex and age, and so answer the same prey alike where a stranger does not. That rival stays.
- "Place" would not say what it is: prey, current or shore.
- Tagged whales are a few of each group. A stranger may travel with untagged companions of the other whale.

## Added after the score, 24 December 2026

Nothing above was changed. Review by @siriusfreak found these gaps. What each gives is on the [result page](../../theories/current/passing-strangers.md#how-near-the-verdict-is-to-the-others).

- **Rule 8 makes the intervals too narrow.** Days of one meeting are not separate. Whole meetings should have been drawn. Strangers then have +0.59 (+0.15 to +0.80).
- **"Strangers" of 2011.** The two groups had been 9 to 23 km apart on 21 July, before the meeting of August.
- **Exploratory.** With the 2011 distances seen, a rule changed after that, and the files used before in #2418, this is a planned second look and not a held-out test. When this plan was pushed the program had already run on counts and made-up data, as the counts above show.
- **Rule 3.** A joint day is a UTC day of the first whale's position. The first whale is the one whose name sorts first. "1 day before" goes by the clock.
- **Rule 7.** Each day of a meeting of companions counts one inside each distance band, before the bands are weighted.
- **Decision.** The longest meeting is the one with most days. There was no tie.
