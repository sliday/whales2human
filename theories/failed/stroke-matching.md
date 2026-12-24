# T-354 · Does a feeding buzz tell us when to follow a change in stroke rate?

**Retire the rule.** When a tagged whale began a rapid series of feeding
clicks, we used its change in tail strokes to adjust the forecast for
another whale. This helped in 405 minutes, hurt in 442 and left 70
marked cases tied. Mean squared error rose on three of four pairs.
The second whale’s own recent behavior gave the best overall forecast.

@robikgrin · [#354](https://github.com/DenisSergeevitch/whales2human/pull/354)
· [plan and decisions](../../experiments/stroke-matching-plan.md)
· [replay and independent check](../../experiments/README.md#t-354-stroke-matching).
A [follow-up](concurrent-stroke-change.md) tests whether simultaneous stroke-rate changes agree more than phase-matched changes from separate dives.

This follows [T-95](shared-foraging.md) and
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148).
A feeding attempt might involve slowing as well as speeding up. We ask
whether the second animal follows the **direction and size** of the
first one's change. These 2019 records overlap
[#170](https://github.com/DenisSergeevitch/whales2human/pull/170),
[#194](https://github.com/DenisSergeevitch/whales2human/pull/194) and
[#228](https://github.com/DenisSergeevitch/whales2human/pull/228).

## One prediction per recipient minute

[Wensveen et al. and the 3S crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
provide separately tagged wearers off Norway. The team assigned each
wearer's click trains by listening and inspecting spectrograms, using
amplitude and spacing to mark buzz starts. They detected strokes from
pitch cycles with tag-specific settings. Use their baseline analysis
mask, which can include post-exposure time. Exclude 248 and 250 per
[the double-deployment check](two-tags.md) and
[S164F](../../SOURCES.md#s164f-double-deployments). Use both directions
of the same four separate-wearer pairs as that check. The short 255d
record with a depth sensor failure is outside this set.

At the start of B's minute, forecast strokes over the next 60 seconds.
Take A's last minute ending at least 30 seconds earlier. The actual
delays were 35–85 seconds. Compare A's strokes in that minute with
its preceding three-minute average. If A began at least one buzz, add
one tenth of that difference to the forecast, floored at zero. A recorded
zero means no marked start. It permits ongoing clicks.

B alone uses four completed minutes of strokes and buzz flags plus
depth and recent vertical motion. Context adds A's corresponding
history through the cue minute, withholding its final buzz flag, plus
depth separation and time lag. Both whales must be at least 100 m deep
at the respective history endpoints. Fit ridge regression on the other
three pairs each time. Keep both directions and overnight data together.
No retrospective behavioral state enters the model.

Sequential exclusions count B minute rows. History includes mask and
measurement checks. Neither the target stroke count nor its availability
enters the predictors. No missing target counts remained after B screening.

| 2019 deployment starts | B rows | B history or mask | A coverage, history or mask | Too shallow | Eligible | A marked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 2660 | 620 | 84 | 1028 | 928 | 440 |
| Sep 1–2 · 244a/245a | 2848 | 528 | 1736 | 287 | 297 | 81 |
| Sep 12 · 255b/c | 1551 | 244 | 369 | 483 | 455 | 197 |
| Sep 16 · 259a/b | 1715 | 379 | 863 | 131 | 342 | 199 |

All four cleared the minimum of 30 marked and 30 unmarked minutes.
The archive gives presence, so 917 marked minutes cannot tell us the
total number of buzzes or clicks.

## Can timing explain the result?

Mean squared errors in squared strokes per minute. Lower is better.
Every column scores identical minutes. “Always” follows the same
change even when A has no marked buzz start.

| Pair | Repeat last B | B alone | Context | After buzz | Always |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | 6.07543 | 4.60998 | 4.76127 | 4.81577 | 4.89106 |
| 244/245 | 5.03367 | 4.00985 | 4.07328 | 4.08692 | 4.11762 |
| 255 | 4.30549 | 3.47332 | 3.43880 | 3.44289 | 3.38114 |
| 259 | 4.49708 | 3.17594 | 3.37435 | 3.37323 | 3.34557 |
| Equal pairs | 4.97792 | 3.81727 | 3.91193 | 3.92970 | 3.93385 |

On 259, the only pair with an improvement, following A every minute
worked better still. Across all pairs, **775 of 999** rotations of A's
buzz flags did at least as well as the actual timing. These shift flags
inside consecutive eligible runs in each direction while holding both
movement histories fixed. They preserve local frequency but can split
a buzz from A's own movement. They are a timing check, not independent
encounters.

- On marked minutes alone error rose from 3.56589 to 3.60901. On the
  other 1,105 minutes the two forecasts coincide by design.
- Even on 1,117 minutes where B's latest change did not already point
  the same way (including zeros), error rose from 3.84149 to 3.84360.
  This checks persistence at decision time. An earlier response during
  A's minute remains possible.
- Giving context the buzz flag as a separate predictor first gave
  3.91387, then 3.93167 with the matching adjustment.
- Omitting each pair in table order and refitting raised error by
  0.01590, 0.01425, 0.02245 and 0.02037. Overlapping histories and
  only four groups preclude treating minutes as independent trials.

## Two checks against giving up too soon

First, individual misses and successes are visible in the source.
On 245a row 6382 A rose by 8.33 strokes relative to its prior average.
B was already speeding up, yet on 244a row 5752 it made only two
strokes. The adjustment moved the forecast from 5.14 to 5.98.
Conversely on 259a row 16320 A slowed by 3.33 while B had sped up.
On 259b row 16622 B made three strokes. The forecast improved from
6.44 to 6.11. Row numbers count from one in the original table.

Second, could a smaller weight work? With x equal to A's change on
marked minutes and zero otherwise, let e be observed minus context.
Without flooring the update the gain at weight k is
`2k mean(xe) − k² mean(x²)`, using equal pair weights.
Mean xe by pair was −0.19118, −0.01264, +0.04293 and +0.07778.
The overall best nonnegative weight was **zero**.

In a [follow-up planned after scoring](../../experiments/stroke-matching-plan.md#after-primary-scoring),
we also minimized the squared loss between every pair of successive
weights where a prediction would cross zero. With the floor, zero
remained optimal for context and B alone. Adding the original tenth
to B alone gave 3.83539. Dropping just 241's scores without refitting
allowed a context gain of 0.00102 at weight 0.02828. Dropping any
other pair still gave zero optimal weight. This hindsight calculation
bounds only this family of adjustments.

Codex chose the question and wrote both calculations. A separate
implementation joined forward from A, used augmented least squares
and matched every row key, flag, change and both signed errors within
1e−9. Both read the same table. This is exploratory reuse.

A shared prey layer or dive phase could affect both whales. These
summaries cannot check echoes, competing clicks, exact clock drift,
range or whether a buzz reached B. On new synchronized pairs, measure
arrivals at B, confirm each source independently and compare stroke
changes starting before versus after arrival at similar dive phases.
