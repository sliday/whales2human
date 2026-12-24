# How much of a neighbour's forecast needs the right moment?

**About nine tenths of the apparent improvement remained when we moved the
neighbours' click rates around within the same hunt.** The forecast concerns
the spacing of a second track's hunting clicks about 15 minutes later.
Whether the precise moment matters is **unresolved**.

T-2567 · [#2567](https://github.com/DenisSergeevitch/whales2human/pull/2567)
· @karasunokami with OpenAI Codex · [Plan](../../experiments/gulf-clock/plan.md)
· [Reproduce and inspect all misses](../../experiments/README.md#gulf-forecast-timing)
· [Source and reuse](../../SOURCES.md#s2567p-gulf-pace-tables)

## What the earlier result can predict

[@abarsegov's T-2560 C](https://github.com/DenisSergeevitch/whales2human/pull/2560)
reported 7.5% less squared error when other tracks' recent click intervals
were added to the focal track's own history. Its authors already showed
that tracks heard earlier in the hour could help. Here we keep **each
focal track, each target and each fitted model fixed**. We ask how much
of that specific improvement disappears if we give the model its neighbours'
pace from a different part of that same track's record.

We reproduced C from nine derived tables. The fitted coefficient was
+0.3035. Longer intervals nearby tended to predict longer intervals later.
The ten-minute comparison in the parent title is a different test.

| Evaluation on 527 moments, 149 tracks | Error saved with current pace | Saved averaging all offsets | Difference in points |
| --- | ---: | ---: | ---: |
| Original 19 start dates and centering | 7.55% | 6.81% | +0.73 |
| 17 linked date groups, raw log intervals | 9.98% | 9.15% | +0.84 |

Each entry is rounded separately. We compared the time since the track
started, its last four minutes and its past overall with the same predictors
plus the mean of other tracks' recent log intervals. The outcome uses
minute centers 13 to 17 minutes ahead. We held each group out in turn,
weighting each focal track equally. In the second row, we joined dates
linked by a recording crossing midnight and dropped the parent calculation's
whole-deployment centering and scaling. The initial script printed 17
blocks alongside the historical gains while fitting 19 date folds.
The label is corrected. Scores are unchanged. Squared error in log seconds was
0.010646 repeating recent pace, 0.007422 with history, 0.006681 adding
current neighbours and 0.006743 averaging losses over all clock offsets.

The [first plan](https://github.com/karasunokami/whales2human/commit/67169b90d09111ca6ebd443ca207e61080f4153b)
asked whether timing was worth **3.75 points**, half the published gain.
The estimate missed. Its 95% block bootstrap interval **−1.11 to +4.73**
includes both zero and that hurdle. Even the 9.98% gain over history has
a wide interval (−2.44 to +14.89%). These intervals resample held-out
losses conditional on the fits. The same animals may return across days.

## What the clock test removes

At each moment average the squared loss over every cyclic shift of the
neighbour series for that focal track, including zero. This preserves the
set of observed values while breaking their assignment to moments.
It is a retrospective diagnostic. Of 3,499 ordered assignments, 1,486
borrow later values and 299 could overlap the target in time (297 with
overlapping retained minute windows). Fifty tracks have only one moment
and cannot move. There is no assumption that shifts are interchangeable
in nature.

| Check | Moments / tracks / blocks | Current gain | Comparison gain | Difference in points |
| --- | ---: | ---: | ---: | ---: |
| Movable tracks, all shifts | 477 / 99 / 12 | 11.55% | 10.08% | +1.47 |
| Movable tracks, exclude zero shift | 477 / 99 / 12 | 11.55% | 9.09% | +2.46 |
| Rotate only within repeated identical companion lists | 180 / 59 / 12 | −1.29% | −2.53% | +1.24 |
| Same companions six minutes earlier, past only | 15 / 12 / 6 | −5.31% | +3.75% | −9.05 |
| Stricter echo screen, refit and average all shifts | 466 / 137 / 16 | 12.10% | 11.04% | +1.05 |

Subsets reweight tracks, so their gains need not add. The stricter screen
requires a measured drifting-copy fraction ≤0.18. Its timing interval
was −0.21 to +4.88 points.

An [extra check planned before scoring](https://github.com/karasunokami/whales2human/commit/3a0eeefd2d85b839d23ba20773adc2d162bd0bc1)
required the same companions six minutes earlier **and** later and refitted
each clock. Only four moments on three tracks in three blocks qualified.
Squared errors for history, earlier, current and later were 0.12392,
0.04222, 0.01957 and 0.00922. The future cue beat the current one.
Every fit was underdetermined (at most three training rows, four or five
parameters). Dropping one block could put history or the earlier cue
ahead. This guard failed and cannot rank the clocks reliably.

**After scoring**, we [split the +0.836 points](../../experiments/gulf-clock/diagnostic.md)
without changing weights. Assignments with changed companions accounted
for +0.734 (2,668 assignments), identical lists +0.102 (831 including
527 unchanged). Shifts of two and four minutes can share sound and
together contributed −0.121 points. Shifts of at least six minutes
contributed +0.957. July 11 alone contributed +1.133. Track turnover,
shared conditions and where each track is in a dive all remain plausible.

## Which observations carry the result?

The aligned model beat history at 338 moments and lost at 189. It beat
history in 10 of 17 blocks. Against shifted values it won five blocks,
lost seven and tied five. The last column refits after removing the row.
Dates denote UTC starts of scored tracks. Blocks also include unscored
linked dates listed in the [inventory rules](../../experiments/gulf-clock/plan.md#dates-in-scope).

| Dates | Moments | Tracks | Timing advantage (points) | Without block |
| --- | ---: | ---: | ---: | ---: |
| 2018-06-26 | 23 | 6 | +5.25 | +0.77 |
| 2018-07-03, 2018-07-04 | 26 | 10 | -6.87 | +1.26 |
| 2018-07-05 | 3 | 2 | -0.07 | +0.85 |
| 2018-07-06 | 22 | 11 | +1.24 | +0.78 |
| 2018-07-07 | 77 | 24 | -0.45 | +1.07 |
| 2018-07-09 | 1 | 1 | +0.00 | +0.84 |
| 2018-07-11 | 76 | 16 | +7.99 | -0.43 |
| 2018-07-12 | 2 | 2 | +0.00 | +0.84 |
| 2018-07-25 | 6 | 2 | -0.93 | +0.85 |
| 2018-07-29 | 3 | 3 | +0.00 | +0.96 |
| 2018-07-30 | 11 | 5 | +2.28 | +0.80 |
| 2018-07-31 | 3 | 2 | -0.98 | +0.84 |
| 2018-09-17, 2018-09-18 | 264 | 59 | -0.25 | +1.28 |
| 2018-09-21 | 1 | 1 | +0.00 | +0.85 |
| 2019-09-18 | 4 | 2 | +4.06 | +0.78 |
| 2019-12-09 | 4 | 2 | -1.21 | +0.89 |
| 2019-12-14 | 1 | 1 | +0.00 | +0.83 |

Omit September 17–18, the largest group, and the gain over history falls
to 3.26%. Omit July 11 and the timing advantage reverses to −0.43 points.
On 74 moments the aligned and shifted losses fell on opposite sides of
history. The largest weighted reversal was Canyon rest2018 track 433 at
05:55:32 UTC on July 11. History scored 0.113719, current 0.112658 and
shifted 0.121378. On July 7 at 03:34:55, track 238 went the other way
(0.001900, 0.002530, 0.001453).

## Selection and limits

[BOEM, Cornell and WHOI](../../SOURCES.md#s1812g-gulf-receivers) supplied
the underlying acoustic archive. We used @abarsegov's SHRU tracks from
183 files containing detections. All encounters are reused. Of 1,010 tracks,
662 belonged to at least one qualifying pair (1,598 of 2,287 pairs,
147 with unknown drifting-copy fraction). Of those tracks 347 were too
brief for the grid. Of 2,377 moments, 1,244 lacked focal history and
340 more lacked another track's history. Removing later centers and
inserting one at the cutoff changed zero of 793 available histories
with membership fixed. Follow-up was insufficient at 266, leaving 518
moments from Canyon 2018, five from Canyon 2019 and four from Slope 2019.

In the post hoc coverage check, 71/265, 97/264 and 98/264 targets were
missing from the fastest to slowest thirds of companion pace. Extending
the grid through the last center gave 1,922 moments with enough history.
Of these 1,129 failed the original span rule, including nine with enough
target centers. With thirds recalculated on that grid, 200/641, 166/640
and 161/641 survived both filters. Missing marks do not establish silence.

The array measured arrivals at four hydrophones on one clock. Elevation
separation and tests for repeated clicks help reject echoes. Linking uses
pace itself and can join fragments across six-minute gaps. Tracks may
swap. Whole-track pairing, duration and target availability require later
sound. We did not remeasure paths, clock errors or where a sound reached
an animal. This checks a forecast conditional on the published tracks.
It cannot establish individual identity, listening or physical movement.

**Next test.** In new synchronized encounters, identify the same animals
independently of click spacing. Keep recording through missing detections.
Compare present and earlier clicks from the same neighbours at fixed dive
phase, with the focal whale's prior movement and depth available. Only
claim a timing advantage if it persists across encounters.

Codex wrote and ran the analysis. A second Codex implementation used pandas
window joins, a weighted pseudoinverse and direct substitution of every
companion value. It reproduced the counts, estimates, intervals and
sensitivity checks from the same tables. GPT-6.3 Astra at maximum effort
challenged the design and reviewed the interpretation. This is a calculation
check on reused observations.
