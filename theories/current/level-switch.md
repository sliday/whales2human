# T-1875 · Does a tightening rhythm predict a depth reversal?

**Inconclusive.** On 2 March 2013 off Kaikōura, a forecast using the
other tag improved on prior movement and rhythm at the nominal clock
setting. One successful warning accounts for the improvement. Move the
assumed relative start one second earlier and that warning disappears.

@loglapa with Codex · [#1875](https://github.com/DenisSergeevitch/whales2human/pull/1875)
· [T01](dive-intention.md) · [Frozen plan](../../experiments/level-switch-plan.md)
· [Replay](../../experiments/README.md#kaikōura-reversals)

## One spent date

[Guerra and colleagues](../../SOURCES.md#s-pair-records-deployment-inventories)
document two different males. [Paired records](paired-records.md) reports
96 kHz acquisition and 50 Hz motion reduced to 5 Hz. We used only the
[Marques supplement's S429C table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
30,064 and 22,397 marks on pm13_061a and b. No fresh encounter, training
or holdout. [Broken clocks](../failed/broken-clocks.md) found no reliable
shared train here. Adding 2,700 seconds to b assumes both timers began
at attachment. Even the rounding sweep below cannot bound unknown origins,
drift, filtering delay or travel time. The table cannot distinguish competing
peaks, echoes, masking, clipping or one source on both tags. Neither attachment
at each mark nor the order of direct arrival and movement is verified.
Zero identified listener tests. Gaps say nothing about silence.

The [archive search](../../experiments/level-switch-archives.md) also
checked the Watkins tracking tapes and a 2025 NOAA deployment. No
available pair established continuous sound, synchronized depth and
verified arrivals across multiple dives. The Kaikōura date is new
to our series of tests and was already studied in this repository.

## What changed the prediction?

Every 30 seconds after two same-direction depth steps of at least 3 m
below or at 100 m, predict a reversal of at least 3 m over the next
30 seconds. The baseline uses slowing and the measured tag's own interval
change. Raise risk by 15 percentage points if the median of the other
stream's latest five intervals fell at least 10% from the preceding five.
The stale version looks two minutes further back. All versions use the
same ticks per offset. The probabilities were fixed without calibration.
A shared prey layer or changes in detection during turns could affect both
streams. The baseline cannot control for those conditions.

Nominal exclusions in order, then counts split by tightening / other.

| Measured tag | Ticks | Depth screen | Trend | Rhythm | Missing follow-up | Scored | Reversals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| a | 731 | 436 | 72 | 196 | 2 / 2 | 2 / 21 | 1 / 2 |
| b | 763 | 602 | 31 | 110 | 1 / 7 | 1 / 11 | 0 / 1 |

Follow-up failed for 3/6 tightening and 9/41 other forecasts. Selection
alone could distort the difference. Across 35 complete ticks, mean squared
error was 0.09179 baseline, 0.08771 fresh and 0.09629 stale. Fresh gain
for predicting braking already underway was −0.00450. At 25% risk the
fresh forecast caught 3/4 reversals versus 2/4 baseline with five versus
three false alarms. Both caught a9270 and b14850, missed a17550 and
falsely warned at a9690, a10560 and b18990 (local seconds). The extra
hit was a17910, extra false alarms a21660 and b18570.

| Measured run after gaps over 300 s | Complete | Tight | Gain omitting run |
| --- | ---: | ---: | ---: |
| a3 | 9 | 0 | +0.00548 |
| a4 | 7 | 0 | +0.00509 |
| a5 | 3 | 1 | −0.00328 |
| a6 | 4 | 1 | +0.00629 |
| b3 | 4 | 0 | +0.00460 |
| b4 | 8 | 1 | +0.00722 |

Gain was +0.00848 on a and −0.00438 on b. Only b4 had both classes
on b, short of two required runs. Runs can split a dive or span dives.
Deleting this date leaves no evidence.

## Try to break the result

| Added seconds | Complete | Changed membership vs nominal | Cue flips on shared ticks | Gain |
| ---: | ---: | ---: | ---: | ---: |
| 2640 | 46 | 53 | 2 | −0.00668 |
| 2699 | 35 | 4 | 2 | −0.00750 |
| 2700 | 35 | 0 | 0 | +0.00407 |
| 2701 | 36 | 3 | 3 | +0.00250 |
| 2760 | 34 | 49 | 2 | −0.00926 |

At 2699 the cue flips at a13560 and a17910. At 2701 it flips at
a12930, a13170 and b18570. Across 121 assumptions, 32–51 complete ticks,
gain −0.01654 to +0.01054, only 14 positive and nine beating both controls
and zero. Only 55 met run coverage and three met both criteria. These are
sensitivity counts on one encounter. No setting was selected. The frozen
coverage requirement fails and even nominal leave-one-run-out fails.

## Two checks added after scoring

The successful extra warning at a17910 survived as a complete forecast
with a tightening cue at only 16 of the 121 offsets. The two extra false
alarms survived at 29 (a21660) and 10 (b18570). These counts reflect
both changing coverage and changing cue classification.

If the 12 missing outcomes were observed, only the three with tightening
could change the total gain. Their baseline risks were 25%, 10% and 10%.
Assigning no reversals to these three gives a mean gain of −0.00128
over all 47 forecasts. Assigning three reversals gives +0.01787.
These are bounds, with no missing outcomes imputed in the main score.

Codex implemented the plan and checked that truncating both streams at
each nominal decision left features unchanged. A separate merged event
stream with rational arithmetic reproduced 35 scores, 12 missing and all
three loss sums. No threshold changes. To reopen, obtain independent
paired deployments with verified attachment, continuous synchronized depth
across multiple documented dives and raw audio to separate sources, bound
direct arrivals and check whether turns had already begun before receipt.
