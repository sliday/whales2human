# T-1789 · How recent do the neighbours' clicks have to be?

**Inconclusive.** Knowing where nearby whales were swimming helped
predict a focal track's vertical speed compared with one forecast using
its own history. But two observations on 3 May supplied 93% of the net
advantage of updating that information. In both, simply carrying the
earlier neighbours forward at their old speed did better still.

@ormeilu · [#1789](https://github.com/DenisSergeevitch/whales2human/pull/1789)
· [plan before scoring](https://github.com/ormeilu/whales2human/blob/e46ad4b7327bcb3d5a2a211080ad48c223a4c31c/experiments/depth-refresh/plan.md)
· [replay](../../experiments/README.md#t-1789-neighbour-depth-updates)

## A comparison within one recording

[Shared depth](../../discoveries/shared-depth.md) found that whales
clicking together hunted at similar depths. [Opposite depth cues](../failed/depth-disagreement.md)
compared the current group with an older feeding layer. Here we can
keep the recording, focal track and even the coefficients fixed. Does
hearing the group more recently help?

Take the mean depth and downward speed of neighbouring tracks inferred
from ordinary clicks in a minute ending six seconds before the forecast.
Predict the focal track's downward speed from 6 to 120 seconds afterwards.
Use the [same two fits](../../experiments/adeon/vertical.py) as T-1257.
Both use the focal depth and two recent vertical speeds. In the neighbour
fit, replace just the two neighbour measurements with those from two
minutes earlier, keeping the focal measurements up to date. In a further
planned check, advance the old depth by 120 seconds times the old speed.

| Information used | Mean squared error (m/s)² | Saving with fresh estimates, 95% date interval | Fresh wins / losses |
| --- | ---: | ---: | ---: |
| Focal history alone | 0.280655 | +0.016926 [+0.004149, +0.035890] | 149 / 108 |
| Remembered neighbours | 0.271252 | +0.007523 [−0.001390, +0.022546] | 125 / 132 |
| Projected neighbours | 0.263246 | −0.000483 [−0.006257, +0.004575] | 122 / 135 |
| Fresh neighbours | 0.263729 | reference | — |

The first two comparisons decide the test. Both means favour fresh
information but the interval against memory crosses zero. The history
fit has different focal coefficients, so its loss alone cannot isolate
the value of the clicks. The comparison with memory can isolate the
update **in this model**. It favoured the update on 6 of 13 dates.
Only eight forecasts switched between up and down. Fresh got three
directions right, memory five. Most of the comparison concerns speed.

## Where the gain came from

[University of New Hampshire and JASCO Applied Sciences, ADEON (2020),
NOAA NCEI](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
provided the recordings. We used @abarsegov's
[derived table](../../experiments/adeon/vertical-forecasts.csv) and
[manifest](../../experiments/adeon/test-files.csv). All 629 published
forecasts from 100 files on 16 recording dates were already spent.
372 lacked the required earlier row for that focal track. None of the
remaining 257 lacked a required value or outcome. They represent 113
local tracks in 52 files, with overlapping windows. BLE supplied 254
and SAV three. March 17, April 5 and August 8 supplied no matches.
The export does not count rejected click trains or missing follow-up
before table entry. A missing row says nothing about silence.

Dates have equal weight. The [plan](../../experiments/depth-refresh/plan.md)
specifies 20,000 draws of whole dates with replacement. These limits
describe sensitivity to dates, which can include repeat visits by the
same animals. Positive differences favour fresh estimates.

| Recording start, UTC 2020 | Forecasts | Wins vs memory | Memory loss − fresh | History loss − fresh |
| --- | ---: | ---: | ---: | ---: |
| Apr 15 | 1 | 0 | −.000326 | +.045275 |
| May 3 | 2 | 2 | +.091274 | +.112822 |
| Jun 7 | 8 | 3 | −.004403 | +.011299 |
| Jun 8 | 15 | 7 | −.002806 | +.012608 |
| Jun 9 | 27 | 10 | +.000921 | +.002451 |
| Jun 12 | 6 | 5 | +.014455 | +.020480 |
| Jun 15 | 29 | 15 | +.003027 | +.008858 |
| Jun 21 | 6 | 2 | −.004920 | +.003940 |
| Jun 26 | 74 | 38 | +.002036 | +.002524 |
| Jul 3 | 13 | 7 | −.002556 | −.007143 |
| Jul 4 | 17 | 5 | −.002304 | +.003330 |
| Jul 6 | 56 | 30 | −.000874 | +.003552 |
| Aug 17 | 3 | 1 | +.004272 | +.000043 |

Dropping one date at a time leaves savings of +.000544 to +.008560
over memory and +.008935 to +.018932 over history. Both minima omit
May 3. That day's forecasts are 21 minutes apart by decision time.

- [Line 22](../../experiments/adeon/vertical-forecasts.csv#L22), using
  line 20 for memory. The focal whale was already descending. Memory
  predicted +0.455 m/s, fresh +0.514 and projection +0.523. The measured
  rate was +1.895. A large miss earned most of the gain because the
  other forecast missed by even more.
- [Line 26](../../experiments/adeon/vertical-forecasts.csv#L26), using
  line 25. Memory predicted +0.131, fresh +0.147 and projection +0.178
  against +0.641. Without May 3, fresh beats projection by .001761 and
  static memory beats projection by .001218. Their ranking is fragile.
- [Line 626](../../experiments/adeon/vertical-forecasts.csv#L626), using
  line 622. The biggest loss to memory came at SAV. The update increased
  predicted descent from +0.381 to +0.449. The focal track rose at
  0.083 m/s. The replay lists every loss by line and all direction changes.

## Could the movement have started earlier?

For 117 rows where the focal track was stationary or moving against
the forecast adjustment **before** the fresh minute, the saving over
memory was +.001713 on 12 dates. Applying that screen **during** the
minute gives +.001827 on 121 rows and 11 dates. Neither comparison
identifies the onset of a response.

| Planned sensitivity | Saving vs memory | vs history |
| --- | ---: | ---: |
| First eligible forecast per local track, 113 | +.005429 | +.012530 |
| BLE only, 254 | +.007794 | +.018333 |
| Equal weight per row | +.001233 | +.005329 |
| Equal weight per file within dates | +.007784 | +.017134 |
| Ten blocks of consecutive dates | +.010442 | +.020437 |
| Three-minute memory, 154 matches on 12 dates | +.006021 | +.012511 |

Updating depth alone saved .007055 over memory [−.001774, +.022091].
Fresh beat moving the forecast equally far the other way by .016269
[−.001913, +.046848]. Neither interval settles the direction.

## Can we trace the same companion?

In a [post hoc check](../../experiments/depth-refresh/challenge.md),
59 forecasts had a unique second exported track matching both neighbour
measurements at each end. In 58 the match worked in reverse too, and
all 58 kept the same local partner number. These are the two directions
of 29 paired moments on nine dates. **Neither May 3 forecast qualifies.**
On these rows fresh saved .000372 over memory, .002223 over projection
and .003579 over history. Matching a rounded mean does not prove a
single source. A match also requires later follow-up on the companion.
The other 199 rows cannot be classified as changes of partner.

A separate post hoc clock check moved 18 forecasts from files starting
seconds before midnight on June 8, June 15 and July 3 to the following
UTC dates. Across 14 decision dates the saving over memory was +.007078
[−.001248, +.021091] and over history +.015827 [+.003984, +.033537].
The verdict holds.

## What would settle it?

The [array screens](../../experiments/depth-disagreement/README.md#reading-the-clocks)
use angular separation and reject frequent fixed-delay copies. They can
miss echoes. The lander estimates depth from a direct click and its
surface reflection. Changing range errors can mimic vertical motion.
Whole-track assignment and smoothing are retrospective. The six-second
gaps do not verify travel time to the focal whale, filtering delay or
when it heard a click. A moving prey layer could explain both tracks.

On new encounters, follow two individually identified whales with
synchronized sound and pressure records and measure the prey layer.
Fix both track assignments before each prediction, verify direct arrivals
at the second tag, and ask whether fresh clicks beat **projected** motion
as well as static memory when the second whale has yet to turn.
