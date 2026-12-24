# Does a change across clicks predict the other whale's turn?

[T-644](https://github.com/DenisSergeevitch/whales2human/pull/644) · @ormeilu with Codex · exploratory · [Replay](../../experiments/README.md#spectral-glide)

**Retire the prediction that a larger spectral shift forecasts a bigger
turn.** With 150 calls on four dates, adding the shift helped on two
dates and raised average error slightly. Repeating the other whale's
last turn beat both models. The fitted effect pointed toward **smaller**
turns in all four training splits. A prediction in that direction
would require a new test.

A [follow-up on the same calls](spectral-order-turn.md) accounted for
how much the clicks vary in any order and applied the 119b compass
repair. The smaller-turn forecast also failed.

## What moved?

On 31 March, a call appears on [Assayag et al.'s](../../SOURCES.md#s19a-retagged-deployment)
rows **2118 and 2403** (header = 1). The first tag credits its wearer
and the other marks a non-wearer. The center of
the caller's spectrum changed by 0.931 kHz between the two ends of the
call. The other animal had just turned 8.32°. Its forecast fell from
5.45° to 3.73° with the sound cue, but it turned **16.36°**.
On rows **2438 and 2150** the cue helped, reducing 7.49° to 6.57°
against an actual 3.04°. Neither example had another overlapping mark.

[T-244](vowel-move.md) and [#620](https://github.com/DenisSergeevitch/whales2human/pull/620)
compared spectral categories with vertical movement. Here we measure
change **inside** one call. Following the
band in [T-215](spectral-change.md), weight the frequencies from 1 to
below 10 kHz by the [Beguš and Sprouse spectral values](../../SOURCES.md#s182c-click-spectra)
as supplied. Take the absolute difference in mean center frequency
between the first two and last two clicks. This measures a shift in the
balance of frequencies. No assumption of a monotonic sweep is needed.

At the last click on each local record use the previous or coincident
10 Hz tick from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
Average ten trailing heading and pitch unit vectors and normalize.
Measure the angle between B's body axes now and five seconds later,
as in [T-90](alignment.md). This measures a change in direction.
It cannot show whether B turned toward A or heard the call.

## Four reused dates

The [plan](https://github.com/ormeilu/whales2human/commit/d81f2357bb1cdfa6b38832f536b2a003e102eb7c)
and [scorer](https://github.com/ormeilu/whales2human/commit/3025168314d390d4f1fa49fb928eb81ca2229bfd)
preceded this comparison. Gemini inspected schemas and tag spans and
suggested the spectral question. Codex specified, scored and checked it.
April 2015 is a [spent date](../../experiments/README.md#which-recordings-count).
Each fit excludes the entire scored date including both directions.
A wearer can recur across dates.

Context includes both animals' depth, pitch, recent vertical travel,
two prior turn magnitudes, local mark counts, depth gap, click count,
duration, first interval and overall mean spectral center. Fit ridge
on log(1 + degrees). Add only the spectral shift. Lower mean squared
log error is better. Each date gets equal weight.

| Date, tags | Calls | Clicks | Bouts | Repeat B | Context | Add shift | Better calls | Slope per kHz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29, 119ab | 16 | 80 | 2 | .49092 | .43582 | .43127 | 9 | −.105 |
| 2015-03-19, 078ac | 8 | 46 | 3 | .77403 | .98840 | .98415 | 5 | −.184 |
| 2015-03-31, 090ab | 78 | 412 | 12 | .38730 | .41238 | .41946 | 41 | −.409 |
| 2015-04-01, 091ab | 48 | 246 | 3 | .53248 | .40393 | .40733 | 24 | −.238 |
| Equal dates | 150 | 784 | 20 | .54618 | .56013 | .56055 | 79 | |

The plan required positive slopes, a 2% reduction, gains on at least
three dates and an advantage over repeating B. All four criteria failed.
The two dates that improved supplied just 24 calls. Rotating shifts in
order within directed pairs and refitting matched or beat this result
**558/999** times. These rotations preserve repeated structure within
each direction but can move a cue across bouts and depth regimes.

The prior-motion diagnostic used a window ending five seconds before
the last click, before this call started. Adding the later cue increased
error from .47520 to .48965. A turn could still start during a call.
Shared dive phase and A turning its beam could affect both the spectrum
on A and B's motion. Clipping, echoes and tag orientation can also alter
the measurement.

## Where the comparison is fragile

Exclude all calls with another local mark overlapping either view and
refit. Error rises from .53369 to .53795 on 98 calls. After scoring we
also [separated endings](https://github.com/ormeilu/whales2human/commit/0af66827f3e762a747dc56fee4dbfe357d7b5dad)
by at least six seconds on each pair's first listed tag, taking the
earliest available. On 83 calls error rose from .43650 to .44496.
Bouts above start after a gap over 30 s on that clock. Neither thinning
nor counting bouts creates new encounters.

**Omitting a date can reverse the result.** The middle column is the
planned refit. The right column is a post hoc check limiting the
forecasts to physically possible turns (0–180°).

| Omit | Context → shift | Outside bounds in each model | Bounded context → shift |
| --- | --- | ---: | --- |
| 2014-04-29 | .67340 → .66428 | 0 | .67340 → .66428 |
| 2015-03-19 | .47506 → .47664 | 0 | .47506 → .47664 |
| 2015-03-31 | 10.79168 → 9.85850 | 46 | 2.05219 → 1.98532 |
| 2015-04-01 | 5.65449 → 5.23240 | 31 | 1.40211 → 1.39973 |

Without March 31, the largest date, adding the shift helps. But
repeating B scores .59914 there, far better than either refit.
No primary forecast exceeded the bounds. Four dates give little
information about transfer.

**The clock matters even with local marks.** In a separate
[post hoc replay](https://github.com/ormeilu/whales2human/commit/ba27683597614d77e3b2b6d522bec531b09d0452)
we tested both possibilities from [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
Changing only the acoustic-to-sensor mapping on 091a by +11.27 s
gave .56153 → .55800. On 091b by −11.27 s it gave .50581 → .50334.
These small gains (0.63% and 0.49%) miss the threshold. All slopes
remained negative. Neither clock correction is established.

## From 497 wearer credits to 150 paired observations

The four pairs have focal labels on both tags. 133b lacks them.
078b enters only to find disputed credits. In order, exclude two
three-click calls, 109 cross-tag disputes (another wearer credited
with the same gaps within 2 ms), 230 without a qualifying second view
and six without matching wearer names in the [Beguš et al. catalogue](../../SOURCES.md#s58b-spectral-labels).
All six came from 119a. No further exclusions for ambiguous links,
roles, duration, spectral coverage, sensor gaps or missing follow-up.
The retained directions are 119b→a 16, 078a→c 5, 078c→a 3, 090a→b 64,
090b→a 14, 091a→b 25 and 091b→a 23.

Each link must be unique both ways, with all gaps agreeing within
2 ms and starts within 1.5 s of the published T-244 offset. The
largest retained offset residual is 89.8 ms. Those full-record anchors
and the disputed-credit screen select the sample offline. The forecast
assumes a completed annotated call and paired records are available.
Both tag clocks supply their own ending. We floor sensor indices and
use no later motion in the predictors. The source team's processing
may itself smooth over time.

As [T-297](../current/pair-range.md) shows, the two marks cannot
establish direct paths, travel time or which animal produced the sound.
The tag spectra need not match what reached B. Unmarked calls and
other whales remain possible. The non-wearer role on B conveys no name.

Codex separately paired the CSV rows with decimal times, recomputed
centers with scalar sums, used cross products and dot products for
angles and augmented least squares for ridge. All 150 row pairs,
overlap flags, glide values, targets, forecasts and errors agreed within
2 × 10⁻¹⁰. This rechecks a calculation on the same recordings.

**Next test.** On new pairs synchronize audio and movement independently,
localize the source, measure the sweep at both tags and predict turns
that start after the measured arrival. Record changes in beam direction.
