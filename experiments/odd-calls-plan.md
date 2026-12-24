# Plan: does an unfamiliar call come back the same day?

@makifag with Claude Opus 5.6 · 23 December 2026 · written before any repeat was counted

## Why

Many calls look like nothing else in the catalogue. They may be slips of the whale, errors of marking, or real calls that we have heard too little. Catalogues put them aside. [T-1682](https://github.com/DenisSergeevitch/whales2human/pull/1682) asked whether rare types are common ones with a missed click. [T-1794](../theories/failed/slips.md) asked whether a whale breaks a call off and starts again. Here: a slip should not be repeated, a real call should.

[T-2020](https://github.com/DenisSergeevitch/whales2human/pull/2020) found that near-identical calls share a date more often than chance over all calls. So some clustering by day is expected. The question is whether slips of the calls of that day are enough to make it for the unfamiliar ones.

**Seen before writing:** only how many calls are unfamiliar at four limits (3,476 of 19,427 at .15).

## Data

[S02](../SOURCES.md#s02-pacific-codas), dated calls of 4 to 10 clicks. All gaps positive. Clans as named, calls without a clan form an eighth group that does not vote.

## Definitions

- **Alike:** the same number of clicks and no gap differs by more than 15% of the mean gap of the two calls.
- **Unfamiliar:** all dates of the table are put in order and dealt in turn into two halves. A call is unfamiliar if nothing in the other half is like it, in any clan. Neighbouring days fall in different halves, so a form that a group uses for days is familiar.
- **Twin:** another unfamiliar call alike, of the same clan, place and date. If no gap differs by more than 2 ms it does not count, since it may be one call listed twice.
- **Measure:** the share of unfamiliar calls with a twin.

## Three rivals

1. **Slips.** Each unfamiliar call is replaced by a slip: a familiar call with the same number of clicks from the same clan, place and day (or, if there is none, any day of the clan) whose gaps are each multiplied by a random factor. The spread of the factor grows from 10% in steps of 5% until the result is unfamiliar. 200 worlds.
2. **Chance of days.** Dates are shuffled among unfamiliar calls of one clan, place and number of clicks. 1,000 times. Also inside one year.
3. **A missed or added click.** An unfamiliar call is explained if removing one click from it, or from a familiar call of the same clan, place and day, makes the two alike. All explained calls are taken out before the main score. This takes out too many, not too few.

## Reading, fixed now

After removal of explained calls:

- **Real calls among them:** the share with a twin is above all 200 slip worlds and all but 1% of shuffles, at least 10 points above the mean of the slip worlds, and above that mean in 5 of 7 clans or more.
- **Slips are enough:** the share is not above 95% of slip worlds.
- Otherwise **a small excess, undecided**.

**Can it see them?** In worlds of slips, 30% of the unfamiliar calls are made copies of another one of the day (5% wobble in each gap). The first reading should come out in 80% of 50 such worlds.

## Second table and named callers

The same score on [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, with unit in the role of place and no vote of clans. Reported beside the main one. There, for twins with two named callers: how often are they one whale, against names shuffled among the named calls of the unit and day? This tells personal forms from shared ones and decides nothing.

Limits .10 and .20 are reported and decide nothing. A second program without shared code recomputes the shares and the shuffles.

## Second plan: two other tables, 23 December 2026

Written after the first result (excess 9.2 points, 10 asked, 7.5 to 12.1 over other splits) and before any repeat in these tables was counted. Seen before: numbers of calls and what slips alone and slips with 10% and 20% copies give in them.

**Tables.** Eastern Caribbean calls of 1981 to 1995 and 2018 to 2020 from [S28V](../SOURCES.md#s28v-caribbean-repertoires), sheet `FULL` (9,164 calls, 1,279 unfamiliar in one split). The years 1996 to 2017 are left out, since they are the calls behind the Dominica table. Mediterranean calls from [S782M](../SOURCES.md#s782m-mediterranean-dialects) (4,861 calls, 787 unfamiliar). Place takes the role of clan. Numbers of clicks without any usual call are left out.

**Score.** Definitions as above, limit 15%, one-click cases taken out. The dates are split 20 times: within each pair of neighbouring dates a coin says which half each gets. For each split 20 worlds of slips. The excess is the real share with a twin minus the mean of these worlds, averaged over the 20 splits.

**A table repeats the lead** if all three hold:

1. The mean excess is 5 points or more. With 10% copies the share rises by about 12 points in both tables.
2. The real share is above all 20 slip worlds in 18 of 20 splits or more.
3. Without the five days with most twins the excess is above 0 in 18 of 20 splits or more.

Both tables: **the lead holds**. One: **mixed**. None: **the lead is dropped**. The first verdict on the Pacific table stays *undecided* in any case. No other limit or subset will decide.

This can show that some unfamiliar calls are made again. It cannot tell a new call from a whale's steady own way of making a usual one.

## Note after review, 23 December 2026

The first plan speaks of calls of 4 to 10 clicks. The program also loaded calls of 3 and 11 clicks, which changed the dealing of dates and the count from 3,476 to 3,445. The plan did not say so. The [page](../theories/current/odd-calls.md#one-choice-that-decides-the-pacific-verdict) gives all readings. "Eastern Caribbean" in the second plan includes one day each off Atlantic Panama and in the Gulf of Mexico. Nothing above this note was changed.

## Added 24 December, after the result

Rules of the program that this plan left open ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). No result changes.

- The random factor of a slip is exp(s · z), with z normal and drawn for each gap, and s the spread that grows from .10. The 5% wobble of the copies is made in the same way.
- If a clan has no familiar call with that number of clicks, the slip starts from any familiar call with it.
