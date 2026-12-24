# Does a quickening opening predict a longer rise?

**No gain on the held-out dates.** In eight rises, the mean absolute
error for remaining time within the next minute went from **7.96 to
8.40 seconds** after adding gap order. Four rises outlasted the minute.
Following every rise to its measured end gave **40.24 to 40.40 seconds**
and a loss on every date. Retire this forecast. The sample is too small
to resolve the biological question.

[T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· @sotnik000 with OpenAI Codex · 23 December 2026 · exploratory
· [Plan before scoring](https://github.com/sotnik000/whales2human/blob/2c5077f1b88c68a4770aad7dc79ffc086368a380/experiments/tilt-or-travel/rise-plan.md)
· [Replay](../../experiments/README.md#remaining-rise-time)

## Which movement can still be predicted?

All [nine paired series](tilt-or-travel.md#did-the-nine-paired-series-fail-because-of-competing-marks)
came after a rise began. Exclude **all of 12 May 2016**, including both
tags, from this follow-up. At the third recorded mark of an outside
series A, ask how long B's tag will keep ascending. [#693](depth-retrace.md)
measured five-second retracing and [#1174](heard-coda-surfacing.md)
forecast surfacing. Here the rise can also end well below the surface.

Read pressure on the wearer's tag with one-second trailing medians.
At each whole second require depth greater than 1 m and a drop in
depth of at least 0.20 m over two seconds. Require an unbroken run from
the whole second at or before onset through that at or before click three,
and check both exact mark times too. Use the first eligible third mark in
each run. Stop at the first whole second failing either condition. Fractions
of seconds reflect where the click falls between sensor checks. A brief
slowdown can split one long ascent into several runs.

Both models know depth, speed over two and five seconds, pitch and its
change, time already rising, projected time to the top metre, recent
depth variation, recent marked starts and both gaps without their order.
Only the second knows the signed difference (gap one minus gap two)
divided by their sum. Predict **more** remaining time when it is positive.
Use the [same training rules](../../experiments/tilt-or-travel/rise-plan.md)
for both ridge fits. Average absolute errors within date, then equally
over dates. The estimated slope was **−1.58 s** per training SD, opposite
to the prediction. The sign alone cannot support a shorter-rise claim.

## Independent of the example and training

Use Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) on
12 dates and Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment)
for 103a only in forecasting, all field recordings from the Dominica
Sperm Whale Project. Pair with Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture)
pressure and pitch. Use one view per date and the
[original stops](../../experiments/count-surprise/plan.md#recordings-and-clocks).
The six later dates are separate from the seven training dates. All 13
are previously studied recordings from one collection. Prior studies
include some of these same movements, including [our five-second test](tilt-or-travel.md).
These are new outcomes on known data. Wearers, units and outside sources
can recur. No independent population or blind replication.

| Panel | REC | Series / clicks | Outside | <3 or tiny gap | Clash | Time | No rise at start | Interrupted | Repeated in rise | Scored |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 103 | 2491 / 13973 | 1525 | 7 + 3 | 666 | 23 | 574 | 18 | 181 | 53 |
| Test | 42 | 557 / 3166 | 360 | 0 | 116 | 0 | 199 | 4 | 33 | 8 |

Require both gaps ≥10 ms. Exclude other marked clicks from 2 ms before
onset through issue on this tag, including other excerpts. No deadline.
Check time and movement before taking the first eligible issue. Hiding
later marks preserved the chosen prefixes. No missing follow-up. Of 53
training rises, 35 slowed, nine reached the top metre and nine lasted
at least a minute. Training tags 106a, 114b, 119a, 061b, 078a, 085a
and 090a contributed 0, 1, 0, 25, 8, 9 and 10. Test tags 097a, 115b
and 134a had no eligible rise.

## Every test decision

CSV line includes the header. A plus means the second gap was shorter.
Time is in seconds from click three. For the planned one-minute test,
replace values above 60 in the observed column by 60. The two prediction
columns in each group give the baseline then the model with gap order.

| Tag / line | Order | Already rising | Observed | Base 60 | Add 60 | Base full | Add full |
|---|---|---:|---:|---:|---:|---:|---:|
| 091a / 2617 | + | 418.8 | 227.18 | 56.77 | 55.98 | 169.04 | 168.60 |
| 100b / 3069 | + | 3.7 | 0.26 | 18.60 | 18.66 | 29.32 | 29.39 |
| 100b / 3091 | + | 11.1 | 0.88 | 20.81 | 20.32 | 31.60 | 31.38 |
| 100b / 3092 | + | 1.2 | 8.84 | 17.50 | 17.70 | 26.67 | 26.81 |
| 100b / 3099 | + | 1.7 | 2.28 | 14.63 | 14.55 | 17.05 | 17.06 |
| 103a / 3094 | − | 244.3 | 128.74 | 47.83 | 47.65 | 125.46 | 125.35 |
| 103a / 3168 | + | 390.9 | 253.11 | 55.51 | 54.73 | 161.08 | 160.64 |
| 103a / 3221 | − | 254.3 | 162.72 | 59.20 | 58.34 | 185.88 | 185.45 |

The four short runs all slowed in one excerpt, sw100b003. All four
long runs reached the surface layer. Only 103a supplied both signs.
On line 3091 the second gap shortened by 35 ms but the rise failed
the speed criterion at the next check. On 3168 a shorter second gap
preceded another 253 seconds of ascent. One rise had lasted 11 seconds at issue, the other nearly 391.
The forecast already knew how long each had been going.

| Date | Cases | Base 60 | Add 60 | Gain omitting date | Base full | Add full |
|---|---:|---:|---:|---:|---:|---:|
| 2015-04-01 | 1 | 3.229 | 4.023 | −.264 | 58.142 | 58.578 |
| 2015-04-10 | 4 | 14.821 | 14.742 | −.700 | 23.096 | 23.097 |
| 2016-04-12 | 3 | 5.818 | 6.424 | −.358 | 39.488 | 39.531 |

At 60 s the gain was −0.440 s, with a descriptive 95% interval of
−0.753 to −0.070 across just 27 ordered date resamples. Two cases
and one date improved. Continuing to 1 m at current speed scored
18.978 s, the training median 36.132 s. On the six quicker openings
the base and added errors were 7.513 and 8.011 s. On the other two
they were 6.482 and 7.002 s. We missed the one-second and 5% gains,
positive slope, date majority and planned support (ten rises with
both signs represented on at least two dates).

## Attempts to disprove the forecast

* All 12 within-date rotations of the signed feature matched or beat
  the real gain. Seven cases could move. This breaks its relation to
  magnitude, so also try reversing the order within each pair of gaps,
  one whole date at a time. Three of eight sign assignments matched or
  beat the gain. Reversing all dates gave −.538 s. Neither exercise
  creates new encounters.
* With motion shifted 10 s earlier the update **saved .032 s** on six
  cases. This uses future sound as a placebo. Moving sensor time half
  a second earlier lost 1.192 s, later lost .296 s. Each shift replaced
  one of the eight cases. These shifts probe unknown delay and drift.
* The stricter .40 m rule saved .009 s on five cases. Allowing another
  decision after 60 s saved .112 s on ten cases. Both slopes remained
  negative. At a 120 s horizon the update lost .587 s.
* Removing the largest training date, 061b, lost .272 s. Excluding
  114 and 119 to remove known cross-panel wearer overlap including
  sibling tags lost .505 s. Also removing 106 and 061 and testing only
  the five cases with known units gave 8.302 vs 8.305 s. These checks
  use S19A Name and Unit as metadata. The 103a wearer is unknown.
* The [uncapped check](https://github.com/sotnik000/whales2human/blob/8293e125cbf205385c10dd73391b7f1c74be5fc0/experiments/tilt-or-travel/rise-plan.md#follow-the-long-rises-to-their-actual-end)
  was added after the minute scores. All endpoints were observed. Refit
  without upper clipping. Seven test orders survive ±2 ms per gap,
  excluding 3221. Their errors were 42.963 s vs 43.201 s (43.249 with
  reversed order). Holding out each of the eight contributing dates in
  turn also raised error, 9.149 to 9.313 s at 60 s and 35.767 to 35.973 s
  uncapped. This recycles the training dates.

## What remains uncertain

Full-series matching to sibling tags after scoring (same count and all
gaps within 2 ms) found five training copies, one labelled wearer on the
other tag and four labelled outside. No test case had such a match. Some
had no second view. Local labels do not establish two identified animals,
direct paths or hearing. Missing marks cannot imply silence. No raw
echo, clipping, masking or subsecond synchronization check was possible
from these tables. Sensor filtering and near-surface pressure can change
where the rise appears to end.

A separate implementation walked backwards from each decision to locate
the run and used augmented least squares. It reproduced every later case
and both models at both horizons. The next useful test needs several
new encounters with both gap orders during comparable stages of ascent,
continuous pressure and verified callers. In particular, look for both
orders in short rises as well as long climbs before scoring.

[Reverse prediction on additional recordings](earlier-end.md) tests the
negative slope learned here, including an order reversal and a check for
brief interruptions.
