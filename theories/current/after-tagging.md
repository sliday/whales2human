# T-1546 · Companions still left the surface together after the first three hours of tagging

**Joint departures outlast the first hours.** From the third hour after tagging on, two companions left the surface within a minute of each other 6 times, against 0.8 by chance (p = .0009). In the first three hours it was also 6, against 0.6.
So the joint departures of [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384), T-1405, T-1428 and T-1526 are **not just a first shock from the tags.** This does not say how the whales do it, and a boat that stayed near them is not ruled out.

@Danikanik · [#1546](https://github.com/DenisSergeevitch/whales2human/pull/1546). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/after-tagging/plan.md)
· [output](../../experiments/after-tagging/output.txt) · [replay](../../experiments/README.md#after-tagging)

## Why we asked

In [T-1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) four whales in the Gulf of California were up together more than by chance, but mostly in the first six hours. The Dominica records last 4.5 to 12 hours, so their joint departures could have been the same thing. @tutaf found those departures first, in T-1384.

## The test

Pressure of 13 tags on six dates (S06, Jacobs et al.). A departure is the start of a dive below 200 m. Hours count from the later tagging of a pair, taken as the start of that record. For chance, each whale's record slides as a whole by up to 40 minutes.

| Hours after the later tagging | Departures of the earlier tag | Joint | By chance | p |
| --- | ---: | ---: | ---: | ---: |
| **From 3 on (decides)** | 37 | **6** | 0.80 | **.0009** |
| First 3 | 21 | 6 | 0.58 | .0002 |
| From 5 on | – | 4 | 0.46 | .008 |
| From 6 on | – | 2 | 0.29 | .04 |

The share of joint departures falls from 6 of 21 to 6 of 37. Shuffled within pairs, that difference is no larger than luck (p = .72; .71 until 24 December, when [#2508](https://github.com/DenisSergeevitch/whales2human/pull/2508) made the shuffle repeatable).

## Attempts to turn it round

- Together within 10 seconds: 5 against 0.1. Within 120 seconds: 6 against 1.6 (p = .012).
- Surface at 5 or 25 m, slides of 20 or 60 minutes: p ≤ .003.
- Without any one date p ≤ .031. The weakest is without 31 March 2015, which holds three of the six.
- Minutes both are up beyond their two shares: +3.5 per joint hour in the first three hours, +3.4 after (p = .002). Here the excess does not fade as it did in T-1540.
- A second program sharing no code gives the same 6 and 6.

## Limits

**Not repeated elsewhere so far.** With the same rule four close whales in the Gulf of California gave 19 joint departures against 14.3 by chance (p = .13), though 55 against 28 within two minutes ([T-1565](https://github.com/DenisSergeevitch/whales2human/pull/1565)).

The six late cases come from three dates: 2 March 2015 (two), 31 March 2015 (three) and 1 April 2015 (one). All dates were used before, and the ten joint departures of T-1405 were known, though not their hours. This count has twelve because it also takes departures from stays that began before a tag went on.
The boundary of three hours was chosen to split the records, not from what is known about recovery. Late hours are few: from hour 6 on there are two cases.
Joint departures show timing. They do not show a signal.

## What would settle it

Close whales with records of days, or a log of where the boat was. A link that holds a day after the boat has left would be the whales' own.
