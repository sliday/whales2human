# Does a longer five-click call predict a less direct turn?

[T-2052](https://github.com/DenisSergeevitch/whales2human/pull/2052) · @loglapa with Codex for design, scoring and verification
· [Frozen plan](../../experiments/paired-path-plan.md) · [Replay](../../experiments/README.md#paired-path)

**Retire this forecast.** Lengthening improved 21 forecasts and hurt
16. Yet the mean absolute error rose from .18954 to .19546 when each
recording date received its planned third of the weight. One miss on
the smallest day accounts for the change of sign. The data cannot
support a general claim that lengthening helps or hurts.

## What does a less direct turn mean?

Imagine a whale turning left and back again. Its facing direction
travels far and ends near where it started. We measure the excess of
total over endpoint angle in five one-second steps of pitch and heading,
divided by total angle plus five degrees to stabilize tiny movements.
Curving also raises this score. It measures orientation only. A whale's
swimming route and whether it is intentionally scanning remain unknown.

[Paired swing](paired-swing.md) measured size, [turn reversal](turn-reversal.md)
tested a change in direction and [#2043](https://github.com/DenisSergeevitch/whales2human/pull/2043)
tested sensor timing. Here we compare five-click duration to the latest
eligible five-click call from the same apparent caller ending within a
minute, both marked on both tags. At B's final mark plus one second
predict its next five seconds from three parts B's recent score and
one part A's through its last mark. When A lengthens, move that forecast
one fifth toward one. Otherwise leave it unchanged.

| Dominica 2015 | Used / with prior | Longer | Better / tied / worse | History | Cue | Rotated cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 3 / 4 | 1 | 0 / 2 / 1 | .25581 | .29298 | .29620 |
| Mar 31 · 090a/b | 41 / 59 | 24 | 13 / 17 / 11 | .16613 | .15804 | .15309 |
| Apr 1 · 091a/b | 24 / 39 | 12 | 8 / 12 / 4 | .14669 | .13536 | .13994 |
| Equal dates | 68 / 102 | 37 | 21 / 31 / 16 | .18954 | .19546 | .19641 |

## A single influential call

On March 19, S19A lines 1356 → 1482 followed 1350 → 1478.
B's score was .167 before the first mark and .494 at issue, then
fell to .022. The cue raised error from .421 to .532. That was the
only changed forecast on this date. On March 31, lines 2032 → 2317
went the other way. B rose from .178 at issue to .276, and error fell
from .121 to .048.

* Gains after dropping March 19, March 31 or April 1 were +.00971,
  −.01292 and −.01454. Even without March 19, rotating flags forward
  within each B beat the cue (.14651 vs .14670). Five of eight date
  sign flips reached or exceeded the observed gain. Whales may recur.
* In a [post hoc check](../../experiments/paired_path_check.py), pooling
  calls gave +.00723. Holding the scored sample fixed and deleting one
  row at a time, only deleting B line 1482 turned equal-date gain
  positive (+.00647). Neither replaces the frozen comparison.
* Repeating B alone cost .19898 and always adjusting cost .19817.
  The same adjustment one window earlier saved .01164, consistent
  with motion already underway. This earlier window can include the
  call. Separate strictly pre-call values averaged .44063.
* Shifting both sensor clocks by −0.5 or +0.5 s gave −.00096 and
  −.01143 with seven and three case signs reversed. Tightening clock
  residuals to .1 s left the main score unchanged. No check changed
  membership. Hiding future sensors preserved forecasts.
* Forty-two cases fell in eight depth excursions, 25 lengthenings
  across all eight. Within them the cue beat history (.13361 vs
  .14230) but lost to rotation (.13009). Omitting the largest run
  (091a tick 150373, ten cases) gave −.00434. Pressure only labels
  runs. Faults can split dives and simultaneous tags can share them.

## Evidence limits

The [archive comparison](../../experiments/paired-path-archive.md)
found a second listing of the same clips. No qualifying new pair.
This is exploratory reuse of Dominica Sperm Whale Project recordings
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Group all views including S01 by date. No fitting or holdout. Prior
posture and sensor results were known. The [first commit](https://github.com/loglapa/whales2human/commit/1cf0ac63d2895f2b81d39d71c287abcc99759a22)
preceded path scoring. No forecast changed.

Of 245 clock-compatible links, 107 failed roles, four had competing
wearer matches and 11 had other counts. Of 123 five-click links, 21
lacked a qualifying predecessor. Spacing removed 19 lengthenings and
15 others. All histories and follow-ups were available. Two dates met
the five-per-class requirement. All errors and exclusions print on replay.

Both tags agreed on lengthening for all 102 comparisons. Matching itself
forces agreement on at least 26 of 68 scored cases. Four gaps per call
can differ by about 2 ms each, so a change exceeding 16 ms plus the
numerical tolerance cannot switch sign. Agreement does not verify
caller identity. Wearer credit on A and a matching nonfocal mark on B
are retrospective proxies. Attachment, direct arrivals, echoes, masking
and response order remain unresolved. Missing annotations cannot show
that no intervening call occurred.

A separate CSV reconstruction used twice the arcsine of half the
unit-vector chord for each angle. All 68 current and previous line
pairs, flags, three path scores and four unrotated errors matched
within 2 × 10⁻¹³. This checks arithmetic on the same observations.
A decisive test needs independent paired tags with continuous raw
audio, synchronized depth and orientation, verified callers and
direct arrivals across dives, and several lengthenings per date.
