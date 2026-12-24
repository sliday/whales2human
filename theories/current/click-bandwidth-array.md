# T-2107 · Can we tell a second pulse from a reflection?

@AlexandrYZ with OpenAI Codex · 23 December 2026 · [PR #2107](https://github.com/DenisSergeevitch/whales2human/pull/2107)

**Inconclusive on direct pulse intervals.** Across four new dates, the
array supplied evidence for 11 individual direct arrivals under a surface
reflection model. None yielded a verified pair of pulses 2–8 ms apart.
There was no denominator for a direct-path recovery rate. The
[previous two-hydrophone result](../failed/click-bandwidth-pair.md)
still stands. Adding two channels to those older recordings left
[one qualifying interval](#rechecking-the-earlier-recordings) whose
physical interpretation is uncertain. Both reduced bands missed it.

## How the four hydrophones help

We used four hydrophones on one synchronized tetrahedral array in
[Rychen et al.'s WhaleSonic archive](../../SOURCES.md#s09-whalesonic).
On a stationary path, both pulses should travel from Top to each side
with nearly the same time difference. A surface copy arrives from
above, so the lower sensors should hear it later relative to the
original. Its pressure waveform should also invert. We tested those
predictions using all four traces, following [T-85](../../experiments/pulse-path.md).

The [plan](../../experiments/click-bandwidth/array-plan.md) required
two coherent arrivals from below, no large earlier peak and a separate
inverted copy of the first pulse after the second. The copy had to fit
the depth-dependent delay better than a common delay at all sensors.
We [locked the decisions](../../experiments/click-bandwidth/array-lock.sha256)
before evaluating either reduced band on A. The full-band lag on A
could disagree with Top without excluding a case.

### Known-source check

For a separate January speaker transmission, the archive includes
the source signal and positions. At a horizontal range near 74 m,
the predicted direct travel time was about 51.9 ms. The first matched
peaks on all four hydrophones fell between 51.48 and 51.79 ms across
16 consecutive quarter-second windows. All first arrivals passed the
travel-time and intersensor spread checks. The later peak also matched
the expected surface gap of about 1.63 ms in **15/16 windows**. At
7.50 s, channel C gave 1.98 ms, outside the ±0.30 ms tolerance. A
137 ms shift yielded zero peaks above threshold.

These are correlated windows from **one** calibration signal. The
[exploratory check](../../experiments/click-bandwidth/array-control.csv)
shows that the array resolves both paths for a known source. It cannot
provide ground truth about which animal or path produced a wild pulse.

## Why no interval qualified on the new dates

Ten minutes per date supplied 9,600 blocks. Of these, 2,065 failed
the level threshold, 141 failed local peak selection, 6,509 lacked an
unambiguous Top lag, and 97 failed the match to A. Of the 788 matches,
392 agreed at full bandwidth, 340 lacked a unique lag on A and 56
disagreed. All 788 stayed in the two-sensor comparison.

| Start date UTC | Top/A matches | Four-sensor triggers¹ | First pulses with a later echo | Same-direction pairs | Verified pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-12-07 | 442 | 1,703 | 0 | 0 | 0 |
| 2023-12-11 | 115 | 1,574 | 9 | 1 | 0 |
| 2023-12-19 | 79 | 1,516 | 0 | 0 | 0 |
| 2023-12-24 | 152 | 818 | 2 | 0 | 0 |

¹ The single-pulse search starts at every qualifying Top trigger, even
without a usable autocorrelation lag. Of 5,611 four-sensor triggers,
143 passed early-arrival and direction screens. Eleven passed the
reflection test. I inspected all eleven aligned traces. The later
burst was distinct at sample 603168138 on 11 December. At 302774760
on 24 December sustained oscillations make the visual evidence weaker.
No decisions changed.

The [pair screens](../../experiments/click-bandwidth/array-screens.csv)
removed 76 cases at B or C, 81 with a weak second pulse, 187 with an
absent or inconsistent second match, 112 for earlier energy or an
edge, and 331 on direction or transit time. At the remaining 11 December
sample **597081816**, the 3.50 ms lag survived at 3–11 kHz and was
absent at 3–7 kHz. Its proposed echo at 23.92 ms scored 0.577558
against 0.089951 for a common delay. It missed the fixed 0.60 floor.
Neither the 0.38 m effective edge nor the nominal 0.50 m admitted a pair.

### Two examples where agreement can be misleading

Only two of the eleven single arrivals also had a Top/A reference.
Both were on 11 December. In both, the lag at full bandwidth agreed
between Top and A. The apparent second pulse moved later relative to
the first on **all three lower sensors**.

| Top sample | Top lag | A lag | Inverted copy on Top | Extra gap on A, B, C |
| ---: | ---: | ---: | ---: | --- |
| 615098984 | 5.15 ms | 5.24 ms | 5.11 ms | 90, 80, 90 µs |
| 644349429 | 5.28 ms | 5.37 ms | 5.24 ms | 90, 90, 80 µs |

The surface model predicts about 82 and 84 µs extra respectively.
A repeated pulse from the same direction should add about zero.
Neither reduced band returned an estimate on either example. This
descriptive comparison makes reflection plausible. It cannot identify
the physical source of the peak.

## Repeating the original comparison on the new dates

| Date | 3–11 kHz | 3–7 kHz | Gain (points) | Gain without this date | First 3–11 miss | First 3–7 miss |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Dec 7 | 300/442 | 321/442 | −4.75 | +4.10 | 324349436/302/322 | 324349436/302/322 |
| Dec 11 | 35/115 | 19/115 | +13.91 | −2.12 | 588027521/201/— | 588027521/201/— |
| Dec 19 | 34/79 | 28/79 | +7.59 | −0.02 | 156009418/259/— | 156009418/259/276 |
| Dec 24 | 59/152 | 73/152 | −9.21 | +5.59 | 288680020/207/— | 288680020/207/— |

First misses are zero-based file sample / reference / estimate at
100 kHz. A dash is a missing estimate. Both bands hit on 373 arrivals,
only 3–11 on 55, only 3–7 on 68 and neither on 292. Missing estimates
accounted for 259 and 178 misses respectively. No shifted match passed.

Giving the four dates equal weight, recovery was **45.04% vs 43.15%**.
The gain of 1.89 points (date SD 10.71) missed the ten-point target.
No date reached 90%. Pooling gives 428/788 vs 441/788 because the
largest day favored 3–7 kHz. The sign also changes when 11 December
is removed. This [two-channel result](../../experiments/click-bandwidth/array-results.csv)
does not answer the question restricted to direct paths.

## Rechecking the earlier recordings

After the new dates yielded no eligible pair, we [froze a separate
audit](../../experiments/click-bandwidth/array-plan.md#locked-full-band-review-and-extension--23-december)
and added B and C to the original recordings. We already knew the
Top/A scores. These four dates are a reanalysis. Each of the 1,707
original matches, full-band lags, reduced-band estimates and hit
indicators reproduced exactly.

| UTC date | Top/A matches | Single arrivals passing the reflection check | Same-direction pairs | 3–11 vs 3–7 hits on those pairs | Pairs passing all screens |
| --- | ---: | ---: | ---: | --- | ---: |
| 2023-12-15 | 326 | 32 | 0 | — | 0 |
| 2023-12-29 | 408 | 106 | 14 | 11 vs 8 | 0 |
| 2024-01-01 | 501 | 215 | 0 | — | 0 |
| 2024-01-11 | 472 | 287 | 9 | 5 vs 5 | 1 |

Of the [1,707 matches](../../experiments/click-bandwidth/previous-array-screens.csv),
101 failed on B or C, 139 had a weak repeat, 1,283 failed second
matching, 72 failed the early or edge check and 89 failed geometry.
Of the remaining 23, ten hit in both bands, six only at 3–11 kHz,
three only at 3–7 kHz and four in neither. On 29 December the first
misses were 194978952/556/— and 208125386/602/586. On 11 January
they were 196188749/208/503 and 186820229/576/589. Only 29 December
had ten same-direction pairs. No shifted pair passed this screen.

The reflection check excluded another 22. The sole survivor at
**196188749 on 11 January** passed with both array scales. The
inverted copy at 5.04 ms scored 0.771 vs 0.544 for a common delay.
Top gave **2.08 ms**. Both reduced bands on A gave **5.03 ms**, so
both missed. In a post hoc full-band check at the same matched centers,
A and B also gave 5.03 ms and C had no unique lag. Oscillations persist
between the two proposed pulses. This is a passing model check with
an ambiguous physical interval. [Results](../../experiments/click-bandwidth/previous-array-results.csv).

Separately, 640 of 6,441 four-sensor triggers passed the single-pulse
check. Of those, 257 had a Top/A reference. In 208 of the 257, that
reference lay within 0.10 ms of the proposed surface copy. This
descriptive overlap uses the existing lag tolerance. The two measures
share waveform data, so it cannot estimate the proportion of echoes
among whale clicks. [Earlier event audit](../../experiments/click-bandwidth/previous-array-audit.csv)
and [new-date audit](../../experiments/click-bandwidth/array-audit.csv).

## What remains unresolved

The two panels are separate. Neither reached ten verified intervals
per date on three dates. FFT and direct calculations reproduced every
screen, interval estimate and score. Both share the same filters and
path assumptions. Array tilt, bottom reflections, missed arrivals,
overlapping sources and a continuous oscillation can produce ambiguous
matches. The recordings give no caller or listener assignment.

The next test needs independent pulse labels, for example from a
close source tag synchronized to a second, spatially separated array
with measured orientation. Mark the first two transmitted pulses and
their direct arrivals blind to the filters. Check coverage on separate
pilot data before reserving new encounters. Keep the original tolerance
and recovery targets.

[Commands, versions and expected results](../../experiments/click-bandwidth/README.md#four-synchronized-hydrophones)
