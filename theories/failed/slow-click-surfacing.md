# T-1870 · Slow clicks after the last hunting click do not say that the caller's dive is over

23 December 2026 · [@ponikarovskii](https://github.com/ponikarovskii) with Claude Code · [#1870](https://github.com/DenisSergeevitch/whales2human/pull/1870) · [Plan, frozen before the score](../../experiments/slow-click-surfacing/plan.md) · [Programs and numbers](../../experiments/slow-click-surfacing)

**The forecast failed on unseen dates.** A male sperm whale stops hunting and then makes slow clicks. On the dates where we chose the rule it stayed away from hunting for the next ten minutes in 14 of 20 cases. On 174 unseen dates it did so in **4 of 17 (24%)**, against 20% of whales that had been silent just as long. The slow clicks told us almost nothing that the silence had not told us already.

The plan asked for a gap of 25 points. No progress check moves.

## Result

| Test dates, scored once | Cases / dates | No hunting for 10 min | Compared with | Difference by date | p | Needed |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Matched silent stops | 17 / 12 | 24% | 20% | +0.10 | .24 | ≥ 0.25 and p ≤ .01 |
| The same with quiet peers | 17 / 12 | 24% | 27% | +0.03 | .42 | ≥ 0.25 and p ≤ .01 |
| Stops of the same date | 17 / 12 | 24% | 16% | +0.11 | .15 | > 0 and p ≤ .05 |
| Model of silence, dive clock and level | 17 / 12 | 24% | 24% | +0.06 | .32 | > 0 and p ≤ .05 |
| Back to hunting after 10 to 35 minutes | 17 / 12 | 18% | 14% | +0.11 | .19 | side question |

The first column counts cases, the difference weighs each date once, so the two need not agree. There were enough cases for a verdict (12 on 8 dates were asked). No single winter carries the result, and without 17 and 19 March 2017 it is the same. [All numbers](../../experiments/slow-click-surfacing/test.txt), [the checks asked for in review](../../experiments/slow-click-surfacing/test-checks.txt), [each stop](../../experiments/slow-click-surfacing/test.csv).

**The same caller?** Not settled. Only two cases, both on 3 March 2018, had echoes in both sounds. One fits its own stop, but also 29 of the 40 other stops of that date. The other does not fit.

The forecast for that group alone, asked for in review and deciding nothing: no hunting for ten minutes in 1 of the 2, against 18% after matched silent stops. For all nine runs that began within 90 s of the stop it is 2 of 9 (22%) against 14%. So the test says nothing about a caller known to be the same whale.

## Were they slow clicks at all?

Mostly yes. A reader who did not know the outcomes saw the 17 runs mixed with ten false strips. All ten false ones were rejected and [15 of the 17 runs](../../experiments/slow-click-surfacing/test-read.csv) were called slow clicks. Without the other two (13 November 2019, 5 March 2021) the count is 4 of 15, difference +0.14, p .20.

## Why the seen dates misled us

- **The rule was fitted to few dates.** 20 cases came from seven dates, and we had tried several limits on them.
- **Far fewer cases.** We expected about 90 cases and found 17. The seen dates were chosen partly because slow clicks had been noticed there.
- **More noise among fewer runs.** Moving the slow clicks by up to 8 s still gave 2 to 5 runs against 17. On the seen dates it was 1 against 21.
- **One loose reading looks better and does not count.** With any number of whales in hearing there are 24 cases, 8 without hunting (33%), +0.22 against the same date with p .03. The matched comparison stays at p .08. With almost no overlap it is 1 of 7.

## What survives

Slow clicks are made around the surface, as tags show. That does not make them a signal that the dive is over: one hydrophone hears males return to hunting within ten minutes after three in four such runs. A male may use them in the middle of a dive, or a second male may be the caller. Without a tag or an array we cannot tell which.

## How it was checked

A second program, written by another agent from the plan without opening ours, returned the same 17 cases, the same four, and the same differences and p to the third decimal ([its output](../../experiments/slow-click-surfacing/second)).

**Changed after scoring.** Two repairs in [echo.py](../../experiments/slow-click-surfacing/echo.py), which had stopped with an error. (1) The table stores the stop cut to a whole second, so in one case (28 January 2022) the first slow click fell before the search began. (2) With a single date there is no chance level, and the program now says "too few". Neither touches the main result. The case of (1) has no echo and is left out either way. One hour (1 December 2018, 23:00) has no pulses at all in our tables. The plan had no rule for that and it counts as silence.

**Next.** Do not retry this rule with one hydrophone. A test would need the caller's own depth or position: a tag, or an array that follows each male. The [Norwegian recordings of 2023-24](../../SOURCES.md#s09-whalesonic) have seven synchronised recorders and slow clicks.
