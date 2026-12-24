# Selecting and challenging the two openings

[Result](../theories/current/prefix-tracks.md) · [Path and timing proofs](prefix-geometry.md) · all counts use the same release. The detector, the three follow-up channels and the six-channel fits share the same recording.

## Survey

Read the [frozen screen](prefix-tracks-plan.md) with its final release specification. The amended #1539 method takes a near-pair energy peak and uses a median far-minus-near delay. This is a retrospective screen for candidates. A single-channel direct arrival is **assumed** within the timing error. The ratio-derived near transit is .622–.657 ms, consistent with the allocated 1 ms. The estimate cannot check the true geometry. The classifier can look ahead three seconds and the detector imposes 6 ms between peaks. In particular, finding no two rows sharing at least two marks within 2 ms offers weak protection.

- The 50 detection groups have 2,915 minute records. No duplicate minute filenames, overlapping cruise intervals or invalid gaps. The absolute discrepancy between the stored and reconstructed end is 0, .1, .2 or .4 ms on 1,538, 1,198, 65 and one candidates. Of 2,802 rows, 37 lie outside any single file. Among 2,765 retained, 870 have likelihood ≥.50. Excluding all 111 with endfire gives 759. The card excludes endfire only in numbered detections. Following that narrower rule gives 809, with the same four pairs. Of 759, 386 have the group label `whales=few`, 269 many and 104 unknown. Flags can overlap.
- For each row start 5 ms after the first mark and end 5 ms before the third. Shrink further by .05 ms per start or contributing gap. Use the independent reported end for the full delay-summary interval. Count a pair only when these shortened openings overlap and the absolute delay difference exceeds .5 ms plus 2.2 ms/s times the largest possible time separation anywhere in the two full runs. Errors include rounding of the delay. Adding another .001 ms to the threshold does not affect the verdicts below.
- All contributions are in the development sample, group label `whales=few`, minute line 274 with five counted directions. The three episodes total .7634 seconds. No triple survives. A disjoint set takes the first three pairs below. Removing 418, 420 and 431 hits all four. That proves a minimum of three deletions without relying on the sweep algorithm. Removing one of the three bursts still leaves two disjoint pairs. One file, wiring group or field encounter removes all four.

| Lines, header counted | Timing margin ms | Delay slack ms | Caveat |
| --- | ---: | ---: | --- |
| 417, 418 | 244.3 | 27.41566 | 418 likelihood .51 |
| 420, 421 | 234.3 | 27.27304 | 421 flagged loose |
| 429, 431 | 284.8 | .74226 | edge trim removes it |
| 430, 431 | 228.8 | 2.20356 | shares 431 |

No equal-count repeated or reversed gap list passes the 2 ms rule. Removing all flagged echo or double rows, or their connected bursts, leaves four pairs. For this sensitivity bursts join intervals separated by at most two seconds, transitively. Keeping only unflagged rows leaves three pairs, just two disjoint. Trimming 1 s at the left and 1.5 s at the right leaves 717 rows and the first two pairs. All likely, endfire only, twice-scatter inflation and the union with accumulated terminal rounding give 4, 0, 4 and 4 pairs respectively. Excluding borrowed wiring also retains four.

Across the 80 [grid choices](prefix-tracks-plan.md), minimum deletion counts 2 through 6 occur 32, 30, 6, 4 and 8 times. Only eight settings give a triple, always 429/430/431 at .25 ms/s and summary error .05 or .25 ms. None gives four distinct paths at once. The extreme assumptions of 28 ms/s, 1 ms summary error and 25 ms peak error retain 417/418 and 420/421. Also requiring unflagged, trimmed, clean bursts with enlarged summary and terminal uncertainties retains only 417/418, with .1202 ms slack. Moving the end to click two, four or the final click in the primary screen gives deletion costs 2, 7 and 12 on 1, 2 and 3 field groups respectively. Longer overlap is easier.

## Three unused channels

The [second plan](prefix-phones-plan.md) preceded decoding. It uses the one-minute file starting at 00:40:46 UTC, previously studied for [other pulses](../theories/failed/hawaii-witness.md). It fixes .60 minimum signed waveform similarity, .04 margin against rivals over 60 µs away and 100 µs maximum short-delay error. In each cell below the first three bits give accepted marks and the next three require failure at every competing delay in that group.

| Row | ±.75 ms lookup | ±1.5 ms primary | ±3 ms |
| --- | --- | --- | --- |
| 417 | 101 / 101 | 001 / 001 | 001 / 001 |
| 418 | 011 / 011 | 011 / 011 | 011 / 011 |
| 420 | 111 / 111 | 111 / 111 | 111 / 111 |
| 421 | 111 / 111 | 111 / 111 | 111 / 111 |
| 429 | 111 / 011 | 111 / 000 | 111 / 000 |
| 430 | 111 / 111 | 111 / 000 | 111 / 000 |
| 431 | 010 / 010 | 010 / 010 | 010 / 010 |

In the primary lookup, 37 of 42 marks pass, including 16 of 21 opening marks. At −.25, +.25, −.5, +.5, −1 and +1 seconds the respective totals are 2, 4, 2, 5, 1, 2 and opening counts 1, 3, 1, 4, 0, 2. No three-mark opening survives. Half-amplitude planting at −.25 s recovers 42/42. The first two proposed echo matches give phone 6 correlations .6648 and .7264 after optimizing within ±2 ms. Matching each train's first pulse to all its later pulses gives .9217–.9657 within A and .8708–.9478 within B. This waveform check allows the peaks to shift. The partner search keeps the original phone 6 times.

## Phone 2 search center

**Post hoc reviewer check, 22 December 2026.** The planned search tests phone 2 minus phone 1 within ±.8 ms of zero. Recenter those same 801 trial lags on each hypothesis's rounded short-delay prediction, keeping the lookup widths for phones 6 and 1 and every acceptance test fixed. The original table above still applies to the zero-centered search.

- Both openings 420 and 421 remain 111 / 111 at ±.75 and **±1.5 ms**. At ±3 ms, row 421 becomes 111 / 101. Its second click also passes at row 420's delay. No pair retains both complete, unique openings there.
- Under that alternative delay at ±3 ms, the phone 2 prediction is −284 µs. The selected lag remains −252 µs and similarity stays .75807. Moving the search window from [−800,800] to [−1084,516] µs removes a competitor. The margin rises from .00741 to .17830, clearing .04. At the primary width the phone 6 to 1 margin for this rival is already too small (.02846).
- No own-delay pass changes. Row 418 click two also loses uniqueness at ±1.5 and ±3 ms, changing its opening from 011 / 011 to 011 / 001. Outside the openings, 431 click four at ±.75 ms and 421 click five at ±1.5 ms lose uniqueness. A pass at one delay does not prove a direct path.

[Replay](prefix_center.py) the same decoded samples at all three widths. The zero-centered decisions are checked against the original detector before interpreting the alternative.

## Six additional arrivals predicted by a loud echo

[Third plan](prefix-partners-plan.md), after the ten marks above. Suppose A1 and A2 are also visible as B1 and B3. Search on the other route for A3, A4, B2, B4, B5 and B6. Use both anchor pairs to bound each missing arrival separately. The six-RMS screen compares absolute peak height to six times local root-mean-square amplitude.

- At ±.25 ms per pick, **two of six** windows pass, B4 and B6 on A. The target-exchanged search finds none. Two of 30 joint displacements give one pass, the rest zero. At ±1 ms the same two pass and three displacements give one each. Reducing the cutoff to three RMS retains those same two windows but adds a second peak in the B4 window. The maximum displaced count then rises to two and three respectively.
- All ten selected sites recover. At both thresholds and both errors, a half-strength addition recovers five windows, missing B2, and full strength recovers all six. B4 and B6 already had positives. This checks detectability of examples. No probability of detecting a real echo follows.
- **After the counts**, the two primary peaks are 456,550 µs apart on phone 6, against 441,674 µs for B4 and B6. Even if both windows pass, (456550−2e) ≤ (73/72)²(441674+2e) requires e≥621.823 µs per pick. The weaker alternate peak removes this particular violation. The new 1 minus 6 delays in the B4 window, 10,458 and 10,456 µs, fall between reported A2 and A3 times but far below their 11,716 and 11,754 µs delays. The [ordered-track test](prefix-geometry.md#what-was-matched) requires more than 629 µs lag error in the first case and 630 µs in the second.

### Can either peak pass on its own?

This extra test uses the observed 6→1 matches. Assume speeds at most 10 m/s as before and now also bound accelerations of source and receivers by 10 m/s². Allow curved paths of motion and independent receiver motion. Each acoustic route must be direct or a fixed plane image. Use .25 ms per pick. These limits are illustrative.

For B4 take A2, a proposed A copy, A3 on receivers 1 and 6. Let x,y be the two triples of arrival times. For B6 take receiver 1 on A1, A2, the proposed A copy, against B1, B3, B6. If each triple pair represents three common emissions, let λ be the fraction of total emission time elapsed at the middle one. A bar denotes interpolation between endpoint values at λ and subscript 0 the middle observation.

| Proposed copy | Required (x̄−ȳ)−(x₀−y₀) exceeds | Allowed value below |
| --- | ---: | ---: |
| B4 | 280.0 µs | 232.4 µs |
| B4, weaker alternative | 282.7 µs | 229.2 µs |
| B6 | 3,303.7 µs | 3,250.8 µs |

For each triple divide first gap by total span, allowing two pick errors either way on each interval and the speed factor (73/72)² or its inverse on the ratio. Intersect the two λ intervals. Minimize the observed linear expression at their endpoints and subtract four pick errors. This gives the required column.

For the motion bound use seconds. Let S,T bound the emission span and both arrival spans. Let w bound λ(1−λ), J=5w(S²+T²), D=10(S+T). For either triple write X(s),P(t) for source or image and receiver, R=X(s)−P(t). Taylor expansion at the interpolated time cancels the weighted linear terms, so ‖X(s₀)−P(t̄)−R̄‖≤J. The endpoint vectors differ by at most D. The function f(t)=c(t−s₀)−‖X(s₀)−P(t)‖ vanishes at t₀ and increases by at least 1,440 m/s. Norm convexity gives f(t̄)≥−J, hence ȳ−y₀≥−J/1440.

For x we need only consider x̄≥x₀. Bound the middle range below by r, using the positive receiver 1 minus 6 lag less two pick errors, times 1,450. Put d=c(x̄−s₀). Then d+‖R̄‖≥2r−J by subsonic motion. Since d interpolates the endpoint ranges, the squared-norm identity gives d²−‖R̄‖²=λ(1−λ)(‖R₊−R₋‖²−(‖R₊‖−‖R₋‖)²)≤wD². Hence the allowed deficit is at most (2J+wD²/(2r−J))/1440. [Integer and rational checks](prefix_partners.py).

Each proposed match separately fails these necessary conditions. Larger errors, missed or distorted copies, extra emitters and other routes remain possible.
