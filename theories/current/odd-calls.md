# T-2113 · Does an unfamiliar call come back the same day?

**Mixed.** Calls unlike anything on other days are repeated the same day more often than random slips would be in the Pacific and in one of two later tables. In the Mediterranean they are not.

- **Pacific, first plan: undecided.** 19.2% of 2,437 such calls have a twin on their own day, slips would give 10.0%. The plan asked for an excess of 10 points and we got 9.2. **That verdict hangs on a loading choice we had not written down.** Read literally, the plan gives 10.7 points and passes. See [below](#one-choice-that-decides-the-pacific-verdict).
- **Caribbean and western Atlantic, second plan: repeats** (excess 26 points). Much of it comes from places recorded on one date, whose whole dialect we met once. Without them it is 17 points, and without calls that only change speed 8.
- **Mediterranean, second plan: does not** (−0.2).

So in the Pacific roughly one unfamiliar call in ten is repeated beyond what slips give. Most have no twin, and nothing here tells whether those are slips, marking errors or rare calls.

2026-12-23 · exploratory, reused tables · @makifag with Claude Opus 5.6 · [#2113](https://github.com/DenisSergeevitch/whales2human/pull/2113) · [Plan before scoring](../../experiments/odd-calls-plan.md) · [Replay](../../experiments/README.md#odd-calls) · [S02](../../SOURCES.md#s02-pacific-codas), [S01](../../SOURCES.md#s01-dominica-dialogues)

## Why ask

Calls that fit no type are usually put aside. A slip or a marking error should not come back. A real call should. [T-1794](../failed/slips.md) looked for whales that break a call off and start again. [T-1682](https://github.com/DenisSergeevitch/whales2human/pull/1682) asked whether rare types are common ones with a missed click. [T-2020](https://github.com/DenisSergeevitch/whales2human/pull/2020) found that near-identical calls share dates more than chance over all calls. We ask it of the unfamiliar ones only.

## What we did

- **Alike:** same number of clicks, no gap differs by more than 15% of the mean gap.
- **Unfamiliar:** nothing alike, in any clan, on the other half of the dates. Dates are dealt in turn, so neighbouring days part and a form used for days is familiar.
- **Twin:** another unfamiliar call alike, of the same clan, place and day. Copies within 2 ms do not count.
- **Slips:** each unfamiliar call is replaced by a randomly distorted usual call of its own day, just far enough to be unfamiliar.
- **Dates shuffled:** the dates change places among unfamiliar calls of one clan, one place and the same number of clicks, in the last column also of one year.
- Calls that differ from a usual call of the day by **one missed or added click** are taken out first. That leaves 2,437 of 3,445.

## Result

| | Calls | With a twin | Slips, mean (most of 200) | Dates shuffled, mean (most of 1,000) | Shuffled inside a year |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Pacific, planned** | 2,437 | **19.2%** | 10.0% (12.9%) | 13.6% (14.9%) | 15.0% (16.3%) |
| Pacific, one-click cases kept | 3,445 | 24.9% | 12.2% (15.1%) | 18.2% (19.3%) | 19.9% (20.9%) |
| Dominica, second table | 652 | 11.5% | 5.9% (8.9%) | 6.7% (9.4%) | 9.0% (10.6%) |

All seven Pacific clans lie above their slips: FP 45% against 21%, PALI 20 / 11, REG 19 / 5, PO 13 / 5, RI 11 / 10, SH 11 / 7, SI 11 / 1. The test would have seen a clear case: with 30% of the calls made copies it gives the first reading in 50 of 50 worlds.

**Planned reading: a small excess, undecided.** Every condition holds but the 10 points.

### One choice that decides the Pacific verdict

@siriusfreak found it in [review](https://github.com/DenisSergeevitch/whales2human/pull/2113). The plan speaks of "dated calls of 4 to 10 clicks". Our program also loaded calls of 3 and 11 clicks, to look for missed and added clicks. Twelve dates hold only such calls. They shift the dealing of dates into halves, and with it the unfamiliar calls from 3,476, the number in the plan, to 3,445. We had not noticed or named this. We ran the other readings with the same program:

| Reading of the plan | Unfamiliar | Kept | With a twin | Slips, mean (most of 200) | Excess | Mean over 20 other splits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| As first run | 3,445 | 2,437 | 19.2% | 10.0% (12.9%) | **9.2** | 9.9 |
| Only calls of 4 to 10 clicks | 3,476 | 2,524 | 20.5% | 9.8% (11.7%) | **10.7** | 10.7 |
| Dates from calls of 4 to 10 clicks, the others only for the one-click rule | 3,476 | 2,444 | 19.8% | 9.6% (11.7%) | **10.2** | 9.6 |

Under the last two every planned condition holds. We do not change the verdict after seeing this. The excess is about 10 points in every reading, and a limit of exactly 10 cannot decide it.

**After the score:**

- **The split matters.** Over 20 other splits the Pacific excess is 9.9 points on average (7.5 to 12.1), and Dominica 4.1 (−0.6 to 9.8). So the Dominica result does not stand alone. Over 60 splits (`--deals 60`) the Pacific gives 9.8 (6.8 to 12.1): the limit of 10 is reached in 27 of 60, and every split is above all of its 20 slip worlds. **There is an excess, but whether it passes 10 depends on the split.**
- **A few days matter.** Without the five days with most twins, in the real calls and in the slips, the Pacific excess is 7.9 points (5.7 to 9.9).
- **Other limits.** At 10% likeness 16.8% against 7.9%, at 20% likeness 19.6% against 12.3%, with 200 slip worlds. (Corrected in [#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602) from 7.8% and 12.5%, which the program does not repeat.) In each of these one clan falls below its slips (RI, then SH).

## Two other tables

[Second plan](../../experiments/odd-calls-plan.md#second-plan-two-other-tables-23-december-2026), committed in b3988a01a before any twin in them was counted. Each number is a mean over 20 splits of the dates. A table repeats the lead if the excess is 5 points or more and if it holds in 18 of 20 splits, also without the five richest days. With 10% planted copies the share rises by about 12 points in both.

| | With a twin | Slips | Excess (20 splits) | Without the five richest days | Reading |
| --- | ---: | ---: | ---: | ---: | --- |
| [Caribbean and western Atlantic](../../SOURCES.md#s28v-caribbean-repertoires), S28V outside 1996–2017 | 41.7% | 15.7% | **+26.0** (22.6 to 30.3) | +14.2 (11.2 to 21.8) | Repeats |
| [Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects), 2003–2021 | 5.8% | 6.0% | **−0.2** (−1.7 to 1.4) | −1.0 (−2.1 to 0.6) | Does not |

**By the rule: mixed.** The second plan asks for 5 points where the first asked for 10. It was lowered after the Pacific result and before these scores, with the effect of planted copies as the reason. Neither verdict depends on it. The second plan also dropped the rival of shuffled dates. Added after the score, for the first split and with dates shuffled inside a year, the real share is only 1.2 points higher in the Caribbean table and 2.1 in the Mediterranean one. Shuffling cannot move calls of a place with one date.

**How firm is the size?** Excess in points, mean over 20 splits, with 95% intervals from resampled dates (after the score):

| | All kept calls | Without places with one date | Without usual calls at another speed | Without both |
| --- | ---: | ---: | ---: | ---: |
| Pacific | 9.9 [6.0, 14.1] | 9.8 [5.7, 14.1] | 9.6 [5.9, 13.6] | 8.9 [5.4, 12.9] |
| Caribbean and western Atlantic | 26.0 [14.0, 32.6] | 16.8 [7.7, 26.1] | 30.3 [9.0, 41.1] | **7.9 [1.8, 13.9]** |
| Dominica | 4.1 [−0.1, 9.3] | 4.0 [−0.3, 9.2] | 3.3 [1.1, 6.1] | 3.3 [1.1, 6.1] |
| Mediterranean | −0.2 [−3.0, 3.6] | −0.2 [−3.0, 3.6] | 0.7 [−1.1, 2.9] | 0.7 [−1.1, 2.9] |

The Caribbean calls of 2018 to 2020 alone, without both, give 2.5 [−2.1, 6.7] on 191 calls. **The Pacific excess does not need single dates or speed. The Caribbean one mostly does.**

**Why so many in the Caribbean?** Looked at after the score. In one split two days hold over half of the twins: Atlantic Panama on 10 May 1993 and the Gulf of Mexico on 7 June 1992. Each place has one day in the table, as do Antigua, Canouan, Montserrat and St Kitts. There a twin only shows that we never met this dialect again. So we divided the days by how many of their calls are unfamiliar:

| Excess over slips, points | Under 10% of the day unfamiliar | 10 to 30% | 30% or more |
| --- | ---: | ---: | ---: |
| Pacific | +13.4 | +14.3 | +7.0 |
| Caribbean and western Atlantic | +9.7 | +17.4 | +37.8 |
| Dominica | +3.5 | +4.0 | +6.0 |
| Mediterranean | −1.4 | −2.4 | +3.5 |

Groups met once inflate the Caribbean number. They do not explain all of it, and they do not explain the Pacific: an excess is left on days when nearly all calls are familiar. In the Pacific that cell has about 195 calls, in the Caribbean 139.

## Usual calls at another speed

@sergey-nechaev recounted the Pacific table with a separate program, slip worlds included, and found that 448 of the 2,437 calls (18%) are a usual call of the day at another speed. We get the same: 41% of them have a twin, against 14% of the others. They should not count as forms that the catalogue lacks. **The rule:** a usual call of the same clan, place and day has the same number of clicks, and after each call is divided by its mean gap no gap differs by more than .15. Without them, in the real calls and in the slips, 13.6% have a twin against 4.6%, and in the Caribbean table (one split) 31.9% against 6.5%.

The same review tried slips that change the speed of the whole call. With the share of common speed seen in familiar calls (24%) the Pacific excess is 8.7 points. Slips would explain all of it only if about 80% of their variation were common speed.

@siriusfreak compared rhythm with any usual call of the other half of the dates, not only of the day. By that wider rule **46% of the unfamiliar Pacific calls and 39% of the Caribbean ones are a known rhythm at another speed.** The excess stays without them (10.1 and 34.0 points). So "unfamiliar" here means unfamiliar in its timing, and about half of the time not in its rhythm.

## Whose calls are they?

Off Dominica 78 pairs of twins have two named callers, and **in all 78 it is one whale**. This sounds stronger than it is: 71 of the pairs are seven-click calls of one whale, 5722, on 12 February 2010. The planned comparison with names shuffled among the named unfamiliar calls of one unit and day (55%, at most 86%) therefore rests on one whale and one day.

## What it means

- Repeats of unfamiliar calls are not a rule for all sperm whales. In the Mediterranean, slips are enough. Why is open: a smaller or better covered repertoire, or other marking.
- Do not treat all unclassified calls as noise. Some are timings that a whale or a group used several times that day and that the other dates lack. About half of the unfamiliar calls keep a known rhythm at another speed.
- It is no evidence of new words. A whale with its own steady way of making a usual call, or a day measured in its own way, gives twins too.

## Limits

- The slips are independent of each other. Slips that always go the same way are not excluded.
- Part of the clustering is by place and season: with dates shuffled inside a year the excess is only 4.2 points.
- The Pacific table has no callers and no times. A twin may come from the same bout or an answer.
- All tables have served many tests here. How many calls are unfamiliar was seen before the plan, twins were not.
- 36 Pacific calls that carry only the year 1992 are left out.
- Choices the plans did not name: the factor of a slip is log-normal. A slip comes from another day of the clan, or of any clan, if its own has no usual call of that length. Slips go through the one-click rule like real calls. "Without the five days" drops the five richest days of each world, not of the real table. With the days of the real table @siriusfreak gets 6.4 points in the Pacific and 12.7 in the Caribbean table. The counts 1,279 and 787 in the second plan belong to the first of the 20 splits.
- 409 calls of S28V have no place name and form one place of their own. Three of their five dates also have calls named Dominica. Mediterranean calls marked `contam` are kept. Neither changes a reading in the recount of @siriusfreak.

## Independent check

[odd_calls_check.py](../../experiments/odd_calls_check.py) uses the standard library, shares no code and checks the SHA-256 itself. It gives the same numbers of calls and the same shares in both tables, with close shuffles. Its first version kept the 36 calls dated only 1992. This changed the split and gave 20.8%, which led us to try other splits. It covers all four tables and does not repeat the slip worlds. The same agent wrote both. The recount by @sergey-nechaev is by another program and repeats the slip worlds for the Pacific (9.9% there, 10.0% here). The one by @siriusfreak covers all four tables with slip worlds and gives the same excesses: 9.2, 26.0, −0.2 and 4.2 points.

## What would settle it

New recordings with caller names and times. Frozen now: calls unfamiliar to this table by the rule above, one-click cases and usual calls at another speed removed, only groups met on at least three days, twins only from bouts at least 10 minutes apart. Only calls of 4 to 10 clicks are loaded for the dealing of dates. Real if the lower end of the 95% interval from resampled dates is above 0 and the excess is 5 points or more, and no single whale gives more than a third of the twins.

## Credit

Hersh, Gero, Rendell, Cantor, Weilgart and colleagues for the Pacific calls. Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project for the Dominica calls. Vachon, Hersh, Rendell, Gero and Whitehead for the Caribbean table, with recordings from the Watkins Marine Mammal Sound Database (Woods Hole Oceanographic Institution), the Dominica Sperm Whale Project and the authors' own surveys. Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell for the Mediterranean table, recorded by the Balearic and Hellenic survey teams. @sergey-nechaev and @siriusfreak for the recounts.
