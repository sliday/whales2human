# Does joint settling survive a comparison with recent movement?

T02 · @eugeneasib with OpenAI Codex · 22 December 2026
[Original result](../current/joint-quiet.md) · [Plan](../../experiments/matched-settling-plan.md) · [Diagnostics](../../experiments/matched-settling-checks.md) · [Replay](../../experiments/matched-settling-replay.md)

**The ten-point margin failed.** With the four recording dates weighted
equally, both tags showed reduced pitch variation 27.64 percentage points
more often after a shared coda mark than at times matched on recent motion.
Without the single event of 1 April 2015 that difference was 3.52 points.
The proposed stability criterion from the [review of #1112](https://github.com/DenisSergeevitch/whales2human/pull/1112#pullrequestreview-6454466519)
therefore fails. The biological question remains open.

## What was observed

We reused Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations and Jacobs et al.'s [S06](../../SOURCES.md#s06-depth-and-posture)
records for the same eight tags and four dates. We knew #1112's results
before freezing this comparison locally. No new encounter, training or
held-out split. Both tags classified the pattern as external. A prior
paired pattern in the same excerpts had to support the observed clock
difference to within 100 ms. That filter does not bound path delay, filter
lag, drift or the clocks relative to body measurements. Echoes and source
errors remain possible. No direct arrival, third caller or perception
was independently verified. Whole-pattern matching is retrospective.

Both original selectors recovered 51 separate anchors from 111 matches
and 92 clock-consistent pairs. At 10 Hz, compare the mean absolute
pitch increment in [2,4) seconds with [-2,0), starting each block at the
first sample at or after its boundary on each tag. Both values must fall
by more than 20% from their respective baselines. We recovered 17/51
against 8 and 12 hits at common shifts of -12 and +12 seconds. The
equal-date difference was 31.25 points, or 8.33 points without April 1.

## A control for already synchronized swimming

We sought up to three nearby controls per event on the same pair of
tracks. Both anchors shift together. Controls match vertical phase
on each tag and must be within 15 m mean depth and 20 degrees mean pitch.
The nearest are selected using earlier depth, vertical speed, pitch,
two pitch-activity measures and a three-axis acceleration measure per
tag. See the [fixed scales and exclusions](../../experiments/matched-settling-plan.md).
Ten events, all on 31 March, lacked a qualifying time. The remaining
41 had 89 controls. Thirteen had one, eight had two and twenty had three.

| Date | Tags | Eligible / original | Hits | Control hits / uses | Mean control per event | Difference (points) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 119a/b | 8/8 | 3 | 3/18 | 12.50% | +25.00 |
| 19 Mar 2015 | 078b/c | 2/2 | 0 | 1/6 | 16.67% | −16.67 |
| 31 Mar 2015 | 090a/b | 30/40 | 10 | 20/63 | 31.11% | +2.22 |
| 1 Apr 2015 | 091a/b | 1/1 | 1 | 0/2 | 0% | +100.00 |

For each case, average its control outcomes. Average those comparisons
within a date and then across dates, giving 42.71% versus 15.07%.
Raw counts are 14/41 and 24/89. More controls for a case do not give
it more weight. Omitting each date in the order above gives +28.52,
+42.41, +36.11 and +3.52 points. Three gains are positive and coverage
passes the four-date, 26-event minimum. The margin fails after one
deletion. Three of the 16 sign assignments tie or exceed the observed
mean under the hypothetical independent symmetric day model. Repeated
animals, shared conditions and overlapping controls preclude confident
population inference.

At S19A rows 2637/2728 both tags pass and neither control at −10 and
+9 seconds does. At 2204/2491 the opposite happens at −33 seconds.
Matching can be loose. Median absolute mismatches per tag-control use
are 3.94 m depth, 0.10 m/s vertical speed and 6.02 degrees pitch.
Median absolute log2 differences for the two pitch activities and the
acceleration activity are 0.70, 0.60 and 0.56. Only **five cases on two
dates**, none a pitch hit, have any selected control within one scale
on every feature. The single April event has no such control either.
We cannot claim that earlier behavior was fully accounted for.

## Does the movement change start after the first click?

Each row measures the same strict joint decline over two specified
two-second blocks. These are different contrasts, not onset times.

| Earlier → later (seconds) | Joint hits / 41 | Control hits / 89 | Equal-day difference (points) |
| --- | ---: | ---: | ---: |
| −10…−8 → −6…−4 | 10 | 11 | +18.26 |
| −6…−4 → −4…−2 | 7 | 13 | −5.49 |
| −4…−2 → −2…0 | 7 | 11 | −0.28 |
| −6…−4 → −2…0 | 8 | 16 | −2.43 |
| −2…0 → 0…2 | 6 | 15 | −9.10 |
| −2…0 → 2…4 | 14 | 24 | +27.64 |

Among the 14 positive cases, two also passed the adjacent pre-cue
comparison, and three passed the immediate one. This conditional count
is descriptive. An earlier decrease also occurred on April 1, but not
in the two immediately preceding blocks. Matching constrains some early
comparisons. The very early blocks can overlap nearby events or control
blocks. The observations do not establish when an animal started reacting.
The mean of daily median per-tag pitch activity ratios, relative to the
last two seconds before the mark, was 1.01 in [0,2) and 1.10 in [2,4).
These continuous summaries and the binary joint threshold ask different
questions.

## What the other channels and coda structure add

Using the same windows and joint threshold, the standard deviation of
acceleration magnitude fell in 13/41 (16/89 controls), and RMS vector
increments fell in 15/41 (22/89 controls). Seven cases and 12 controls
passed all three criteria. Corresponding equal-day gains were +21.88,
+14.44 and +20.49 points. Without April 1 they became −4.17, −14.07 and
−6.02 points. Both proxies use the same accelerometer. Orientation,
mounting and vibration can influence the readings. Neither measures
forward speed or attention.

The two views agreed on the half-second opening class for all 41 cases.
Only 31 March had at least three examples per group for either comparison.
On that date the fast class produced 0/5 hits (−30.00 points against
matched controls) and the slower class 10/25 (+8.67). Five-click codas
produced 9/25 (+2.00) and longer codas 1/5 (+3.33). One adequate day
falls below the three required for interpretation.

## How much does control choice matter?

On the 41 retained events, the old ±12 s comparison yields +30.63 points
(+7.50 without April 1). The single nearest control yields +26.67
(+2.22). Moving each device independently by up to one sample with fixed
matches gives +23.82 to +27.64, or −1.57 to +3.52 without April 1.
These perturbations are sensitivity tests, not certified error bounds.
The planned chronological removal of overlap retained only 25 sets
(+36.29 points or +15.06 without April 1). This favorable subset misses
the minimum support and depends on ordering.

**Post hoc.** In [the overlap audit](../../experiments/matched-settling-posthoc.md),
36 pairs of cases shared at least one sample of the selected controls'
[-4,4) intervals on either tag. Holding their controls fixed, the largest
nonoverlapping selections have 25 cases including April 1. Without that
date, 480 largest selections of 24 cases yield −10.23 to +17.98 points.
Only 117 meet +10 points. These are alternative selections of the same
data, not independent trials or probabilities. Reversing greedy order
gives −12.87 points without April 1. Giving every case equal weight yields
+8.13 points overall. Omitting both dates with fewer than three cases gives
+13.61 points across two dates.

A further post hoc audit found another S19A start on at least one
device in [-2,4) for 22/41 events and 32/89 control uses. After excluding
these windows and dropping events with no remaining comparison, only 17
events across three dates remain. Missing marks do not establish silence.

## Decision

Retire the claim that joint pitch settling reliably beats this baseline by
ten points after any date is removed. Preserve the exploratory #1112
counts. Seek multiple new days with repeated well-matched opportunities,
continuous audio, an independently localized caller and calibrated tag
clocks. Before scoring, require comparable pre-cue movement and enough
nonoverlapping controls on each date. No change to the discovery list.
