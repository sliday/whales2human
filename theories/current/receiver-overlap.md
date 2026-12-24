# Can the gap between clicks appear as a pulse inside one click?

**Yes for the estimator we tested. How often it happens in natural
recordings remains open.** Adding a second recorded click on just one
receiver raised the rate of long pulse readings by 15.4 percentage
points. In one Dominica array deployment six long readings tracked
the gap to a competing arrival. Four paired examples in Norway all
went the other way. Neither natural sample met the coverage rule.

T02 · [#602](https://github.com/DenisSergeevitch/whales2human/pull/602) · @yes-i-like-pina-coladas with Codex · exploratory ·
[Plan and subsequent checks](../../experiments/receiver-overlap/plan.md)
· [Inputs and replay](../../experiments/receiver-overlap/README.md)

## Why compare the same click?

A sperm whale click contains several pulses. The gap between pulses
can be a few milliseconds. If a second click arrives during that
measurement, a program searching for a repetition might select the
gap between the two clicks. With separated receivers, the same source
events can arrive close together at one and farther apart at another.

Our earlier local study of [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)
starts found readings above 7 ms in 6/43 close and 2/188 isolated
positions. Only two of the six matched the annotated gap within
0.10 ms. Those exploratory numbers motivated the cutoff. The repository
also documents [a disagreement between tags](../../discoveries/pulse-views.md),
[competing sound paths](https://github.com/DenisSergeevitch/whales2human/pull/485)
and [similar spacing before a return](https://github.com/DenisSergeevitch/whales2human/pull/552).
A whole-call assignment error, echoes, recording angle or an ordinary
change in pulse visibility could explain different readings.

We fixed a comparison of the earlier arrival at the close receiver
against its counterpart at the other receiver. The other arrival must
fall **more than 2 through 10 ms away** on the first and **at least
30 ms away** on the second. We matched events using timing, waveform
and direction where available, without using the pulse result. For
audio we measured the largest absolute autocorrelation peak between
1 and 10 ms in a window extending 12 ms either side of the target
peak. That is a repeatable estimate of a delay. The original annotation
procedure and the true internal pulse intervals remain unknown.

For a natural lead we required 25 independent collisions on five dates,
corroborated sources, overlap on both sides, a gain of at least ten
percentage points with dates weighted equally, positive after each date
omission and a one-sided date sign-flip tail ≤.05. Inadequate coverage
leaves the test inconclusive. The primary evidence is what failed or
survived separately in each archive. We never pooled the archives.

## Could we remeasure the original calls?

- **2014–16 tags.** In [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  we found 306 timing links on five dates, covering 1,614 paired click
  positions. No earlier pilot coda had a qualifying second view. None
  of the 306 links had a candidate clip on either side in
  [Zer0dot's index, S207R](../../SOURCES.md#s207r-artifact-audit).
  Reversing the gap pattern produced zero supported matches.
- There were 1,506 positions isolated on both sides, 39 with a shared
  mark at ≤2 ms, 13 close on one side with another mark within 30 ms
  on the other, and 56 remaining positions. **Zero** met the contrast.
  Dropping uniqueness and clock support and allowing three clicks gave
  eight apparent contrasts among 1,920 positions. All eight had multiple
  possible matches and lacked a nearby supporting clock offset.
- **May 20, 2018 tags.** The seven sheets in [#202](../../theories/failed/sensor-shape.md)
  reproduce 22 links. Checking all 21 same-day [S04](../../SOURCES.md#s04-may-recordings)
  sheets from Gubnitsky and colleagues makes three ambiguous. Of 98
  paired positions in the remaining 19 linked codas, 97 were isolated
  on both tags. The remaining pair had another mark 17.50 and 33.98 ms
  away. None met the contrast. Missing marks do not establish silence.

## A controlled test on real paired audio

We could make the overlap location known. Using the original May
waveforms, we required a stable delay across the coda (within 1 ms
of its median), isolated marks and clear peaks on both tags. Timing
removed 15 positions. All remaining **83 clicks in 17 codas** passed
the signal screen. On a copy of one receiver's audio we added a click
from another matched coda on that receiver at the same peak amplitude.
We then switched receivers. The donor could come from the same whale.

We tested both arrival orders and eight separations, 2.5 through 9.5 ms
in 1 ms steps. Controls placed the same signal 30 ms farther away.
Every control reproduced the original pick. Every unaltered target
was at or below 7 ms. We averaged changes over both receiver assignments
and all positions within each coda, then equally across codas.

| Controlled comparison | Increase in picks over 7 ms |
| --- | ---: |
| Equal peaks, primary estimate | +15.41 percentage points |
| Add on tag A / tag B | +20.00 / +10.81 |
| Recording pair 15/19 and pair 16/21 | +21.17 / +11.38 |
| Omit any one coda | +14.03 to +16.32 |
| Exclude clipping on either target or donor, both tags (10 codas) | +12.55 |
| Alternate donor / time-reversed waveform | +15.37 / +12.04 |
| Half / double donor amplitude | +5.45 / +13.96 |
| Positive autocorrelation peaks only, checked later | +15.35 |
| Shorter window, ±6 ms | +0.07 |

All 17 codas had a positive average change. The equal-level experiment
passed the planned ten-point test in aggregate and stayed positive on
both tags and both pairs. At half amplitude it fell short. The shorter
window largely excludes the competing lead at longer separations.

**The imposed delay mattered.** With 7.5–9.5 ms separation, 455/996
placements produced a long reading. At 2.5–6.5 ms, only 9/1,660 did.
Of the 464 new long readings, 353 fell within 0.10 ms of the imposed
gap. Those fractions pool placements and differ from the coda-weighted
score. The 2,656 placements reuse the same 83 clicks on one date.
They establish a susceptibility of this estimator under imposed
conditions. They cannot give a population frequency.

## Does the effect occur without adding anything?

### Dominica on April 13, 2018

We scanned the full 29 min 48 s [Jacobs et al. array, S06](../../SOURCES.md#s06-depth-and-posture).
Sensors 3, 4 and 5 yielded 10,407 reciprocal waveform matches across
all three sensors. We required two such matches at different delays,
repeated support for each apparent path and no other linked arrival
within 30 ms on the far side.

| Cumulative screen | Pairs | Long only on close side | Long only on far side |
| --- | ---: | ---: | ---: |
| Timing contrast | 213 | 40 | 15 |
| Each arrival spans ≤55 ms | 180 | 37 | 13 |
| Both paths have repeated timing support | 81 | 19 | 6 |
| No third linked event nearby on far side | 19 | 6 | 1 |

The last 19 contain 38 distinct matched arrivals in ten contiguous-file
segments of one deployment. Twelve were short on both sides. The mean
delay was 1.287 ms longer on the close side. The excess of long picks
was 26.3 points (17.6–40.0 leaving out a file). Using the second arrival
also gave six versus one, with overlapping measurement windows.
With ±6 ms windows both counts fell to zero. Restricting to positive
peaks on the full window gave seven versus five. We cannot use files
as independent dates.

**Can a false link explain it?** Shifting sensors 4 and 5 by either
+500 or −500 ms gave 96 timing candidates each but zero through the
full screen in either direction. A common assignment of the three
channels to the five array positions satisfies the travel-time bounds
for all 19 at either 1,500 or 1,400 m/s with 1 ms slack. These are
necessary conditions only. Two pairs had an additional unlinked peak
near the target on the far side. In two others the two delay patterns
recurred at a similar separation, a warning about echoes. Dropping
those recurring cases leaves five versus one. The [array's path
ambiguity](../failed/vertical-order.md) still prevents secure localization.

**Post hoc check.** All six long close-side picks agreed with the gap
between arrivals within 0.10 ms. Suppressing the competing peak removed
all six matches. Suppressing the same region before the target left
five long matches. Four of 19 picks still exceeded 7 ms at other delays
after removing the competitor. A long reading by itself is ambiguous.

One example is file 012, matched arrivals 32 and 33 (zero-based).
On sensor 5 the arrivals were 8.597 ms apart and the program picked
8.597 ms. Sensor 4 separated them by 33.083 ms and picked 2.972 ms.
Suppressing the second peak on sensor 5 changed its pick to 2.972 ms.
The mirror control retained 8.597 ms. In contrast, file 011, pair
202/203, had a 5.194 ms gap and a 5.889 ms pick on sensor 4 while
the far-side pick hit the upper search boundary of 10 ms on sensor 5.

### Northern Norway, six recording dates

We tried to disprove transfer using [Rychen et al., WhaleSonic S09](../../SOURCES.md#s09-whalesonic).
The 16 minutes of paired buoys in [#29](array-pace.md) gave 1,410
reciprocally unique links, with support from other arrivals at similar
directions. Five pairs passed timing and direction. One failed far-side
isolation. Shifting the support by 50 ms left no qualifying comparison.

The [four primary rows](../../experiments/receiver-overlap/buoy-cases.csv)
give both arrival times on each buoy and both sets of delay picks.
The [short replay](../../experiments/receiver-overlap/README.md#check-the-four-norwegian-cases)
checks the arithmetic offline and can retrieve just the target windows
from ETH. We derived these measurements from Rychen et al., WhaleSonic
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).

| Date | Close buoy | Arrival separations, close / far (ms) | Measured delay, close / far (ms) |
| --- | --- | ---: | ---: |
| 2023-12-01 | B | 9.22 / 39.32 | 1.99 / 6.60 |
| 2023-12-01 | A | 9.00 / 66.67 | 1.81 / 6.42 |
| 2023-12-15 | B | 7.75 / 112.96 | 1.04 / 6.50 |
| 2024-01-01 | B | 5.88 / 266.89 | 4.74 / 7.52 |

**All four close measurements were shorter.** The date-weighted mean
difference was −4.283 ms (−5.035 to −3.695 omitting a date). Long
readings occurred in 0/4 close and 1/4 isolated positions, a date-weighted
difference of −33.3 points, zero after dropping January 1. No close
reading exceeded 7 ms on the other three microphones either. The far-side
exception moved between events with microphone choice. Relaxing to two
supporting events left two unique pairs because competing links also
became eligible. December 7, December 24 and January 11 supplied no
primary comparison. Other species, echoes and mistaken path links
remain possible. These recordings cannot identify the original calls.

## Verdict and next test

A second peak can produce a false long interval in a measured click.
The effect depends on time window, relative level and choice of peak.
The natural prediction remains **inconclusive**. There is no basis
for changing caller labels or treating the original >7 ms readings
as known errors. The test addresses what reached a recorder. It says
nothing about intent, perception or a listener's behavior.

A separate calculation reproduced all 2,656 controlled picks, checked
every accepted S19A position, verified the 19 first-arrival estimates
using FFT and the threshold counts at native sample rate, and remeasured
all four primary Norway pairs. Both implementations share source files
and analyst. For the next decisive test, recover the original pulse
picker or blind human marks on synchronized recordings of independently
localized calls. Predict the competing arrival from other microphones
before examining the test channel. Measure its relative level and ask
whether the picked interval shifts with its arrival as geometry changes.
