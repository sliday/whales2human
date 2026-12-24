# Plan · Does the beat of a whale's own clicks tell how deep its dive will go?

Frozen before the depth of any test dive was compared with a beat. Owner @ponikarovskii, with Claude.

**Question.** Three minutes into a descent a sperm whale has clicked a few hundred times and is still far above its hunting depth. Does the beat of its last minute of clicks forecast how deep this dive will go, beyond its depth and speed so far and the depth of its earlier dives?

**Why it might.** A hunting whale waits for the echo before it clicks again, so a slower beat means it listens further ahead. [Fais and others 2015](https://doi.org/10.1007/s00265-015-1877-1) read the clicks of descending whales as a search set for one food layer. If the whale has chosen the layer when it leaves, the beat should give the choice away early.

**Scope.** These are hunting clicks, which are sonar and not codas. The stage "caller" of the progress bar asks to *tie a call to what the caller itself does next*. [T-1420](../../theories/failed/caller-ascent.md) tested hunting clicks under that stage and left the question open to the maintainer. So do we. Nothing here is about a listener or a message.

**Closest results.** [W02](../../discoveries/dive.md) ties a fast *coda* opening to a *long* dive, and earlier swimming speed did as well. T-1420 asked whether slowing hunting clicks forecast the *ascent* and failed. [T-1376](../../theories/current/dive-memory.md) and [T-1567](../../theories/current/dive-memory-again.md) found that a dive resembles the last one, so earlier dives are in our baseline. They share tags with us, not the question. **What tells the explanations apart:** the same whale, at the same depth and speed after the same last dive, with a slower beat goes deeper.

## Data

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales): `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`), columns `sss` (seconds on the tag), `tag`, `z` (depth of the click, m), and the list of 118 tags with place and year (`ListOfTagsUsed.txt`, SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`). The 32 tags outside that list are not used. The recording date is the tag name without its last letters.

**Seen already.** Everything on the development tags: windows of 30 to 300 s, six readings of the beat (median of the window, of its last part, its log, and depth plus 750 m/s times the interval as median, late median and 90th percentile), the deepest click, 90th percentile, median, depth at 10 minutes, depth of levelling off, depth from 5 to 15 minutes as outcomes, forecasts by levels and by changes. The development set includes 1, 7 and 10 April 2015, whose *codas* are spent. We used their hunting clicks only. **On the test tags** we have seen names, places, hours, the number of eligible dives, and by sea the spread of beat, depth and speed at the forecast. We have not computed the depth of any of their dives. Other pages reported dive depths of some of these tags (T-1376, T-1567), none against a beat.

| Set | Places and dates | Dives scored | Dates |
| --- | --- | ---: | ---: |
| Development | Dominica 2014 and 2015, Gulf of Mexico 2001 and 2002 | 196 | 22 |
| **A, later and other recordings** | Gulf of Mexico 2003, Dominica 24 March 2018 (`sw18_083a`), Mediterranean 2001 and 2003, Delaware 2003, Kaikoura 2013, Norway 2005 to 2019 | 202 | 27 |
| **B, the Azores**, another population and field team | 2010, 2018 to 2021 | 268 | 23 |
| Spent, no vote | the other Dominica tags of 2016 to 2018, on dates the [register](../../tools/encounter-register.md) calls spent | 35 | 5 |

Tags with scored dives are listed by `score.py count`. Tags of one date always stay together, so a dive heard by two tags never counts as two dates.

## Rules

1. Drop clicks without a finite depth. Sort by time, keep the first of equal times.
2. A **dive** starts with the first click after a silence of 300 s or more, or with the first click of the record, and lasts until the next such silence or the end of the record. `u` is the time since its first click. An interval belongs to its later click.
3. The **forecast is made at u = 180 s.** A dive is eligible if, by then, it has at least 30 intervals of 0.2 to 3 s, at least 10 of them with u above 120, at least 10 clicks with u from 120 to 180, and depth growing by 0.5 m/s or more over those last clicks (least-squares slope). Nothing after 180 s decides who qualifies.
4. The **beat** is the median interval between 0.2 and 3 s with u above 120 and up to 180.
5. Known at the forecast: depth of the first click `z0`, of the last click up to 180 s `zw`, slope of depth over all clicks up to 180 s `v` and over the last minute `v2`, and the depths and the same quantities of the whale's earlier eligible dives in this record.
6. **Outcome:** the depth of the deepest click of the dive. The first eligible dive of a record is never scored. It only serves as an earlier dive.

## Two tests, each on A and on B

**1. Within one whale.** Take beat, outcome, `z0`, `zw`, `v`, `v2` and the depth of the previous eligible dive. Subtract the mean of each tag (tags with one scored dive drop out). Regress beat and outcome on the other five by least squares, without an intercept. Add up the products of the two residuals by date. One-sided p is the share of ways to flip the signs of whole dates that give a sum as high or higher: all ways up to 16 dates, else 100,000 random ones, seed 1. The expected slope is positive.

**2. Forecast from the past alone, with fixed numbers.** We forecast the change `dy` = outcome minus the mean outcome of the earlier dives. Each other quantity is also its change from the mean of the earlier dives. `d_prev` is the previous outcome minus the mean of the earlier ones.

| | constant | d_z0 | d_zw | d_v | d_v2 | d_prev | d_beat (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | −6.647 | −0.2405 | 0.4109 | −8.768 | −26.50 | 0.3560 | |
| With the beat | −1.861 | −0.0838 | 0.4925 | 51.47 | −63.77 | 0.3015 | **328.6** |

Fitted on development dives by least squares, each dive weighted by 1/√(dives of its date). [model.json](model.json) has all digits. Score: the sum of squared errors over all dives, with a 95% interval from drawing dates anew 10,000 times.

**On the development dates** (one date left out at a time): slope 466 m per second of beat, p .0009, 14 of 18 dates positive. The beat takes 11.0% off the squared error (3.1 to 17.9). This is where the rule was chosen, so it proves nothing.

## Decision

- A set **passes** if the slope is positive with p ≤ .025 **and** the forecast with the beat has the lower sum of squared errors.
- **The rule held** if A passes, or if A has a positive slope and B passes. B is as unseen as A.
- **It transferred** if both A and B pass.
- **It failed** if neither passes. The page then goes to the failed theories.
- The interval of the forecast is reported whatever it is. If it reaches below zero we say that the size of the gain is unsure.
- By resampling development dates the first test finds a true effect of that size in about 99% of sets of 27 dates.

## Checks without a vote

Written before the score in [checks.py](checks.py): (1) the beat of the *previous* dive in place of this one should give nothing; (2) squares of the five known quantities and depth times speed added; (3) without the last dive of a record, which the end of the tag may cut; (4) each date left out; (5) the forecast one minute earlier; (6) the baseline fitted anew in the same sea on levels, date by date; (7) the same without earlier dives; and each sea of A alone. A second program will be written from this text alone by someone who has not seen the first.

**What this cannot exclude.** The whale may hear the food layer or the sea floor during the first three minutes, and then both the beat and the depth follow from what it heard. Pitch and strokes are not in the table. A link would be a forecast, not a cause.
