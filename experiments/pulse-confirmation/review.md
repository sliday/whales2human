# What changes under the reviewers' assumptions?

23 December 2026 · [T02 result](../../theories/failed/pulse-confirmation.md) ·
[Replay](../README.md#second-pulse-deadlines) · [Code](review.py)

**All checks below are post hoc.** We saw the scores in the
[review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1808#pullrequestreview-6472007258)
and [discussion by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1808#issuecomment-7979062360)
before recalculating. Keep the [original rule](plan.md) and its failure.
The [maintainer](https://github.com/DenisSergeevitch/whales2human/pull/1808#pullrequestreview-6470977194)
and @siriusfreak both caught the denominator error. There were 89 − 39
= **50** eligible mixtures on May 20 and 33 − 22 = 11 on May 23.
The 19 and 9 original confirmations, two losses and zero rescues stand.

## Do alarm frames contain B's own clicks?

Use the original [S04](../../SOURCES.md#s04-may-recordings) files and
detector. Place every marked B click in its 10 ms frame, rounding time
down, with no tolerance. At each tick with no listed A opening in
the band, take all candidate frames scoring ≥.01. For ready alarms
keep only candidates confirmed by the tick. Count a tick once if
every remaining candidate frame contains a B mark, requiring at least
one candidate. Separately, on **all** ready ticks, choose the highest
scoring ready candidate (first in a tie). Test whether the first
frame confirming that candidate contains a B mark.

| Test | May 20 | May 23 | Total |
| --- | ---: | ---: | ---: |
| All raw candidate frames contain B, no A opening listed | 153/231 | 147/447 | 300/678 |
| All ready candidate frames contain B, no A opening listed | 116/184 | 120/305 | 236/489 |
| Top candidate's confirming frame contains B, all ready ticks | 110/262 | 233/344 | 343/606 |

The first two proportions are both below half overall. The last
uses a different frame and denominator. A mark in a frame cannot
identify the peak that crossed threshold. A B click, an unlisted
A click or both could contribute. These counts do not establish the
cause of the 189 fewer alarms.

Sheet one, column four (`IPI [ms]`), all rows with `Focal` = 1,
gave 2.47–3.63 ms on sw140a (39 rows), 2.33–3.51 on sw140b (92)
and 2.37–3.41 on sw143a (97). The May 20 extrema are sw140b clip
25 line 41 and sw140a clip 15 line 16. We could not recover the
review's 2.46–3.44 range on this denominator. B is local to the tag.
A pools every nonwearer credit. Neither spacing nor timing resolves
identity.

## What changes on a log-odds scale?

Keep the original tick schedule, detector, training split, histories
and ridge penalties. Refit the downstream models with a separate
Newton solver (zero start, stop below 1e−8 maximum absolute gradient,
50 steps maximum). The two original probability gains per day agree
within 0.00003 nats per 1,000 ticks. Change only the added predictor
from the maximum probability p to log(p/(1−p)), clipping p first to
[1e−12, 1−1e−12]. Apply the same training-only standardization and
±10 cap as before. This changes the model even though the ranking
is preserved apart from ties.

Gains against history in nats per 1,000 ticks, with 95% file bootstrap
ranges in brackets. Last row subtracts the two logit gains within
each resample.

| Cue | May 20 | May 23 |
| --- | ---: | ---: |
| Raw probability | −.441 [−.861, +.008] | +.123 [+.043, +.207] |
| Confirmed probability | −.086 [−.297, +.092] | −.282 [−.720, +.125] |
| Raw logit | +2.650 [+1.046, +4.353] | +1.028 [+.314, +1.532] |
| Confirmed logit | +.107 [−.285, +.566] | −.174 [−.982, +.573] |
| Confirmed minus raw logit | −2.543 [−4.533, −.641] | −1.203 [−2.255, +.078] |

On each date resample all nine or eight test files with replacement
50,000 times, with the same draws across models. Use sorted filenames,
NumPy default_rng(1808) reset per date, equal multinomial probabilities,
sum tick gains and divide by resampled ticks. Take linear 2.5th and
97.5th percentiles. Fits stay fixed. These ranges differ slightly
from the review's bounds. They describe sensitivity to the mix of
files on two previously examined dates. Files can share activity
and May 20 pools two tags. Neither range for the planned confirmed
cue separates its gain from zero or reaches +1. There is no precise
estimate of transfer to new encounters.

No candidate at any score confirmed by the tick in 203 and 483 windows,
so the zero convention matters. With symmetric clipping at 1e−9 and
1e−6 instead, confirmed logit gains were +.258/−.038 and +.638/+.098.
Raw logit gains stayed +2.650/+1.028 to three decimals. The detector
can carry predictive information on this scale. Its source could
include details of B's earlier sound missing from the count history.
Confirmation still fell short of raw in all three comparisons.

Refitting **both stages** after excluding sw140b clip 25 gave confirmed
probability gains of +.038 and −1.071. This changes training for
May 23, unlike deleting the file from May 20's test scores alone.

## Waiting for a listed second click

Following @abarsegov, give the model a binary flag for any listed
A opening in the original band. In a separate fit require its own
second 10 ms frame to have closed by the tick. In a third fit also
require the two frame indices to differ by 6–45 inclusive. Use the
same clock and Newton fits as above. These labels are retrospective.

| Listed cue | May 20 | May 23 |
| --- | ---: | ---: |
| Opening | +3.004 | +.983 |
| Second mark available | +.554 | +.591 |
| Also require spacing | +.129 | +.159 |

Waiting removed 34 and 26 flags without a target and **12 and 3
with a target**. Only 1/12 and 2/3 could still qualify at the first
second-frame end strictly before B with the opening still in band.
This check concerns timing of the mark in the same row. The detector
can instead pick any qualifying transient. The 15 lost target flags
and the 12 late detector alarms with targets share **nine ticks**
(eight and one). They are different sets. We did not repeat the
discussion's phase sweep.
