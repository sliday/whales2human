# T-339 · Two whales' feeding buzzes were linked minute to minute, and nothing here shows which one led

When one tagged sperm whale off northern Norway made a feeding buzz, a
second tagged whale was a little more likely to buzz in the following
minute:
29.1% of minutes against 23.5%. After allowing for what the second whale
was already doing, the difference was **2.65 points** across 11,795 minute
pairs on seven dates. Chance alignment within a day rarely gives that much
(p = .005).

**The rule fixed in advance does not count this as a cue.** Only three of
the seven dates were positive and one date carried the result. Checks
added after scoring show that on that date the two whales' dive cycles ran
in step for hours, and that the link there fell to chance once the first
whale's depth was taken into account.

**The pooled scores cannot say who leads.** The plan also compared the
score with a time-reversed one, which came out at 2.47 points, and I first
read that as "no better forward than backward". Review showed that 11,050
of the 11,795 forward minute pairs return in the reversed score with the
two whales' roles swapped, so the two numbers are close to one
measurement. A check added at review holds each recipient fixed. It found
no ordered pair with a clear lead, and it would have missed one-way
copying in fewer than about one minute in ten.

**One planted model gives a narrow bound.** If every whale copied each
other whale's last finished minute at one rate, a rate of 7.5% or more on
the grid tested would have given a higher score than the one observed.
That figure belongs to that model. If one whale per date leads and the
others copy it, the same score fits 10% and excludes 15%.

@ildarshidullin-png · [#339](https://github.com/DenisSergeevitch/whales2human/pull/339)
· [plan and decision log](../../experiments/buzz-copy-plan.md)
· [replay](../../experiments/README.md#buzz-copy-scale).
Follows [T01](../current/dive-intention.md) and [T-95](shared-foraging.md).
At least nineteen earlier forecasts used one to four of these pairs, each
with its own score. This one pools every pair once and says how large an
effect the recordings could have shown.

[Elapsed onset audit](../../experiments/buzz-lag-coverage/README.md) ([#2352](https://github.com/DenisSergeevitch/whales2human/pull/2352)): the previous finished minute and elapsed 60-second lag disagree on the two available 2017 deployments.

## What was asked

A buzz is the rapid run of clicks a sperm whale makes as it closes on
prey. The [2005 and 2017 team](../../SOURCES.md#s148m-norwegian-minute-records)
and the [2019 team](../../SOURCES.md#s160w-norway-2019-paired-tags) marked
each buzz on the tag of the whale that made it and published one row per
minute.

Take two whales tagged at the same time and call them A and B. At the
start of each of B's minutes, ask whether B will start a buzz in that
minute. Compare the minutes after A buzzed in its latest finished minute
with the minutes after A did not. Compare only minutes in which B's own
recent state was the same: whether it buzzed in each of its last two
minutes, whether it was below 20 m, and whether it was heading down, up or
staying level. The **score** is the difference in B's buzz rate. Zero
means A's buzz adds nothing to what B was already doing.

Only baseline minutes count. Sonar and playback periods, which can disturb
both whales at once, are left out of the main score.

## Seven dates

| Date | Tagged whales | Minute pairs | After A buzzed: B buzzed / did not | After A did not: B buzzed / did not | Score |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 3 | 4,467 | 120 / 636 | 629 / 3,082 | +0.0114 |
| 2017-07-01 | 2 | 559 | 11 / 68 | 68 / 412 | −0.0074 |
| 2017-07-05 | 2 | 536 | 15 / 100 | 100 / 321 | −0.0060 |
| 2019-08-29 | 2 | 1,981 | 244 / 299 | 302 / 1,136 | +0.0921 |
| 2019-09-02 | 2 | 602 | 18 / 104 | 107 / 373 | −0.0192 |
| 2019-09-12 | 4 | 3,171 | 334 / 872 | 794 / 1,171 | −0.0129 |
| 2019-09-16 | 2 | 479 | 139 / 65 | 65 / 210 | +0.2101 |
| All | 17 | 11,795 | 881 / 2,144 | 2,065 / 6,705 | **+0.0265** |

A minute of B counts once for each A, so the 11,795 pairs come from 8,006
distinct minutes and 25 ordered pairs of whales. Left out, by the first
check that failed: 9,887 minutes when A's record did not cover the cue,
2,915 outside baseline, 1,200 with B's own buzz or depth unknown, 189 with
A's buzz unknown and 50 without two earlier minutes. No date fell below the
count floor. The fourth tag on 2019-09-12, sw19_255d, served as A only.
Table 1, note 2 of the [2019 article](../../SOURCES.md#s160w-norway-2019-paired-tags)
says it "suffered a depth sensor failure during the baseline period", and
the file holds 4.3 hours from it. The plan fixed that choice before
scoring. The rows that were released look regular.

## Where the score sits

| Comparison | What it keeps | Score |
| --- | --- | ---: |
| Whales tagged on different dates, same time of day (210 pairs) | The daily rhythm only | +0.0019 |
| Same day, A's record rotated by at least 30 minutes (2,000 draws) | Each whale's own rhythm and the shared day | +0.0001, SD 0.0095 |
| Same day, true timing | Everything | +0.0265 |
| Same day, A's first minute **after** B's minute ended | Nearly the same minute pairs with the roles swapped, [as shown below](#what-the-backward-comparison-can-show) | +0.0247 |

The 95th percentile of the rotated draws is +0.0162. Nine of the 2,000
draws reach the observed score.

Two dates in 2019 had two tags on one animal. Those give the largest
agreement the measurement can return. At the overlapping minute the raw
difference in buzz rate between "the other tag has a buzz" and "it has
none" was +1.00 on one whale (558 minutes) and +0.73 on the other, whose
two tags counted minutes 35 s apart. Between separate whales the same raw
difference was +0.039. One minute later the same animal still differed by
+0.43 to +0.51, which is simply its own persistence. Between separate
whales that value was +0.056.

## Why this is not a cue

The [plan](../../experiments/buzz-copy-plan.md#decision-fixed-now) required
four things before any score was computed. One held.

| Requirement | Result |
| --- | --- |
| Pooled p ≤ .01 against the rotated days | **Passed**, p = .0050 |
| Positive on at least five of seven dates | Failed, three dates |
| Still positive with p ≤ .05 when any one date is left out | Failed. Without 2019-08-29 the score is +0.0102, p = .165 |
| Forward score above the time-reversed score | Not met: +0.0265 against +0.0247, difference +0.0018, p = .43. This requirement could not have detected a lead, as the next section shows |

Leaving out any other date kept the score between +0.0177 and +0.0426
with p ≤ .037. By the frozen rule this is a **timing association without
a cue**. The second and third requirements fail on their own. The label
means that the plan's conditions for a cue were not met. It does not mean
that direction was tested and found absent.

## What the backward comparison can show

*Added at review and post hoc. @DenisSergeevitch and
[T-368](buzz-direction.md) by @9yocat-rgb found the overlap described
here.*

Both whales of a pair take both roles. Suppose A's minute is the last one
that finished before B's minute began. Then B's minute is also the first
one that begins after A's minute ends. The forward score uses those two
minutes with A's as the cue and B's as the outcome. The reversed score
uses the same two minutes with B's as the "future cue" and A's as the
outcome.

One real example from 16 September 2019, with the row names of the
[2019 file](../../SOURCES.md#s160w-norway-2019-paired-tags):

| Comparison | Earlier minute | Gap | Later minute |
| --- | --- | ---: | --- |
| Forward | sw19_259b, row 43960, 12:09:47, a buzz. The cue | 36 s | sw19_259a, row 43661, 12:11:23, a buzz. The outcome |
| Reversed, roles swapped | The same row 43960. Now the outcome | 36 s | The same row 43661. Now the "future cue" |

**11,050 of the 11,795 forward minute pairs (93.7%)** return this way
among the 11,771 reversed pairs. The two scores differ only in whose
recent history is held constant. Of the 745 that do not return, 711 are
on 12 September 2019, where sw19_255d is a caller and never a recipient.

So nearly equal pooled scores were to be expected, whoever led. A planted
check confirms it. Every record is rotated within its own day. On each
date one whale, drawn at random, leads, and the others copy its last
finished minute at a set rate. The leader copies nobody.

| Planted one-way copy rate | Pooled forward score | Pooled forward minus reversed | Detected by the per-recipient summary |
| ---: | ---: | ---: | ---: |
| 0 | +0.0004 | +0.0001 | 6.2% |
| 3% | +0.0107 | +0.0005 | 14.6% |
| 5% | +0.0194 | +0.0008 | 29.2% |
| 7.5% | +0.0274 | +0.0007 | 59.8% |
| 10% | +0.0371 | +0.0007 | 82.8% |
| 15% | +0.0552 | +0.0015 | 98.2% |
| 20% | +0.0745 | +0.0018 | 100% |

The pooled difference stays near zero even when a whale copies its
leader in a fifth of its minutes. The plan's fourth requirement would
have failed in the same way with a real leader present.

**Holding the recipient fixed.** For each ordered pair take only the
minutes of B that have both cues: A's last finished minute and A's first
minute after B's ends. B, its minutes and its own history are then the
same in both scores. Only the side of A's minute changes. If B follows A,
B's forward score should exceed its reversed score, and with the roles
turned the sign should flip.

| Date | Recipient B | Caller A | Minutes | Forward | Reversed | Forward − reversed | p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | sw05_199a | sw05_199b | 796 | +0.0210 | +0.0598 | −0.0388 | .27 |
| | sw05_199a | sw05_199c | 769 | +0.0312 | +0.0294 | +0.0018 | .94 |
| | sw05_199b | sw05_199a | 797 | +0.0872 | +0.0455 | +0.0417 | .44 |
| | sw05_199b | sw05_199c | 664 | −0.0479 | −0.0603 | +0.0124 | .60 |
| | sw05_199c | sw05_199a | 770 | +0.0182 | −0.0036 | +0.0218 | .61 |
| | sw05_199c | sw05_199b | 662 | −0.0143 | +0.0191 | −0.0334 | .18 |
| 2017-07-01 | sw17_182a | sw17_182b | 277 | −0.0006 | +0.0167 | −0.0173 | .55 |
| | sw17_182b | sw17_182a | 279 | −0.0147 | +0.0271 | −0.0418 | .71 |
| 2017-07-05 | sw17_186a | sw17_186b | 266 | −0.0539 | +0.0055 | −0.0594 | .30 |
| | sw17_186b | sw17_186a | 267 | +0.0828 | −0.0599 | +0.1426 | .22 |
| 2019-08-29 | sw19_241a | sw19_241b | 982 | +0.0985 | +0.0702 | +0.0284 | .38 |
| | sw19_241b | sw19_241a | 987 | +0.0811 | +0.1213 | −0.0402 | .21 |
| 2019-09-02 | sw19_244a | sw19_245a | 296 | −0.0131 | −0.0411 | +0.0280 | .46 |
| | sw19_245a | sw19_244a | 297 | −0.0176 | −0.0189 | +0.0012 | .98 |
| 2019-09-12 | sw19_254a | sw19_255b | 398 | +0.0025 | −0.0524 | +0.0549 | .44 |
| | sw19_254a | sw19_255c | 363 | −0.0867 | −0.0036 | −0.0831 | .09 |
| | sw19_254a | sw19_255d | 233 | −0.0235 | −0.0646 | +0.0411 | .58 |
| | sw19_255b | sw19_254a | 396 | −0.0834 | −0.0514 | −0.0320 | .40 |
| | sw19_255b | sw19_255c | 470 | +0.0275 | −0.0066 | +0.0341 | .22 |
| | sw19_255b | sw19_255d | 232 | +0.0459 | −0.0614 | +0.1073 | .029 |
| | sw19_255c | sw19_254a | 361 | +0.0619 | −0.0077 | +0.0697 | .24 |
| | sw19_255c | sw19_255b | 470 | −0.0526 | −0.0103 | −0.0423 | .40 |
| | sw19_255c | sw19_255d | 233 | +0.0447 | +0.0427 | +0.0020 | .98 |
| 2019-09-16 | sw19_259a | sw19_259b | 239 | +0.2256 | +0.1482 | +0.0774 | .41 |
| | sw19_259b | sw19_259a | 237 | +0.2103 | +0.2540 | −0.0437 | .54 |
| All | | | 11,741 | +0.0261 | +0.0251 | +0.0010 | |

Each p is two-sided, from 2,000 draws in which every tag is rotated
within its own record. One of the 25 ordered pairs is below .05, and
chance alone gives about one. On the two dates that carry the pooled
score the differences are +0.03 and −0.04 on 29 August and +0.08 and
−0.04 on 16 September. Opposite signs within a pair are expected, because
each whale's forward pairs are the other's reversed pairs. None of the
four stands out from rotated records (p ≥ .21).

The summary is the mean absolute difference over ordered pairs, weighted
by the forward weight of each pair: **0.0382, against 0.0335 (SD 0.0071)
for rotated records, p = .24**. In the planted table above it detects
one-way copying at a rate of 10% in 83% of trials and at 5% in 29%. The
observed value lies below the 5th percentile of the planted values at 10%
and above.

This check is limited in three ways. Rotation removes the shared rhythm
along with any lead, so the tails are approximate. The summary cannot see
two whales copying each other equally. I chose it after seeing the
result.

## What one planted copy model excludes

Rotate A within the day so that it carries no real information. Then make
B copy A's last finished minute in a chosen share of minutes and score the
result. This shows what the procedure returns when the answer is known.

| Planted copy rate | Mean score | 5th percentile | Detected |
| ---: | ---: | ---: | ---: |
| 0 | +0.0002 | −0.0143 | 5.4% |
| 1% | +0.0081 | −0.0094 | 20.2% |
| 2% | +0.0164 | −0.0002 | 49.8% |
| 3% | +0.0245 | +0.0083 | 81.0% |
| 5% | +0.0425 | +0.0246 | 99.8% |
| 7.5% | +0.0636 | +0.0466 | 100% |
| 10% | +0.0850 | +0.0684 | 100% |

"Detected" means above the 95th percentile of the rotated days, 500 draws
per row. The score is a little under the copy rate because B's own last
minutes already hold part of what it copied. The observed +0.0265 lies
below the 5th percentile for 7.5% and every larger rate, and just above it
for 5%. So **for this model the grid bound is 7.5%**. The plan's stricter
target of excluding 5% was missed by a narrow margin.

The bound describes this planted model on this grid: 0, 1, 2, 3, 5, 7.5,
10, 15 and 20%. Every recipient copies every caller, at one rate, in any
minute. It does not cap copying in general. In the one-way model of the
previous section the 5th percentile of the pooled score is +0.0153 at a
copy rate of 10% and +0.0320 at 15%, so the observed +0.0265 fits 10% and
excludes 15%.

## Checks listed before scoring

| Variant | Minute pairs | Score | p |
| --- | ---: | ---: | ---: |
| All minutes with known buzz, including sonar periods | 14,710 | +0.0288 | .006 |
| Without the 2005 trio | 7,328 | +0.0340 | .004 |
| Strata from B's buzz history only | 11,795 | +0.0263 | .010 |
| Cue = any buzz in A's last three finished minutes | 11,749 | +0.0204 | .014 |

Moving the cue from 15 minutes before to 15 minutes after B's minute gave
+0.0247 one minute after, +0.0060 at the overlapping minute and +0.0265
one minute before. Every other offset fell between −0.0101 and +0.0196,
inside the rotated range of about ±0.020. There is no peak at a single
offset that would point to a clock error or to a short response delay.
Because both whales take both roles, this profile is close to symmetric
around the overlapping minute by construction.

**How far apart were they?** For each sonar session the 2019 file gives
the closest the source vessel had come to each whale so far. At the moment
the vessel was closest to the nearer whale, the other whale was at least
its own closest distance away. The gap between the two numbers is
therefore a lower bound on the distance between the whales at that moment.
It says nothing about other moments and gives no upper bound.

| Date | Pair | Session | Closest approach to each whale, km | Whales apart by at least, km | Score |
| --- | --- | --- | ---: | ---: | ---: |
| 2019-08-29 | sw19_241a, b | 1 | 2.99 and 2.93 | 0.75 | +0.0921 |
| | | 2 | 6.30 and 5.40 | 1.39 | |
| | | 3 | 0.31 and 1.26 | 2.04 | |
| 2019-09-02 | sw19_244a, 245a | 1 | 23.78 and 0.92 | 22.86 | −0.0192 |
| | | 2 | 23.80 and 0.24 | 23.56 | |
| 2019-09-12 | sw19_255b, c | 1, first 16 minutes | 12.18 and 7.11 | 5.55 | −0.0526 and +0.0274 |

On 2 September the vessel passed within a kilometre of one whale while the
other stayed about 24 km from it. Those two whales were more than 22 km
apart. Whether a buzz carries that far was not measured. On 29 August the
vessel came about equally close to both whales in all three sessions. That
fits two whales in the same area and does not prove it. Two tags running
at once do not make two whales companions. The plan misread this variable
and the [decision log](../../experiments/buzz-copy-plan.md#decision-log)
keeps the first, mislabeled output beside the correction.

## After scoring: two whales diving in step

Everything in this section was added after the first score and is
**exploratory**.

The two positive dates in 2019 are the two on which the whales' depths
rose and fell together.

| Date | Pair | Baseline minutes | Depth correlation | Rotation p |
| --- | --- | ---: | ---: | ---: |
| 2019-08-29 | sw19_241a, b | 994 | +0.504 | .001 |
| 2019-09-16 | sw19_259a, b | 241 | +0.740 | .020 |
| 2019-09-12 | sw19_254a, 255b | 399 | −0.679 | .019 |
| Eight other pairs | | 271–799 | −0.383 to +0.060 | ≥ .36 |

On 29 August the two whales' dives were the same length, a median of 39
minutes each, with 51 and 48 minutes from one dive start to the next.
Measured from each of the first whale's 24 dive starts to the second
whale's nearest start, the gaps ran +3, +14, −12, −60, 0, −3, +13, +11,
−7, −10, −6, −6, 0, −14, −7, −14, −16, −7, −13, −18, +19, +11, +10 and
−51 minutes. For twelve dives in a row the second whale started between 0
and 18 minutes ahead, so the two were at depth together for most of each
dive. On 16 September four dives began +3, +1, −4 and −9 minutes apart.
On 12 September one pair stayed about half a cycle apart for seven dives,
19 to 27 minutes, and its score was −0.0856 in one direction.

Two whales that are at feeding depth at the same times will buzz in the
same minutes whether or not either hears the other. Three checks agree
with that reading.

- **Split.** The date that passes the in-step test at p ≤ .01 scores
  +0.0921 (p = .0015). The other six together score +0.0102 (p = .18).
  For those six a planted 5% copy rate was detected in 98.8% of draws and
  the grid bound of the same planted model is 5%.
- **A's depth.** Add A's depth at the cue minute to the comparison: near
  the surface, or one of three bands of its own dive depths. On 29 August
  the score falls from +0.0921 to +0.0195 (p = .23). Once we know A is at
  depth, knowing that it buzzed adds nothing there. Pooled, the score is
  +0.0239 (p = .019) against +0.0266 for the same pairs without it. On
  16 September it falls from +0.2101 to +0.1365 on 479 minute pairs from
  five hours, where rotation alone has an SD of 0.074.
- **Width.** On 29 August the score stays between +0.047 and +0.102 for
  every cue offset from five minutes after B's minute to nine minutes
  before it. That is the width of a dive, not of a reply. On both
  positive dates the time-reversed score equals the forward one, +0.0962
  against +0.0921 and +0.2012 against +0.2101. With two tags per date
  those are the same minute pairs with the roles swapped, so the equality
  adds nothing. The [recipient-fixed values](#what-the-backward-comparison-can-show)
  for those four whales show no consistent lead.

The overlapping minute is no higher than its neighbors on either date
(+0.083 and +0.076). A buzz from one whale wrongly credited to the other's
tag would show up there first.

## Counterexamples

- After A buzzed, B did not buzz in 2,144 of 3,025 minutes.
- Four dates scored below zero. The largest was −0.0192 on 2 September
  2019, when the whales were more than 22 km apart as the vessel passed
  one of them.
- Within 12 September 2019 the nine ordered pairs ran from −0.0867 to
  +0.0594. A trio does not behave as one unit.
- In 2005 the six ordered pairs ran from −0.0479 to +0.0872 on 11 to 13
  hours each.

## What this does not show

- No new encounter. Every date was scored for related forecasts before.
  This is a reanalysis with one estimator, a measured ceiling and floor
  and a planted control.
- The pooled forward and reversed scores are close to one measurement.
  A shared situation, two whales copying each other and one whale
  copying the other all make them equal. The recipient-fixed check is
  post hoc, would miss one-way copying below about 10% of minutes and
  cannot see mutual copying. The depth check on the main date favors the
  shared dive rhythm and is post hoc as well.
- One row per minute. A response inside the same minute cannot be a
  forecast here. The raw same-minute link between separate whales was
  +0.039, against +0.73 to +1.00 for one animal.
- 7.5% is a grid value for one planted model: every recipient's buzz in
  a minute equals every caller's buzz in its last finished minute at one
  rate. It is not a cap on copying. With one leader per date the grid
  bound is 15%. Neither bounds slower following, such as starting a dive
  after another whale does.
- Hearing was not measured. Distance is known only as a lower bound at a
  few moments on three pairs during sonar approaches. The 2005 and 2017
  file holds positions for one whale of each 2017 pair and none for 2005,
  so it cannot give the distance between paired whales.
- Buzz marks are the source teams' judgments from sound on the wearer's
  tag.
- The source teams presume these whales were adult males on a
  high-latitude feeding ground. Nothing here concerns codas or family
  units.
- The in-step account is post hoc, rests on two dates and uses coarse
  depth bands.

## What to try next

1. **Distance on both whales.** The 2017 file already holds minute
   positions for one whale of each pair. With positions for both, repeat
   this score by distance band. A cue should fade with distance. A shared
   prey layer need not.
2. **The dive, not the minute.** On new pairs that dive in step, forecast
   B's next dive start from A's last one and compare with B's own time at
   the surface. Two in-step dates are too few to try it here without
   choosing the rule on the answer.
3. Keep the planted control and the same-animal reference with any later
   null on these tags, so that a "failed here" comes with the size of
   effect it excludes.
4. **Hold the recipient fixed.** Compare a cue with its future
   counterpart on the same recipient minutes and report each direction
   of a pair separately, as [T-368](buzz-direction.md) does. Pooled over
   both roles, the comparison says nothing about who leads.
