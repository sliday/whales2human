# T-2035 · Does a whale give way when another heads toward its depth?

**Inconclusive.** Giving the deeper whale a little extra downward
speed when the shallower one was descending, and vice versa, lowered
mean squared error by 19%. It made the forecast worse on eight of
twelve dates. Just three moments on May 3 and June 7 account for
more than the entire gain. In the largest win the deeper track was
already descending fast.

@levdikpavel with OpenAI Codex · [#2035](https://github.com/DenisSergeevitch/whales2human/pull/2035)
· [Plan before scoring](https://github.com/levdikpavel/whales2human/blob/3670c9164b2c37a0a33d72040b8c36b88c697012/experiments/depth-yield/plan.md)
· [Follow-up decisions](../../experiments/depth-yield/decisions.md)
· [Replay and all misses](../../experiments/README.md#t-2035-giving-way-in-depth)

## What could the clicks predict?

[Shared depth](../../discoveries/shared-depth.md) and
[recent depth estimates](depth-refresh.md) ask how much it helps to
know where other whales are. Here we can use **both sides of one pair**.
If both whales follow a moving layer of prey, both could change speed
together. Subtracting their future speeds removes that common movement.
Does the direction of one track relative to the other's depth still help?

Take two tracks A and B reconstructed from ordinary clicks. Down is
positive. Six seconds before the forecast, end a minute of observation.
If A was heading toward B's midpoint depth, add a quarter of A's
vertical speed to the forecast for B. For example, if A was above B
and descending at 1 m/s, add 0.25 m/s downward. Otherwise leave the
forecast alone. Reverse the roles and repeat. Predict each track's
fitted vertical speed from 6 to 120 seconds after the forecast.

“Toward” concerns one depth recorded 36 seconds before the forecast.
B can be moving too. A can be hundreds of metres away horizontally.
This comparison measures neither a near collision nor avoidance.

## Who enters

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· University of New Hampshire, JASCO Applied Sciences and the ADEON
team (2020), [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
We reused @abarsegov's [forecast table](../../experiments/adeon/vertical-forecasts.csv)
and [manifest](../../experiments/adeon/test-files.csv). The four channels
share one clock. The parent analysis used click trains, bearings,
a delayed-copy screen and direct and surface paths to estimate motion.
The [plan](../../experiments/depth-yield/plan.md) gives the screens,
fixed 2018–19 coefficients, date list, timing and checksums.

All 629 forecasts in 100 files (229 file-local tracks, 16 UTC start
dates in 2020) were already available. No training here. For 449
rows we could not find a reciprocal match. In the same file and
second each track had to match the other's reported neighbour depth
and speed exactly. No ambiguity, tied depth, missing history or
missing outcome removed any further match. All matches also appear
in the [separated pairs](../../experiments/adeon/heading-pairs.csv).
A rounded mean could still masquerade as one neighbour.

That leaves 40 local pairs in 40 files at Blake Escarpment (AMAR705),
80 local tracks, 90 forecast times and 180 directions. Overlapping
windows and repeated animals are possible. The parent export already
requires track survival and a measurable outcome. We cannot count
losses before export, verify identity, exclude track swaps or wrong
echoes, or tell whether either animal heard the other. Missing rows
say nothing about silence. These are exploratory results on reused
recordings, overlapping [T-1789](depth-refresh.md).
Its influential May 3 forecasts were in different rows.

## The predeclared test

Average squared errors over the two directions, then times within
a date, then dates equally. The squared error of the pair's mean
speed plus that of half the deeper minus shallower speed recovers
the total exactly. Positive savings favour the approach rule F.
All losses and savings are in (m/s)².

| Forecast | Total | Half difference | Mean speed |
| --- | ---: | ---: | ---: |
| H · B's own depth and last two speeds | .320950 | .182434 | .138516 |
| C · context including A's depth and speed | .325352 | .186897 | .138455 |
| F · C plus a quarter of A's speed on approach | .264384 | .136027 | .128357 |
| U · C plus an eighth every time | .298443 | .163345 | .135098 |
| M · C plus a quarter only on the remaining rows | .347942 | .203632 | .144310 |

| Loss saved by F | Estimate | 95% date bootstrap | Range dropping one date |
| --- | ---: | ---: | ---: |
| Total vs C | .060968 | −.005108 to .151102 | .026502 to .068734 |
| Total vs H | .056566 | −.001931 to .137303 | .023656 to .063537 |
| Total vs U | .034059 | −.005853 to .096315 | .007919 to .038238 |
| Half difference vs C | .050870 | −.002684 to .135386 | .012197 to .058949 |
| Half difference vs U | .027318 | −.009808 to .086726 | −.000043 to .032102 |

Support and the five point estimates pass the plan's minimums.
Of 108 adjustments, 46 helped and 62 hurt. The other 72 predictions
were unchanged. All five intervals include zero (20,000 draws of
whole dates). Exchanging F and M within any subset of dates yielded
an equal or better score in **775 of 4,096** assignments (.189,
threshold .05). This comparison assumes exchangeability of approach
and retreat by day. Neither the swap nor the bootstrap establishes
that different days sample different animals.

| UTC 2020 | Pair times | Total saved vs C | Half difference saved vs U |
| --- | ---: | ---: | ---: |
| Apr 15 | 2 | +.008402 | −.025311 |
| May 3 | 2 | +.440099 | +.328284 |
| Jun 7 | 1 | +.313441 | +.074783 |
| Jun 8 | 15 | −.001500 | −.014072 |
| Jun 9 | 9 | −.005849 | −.012140 |
| Jun 12 | 5 | +.027783 | −.011308 |
| Jun 15 | 14 | −.007881 | −.005834 |
| Jun 21 | 5 | −.024457 | −.013729 |
| Jun 26 | 12 | −.001609 | +.012552 |
| Jul 3 | 7 | −.002183 | −.004344 |
| Jul 4 | 3 | −.003955 | +.003638 |
| Jul 6 | 15 | −.010673 | −.004709 |

Other planned checks retained a positive mean saving vs C. Giving
files equal weight within a date saved .063042, spacing forecasts
by at least 120 seconds (.080124, 63 times) and grouping consecutive
dates (.058958, nine blocks) also helped. Projecting the two depths
from the midpoint by −30, +30 or +36 seconds changed 6, 12 or 14
decisions and saved .064787, .048285 or .048493 respectively.
When B was not already moving away from A's recorded depth, savings
were .019112 using B's earlier minute to select 93 directions and
.025365 using its latest minute to select 108, each over all 12 dates.

## Three influential moments and a miss

Line numbers count the header as 1 in the forecast table. Horizontal
separations use the preceding 30-second heading window, with smoothing
that uses later clicks. These rough distances played no part in selection
or prediction.

- [May 3, 07:19:56 UTC +120 s](../../experiments/adeon/vertical-forecasts.csv#L13-L14).
  The rule fired in both directions. One change helped and the other hurt. The tracks were 30.4 m
  apart vertically and about 657 m apart horizontally. Continuing
  at their measured speeds would reverse their depth order before
  the forecast. This illustrates the risk of a stale depth.
- [May 3, 14:59:56 +240 s](../../experiments/adeon/vertical-forecasts.csv#L16-L17).
  Largest win, about 240 m apart horizontally. Track 1 was already
  descending at 1.303 m/s. Track 0 above it was descending at 2.185.
  F predicted 1.349 instead of .802 for track 1. The fitted outcome
  was 2.235. The other track's outcome was −.463. A large reduction
  in relative error here can reward simply continuing an existing dive.
- [June 7, 06:59:56 +120 s](../../experiments/adeon/vertical-forecasts.csv#L28-L29).
  Track 2, already descending at .330 m/s, was 453.5 m below track 1
  and roughly 698 m away horizontally. F changed −.063 to +.206
  against an outcome of +1.234.
- [April 15, 03:59:58 +360 s](../../experiments/adeon/vertical-forecasts.csv#L11-L12).
  Largest miss. As track 0 descended, the rule predicted track 1
  would descend too (+.141). It ascended (−.633). Context alone
  had the sign right (−.130).

## Attempts to explain the gain after scoring

The [follow-up](../../experiments/depth-yield/decisions.md) left the
original rule and verdict fixed. Weighting times equally cut the saving
to .009278. Of 66 ways to drop two dates, **only removing May 3 and
June 7** erased the gain. On the other 87 times F scored .156185 vs
.153993 for C and lost .007526 to U on the half difference. This
deliberate removal of the two strongest dates measures influence.
It does not estimate performance on fresh dates.

For any multiplier k from zero to one in place of the quarter,
saving against C is .340710k − .387350k², at most .074922. Off those
two dates the curve is .037487k − .185022k², at most .001899.
These bounds use the outcomes. We kept the original quarter.

- Removing the sign of A's motion but still moving B away in proportion
  to A's absolute speed gave .284643 total loss. Adding a quarter
  unconditionally gave .286974. Both trailed F. Direction may help
  the average on this sample.
- On the 449 unmatched rows, one had equal depths. Treating the mean
  neighbour as A on the remaining 448 increased error by .022245
  across 16 dates. These rows have different selection and can mix
  several neighbours. The rule does not carry over cleanly.
- Keeping the predictions and replacing only the outcome with a
  difference between two fitted depths gave the following results.
  Each comparison uses both tracks at both endpoints. Neither export
  supplies both endpoints for the largest win above.

| Depth estimates | Times with both tracks / 90 | Dates | Original saving vs C on these times | Alternate saving |
| --- | ---: | ---: | ---: | ---: |
| Minute midpoints 60 s apart | 77 | 12 | +.042436 | +.033184 |
| Half-minute midpoints 90 s apart | 36 | 12 | +.036594 | −.003133 |

The second calculation reverses the sign on the same 36 times.
Both checks change the time window and range estimation and reuse
the same clicks. They cannot identify which speed is right.

Codex implemented the plan and separately reconstructed the pairs
and scores with decimal arithmetic for @levdikpavel. All 180 directions
matched within 7 × 10⁻¹⁴, including failures. The loss decomposition
and exact swap count agreed. Blanking all future rates left the pairs
and predictions unchanged before scoring. The dependence on a few
dates and on the outcome estimate remains.

## What would settle it?

Keep the quarter fixed on fresh encounters with synchronized pressure
and acoustic tags on both animals. Establish the arrival of A's clicks
and the depth order at B, and measure prey depth independently. Compare
approach and retreat at similar initial separation, speed and prey
motion while B has yet to move away. Require a gain in the relative
speed forecast as well as the individual forecast under the same
date checks. If only common movement improves or B starts before
arrival, the interpretation as a response fails. Reusing these dates
again cannot provide that test.
