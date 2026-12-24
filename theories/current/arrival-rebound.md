# T02 · Four receivers agreed on order. Was there time to react?

**The timing forecast is inconclusive.** In eight minutes of new
excerpts on four dates, just four pairs had a scorable next pulse.
None triggered the planned delay. In the only pair that passed the
fourth-receiver test, the choice of receiver alone changed whether
the rule fired.

There is a conditional counterexample in that pair. A's click
reached every recorder first, yet under the tested direct paths
it would have reached B **too late for B's current click**.
For B's next click the same measurements allow either order.
We cannot establish that either source was a particular whale.

@SergeyRolich with OpenAI Codex · [#608](https://github.com/DenisSergeevitch/whales2human/pull/608)
· [first plan](https://github.com/SergeyRolich/whales2human/blob/14088e2e1e8709e529b71764ab67bee9ff66b857/experiments/arrival-rebound-plan.md)
· [geometry before scoring](../../experiments/arrival-rebound-geometry.md)
· [later diagnostics](../../experiments/arrival-rebound-audit.md)
· [replay](../../experiments/README.md#four-buoy-rebound)

## What the fourth buoy checked

[Rychen et al., WhaleSonic S09](../../SOURCES.md#s09-whalesonic)
provide synchronized buoy recordings, tracks and deployment summaries.
We took seconds 600–720 in [four files](../../experiments/arrival_fetch.py)
reporting sperm whale activity. December 15 and 29 have other slices
in [#85](../../experiments/pulse-path.md). December 11 and January 4
use different files from the earlier manifests. No overlap with
[#87's listed windows](close-lead.md). Unspecified [F01](../failed/rapid-invitation.md)
windows could overlap. These are exploratory excerpts, one group per
date, no training. The archive also contains other species. There
are no individual labels or tags in this test.

Call the two apparent sources A and B. Recorder names start with
Rec-. Use Rec-B, C and D for three-channel tracking. Reuse
[#87's detector](../../experiments/close_lead.py), including the
4–20 kHz filter, local peak and power screens. A pulse has a pair
of arrival delays relative to Rec-B. Match adjacent pulses by delays
within 4 ms, rejecting ambiguous histories. Require three regular
intervals for B, two for A, each 400–1300 ms and within 15% of its
train median. Reject shared peaks, paths within 12 ms in both delay
coordinates and three offsets repeating within 8 ms. Thus we use
spatial timing separately from the proposed change in lead, though
regularity and the repeated-offset screen also select examples.

Reserve Rec-A for checking. Seek one offset within the travel bound
that places a unique peak within 4 ms for each B history pulse. For
a subsequent three-channel return, project that offset onto the
observed Rec-B return time. Compare a unique Rec-A peak at that
projection with one 50 ms earlier. This checks the **same pulse on
another recorder**, not the ability to predict when B would click.

| Date | Selected peaks B/C/D/A | Regular B before edge cut | After cut | Rec-A history / rotated | Tested returns | Hits / early hits |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2023 Dec 11 | 76/10/20/8 | 0 | 0 | 0/0 | 0 | 0/0 |
| Dec 15 | 424/322/807/738 | 50 | 45 | 32/0 | 29 | 28/0 |
| Dec 29 | 971/860/1036/1004 | 2 | 2 | 1/0 | 1 | 0/0 |
| 2024 Jan 4 | 641/438/688/723 | 15 | 15 | 5/0 | 1 | 1/1 |

Rotating the fourth stream 30 s gave zero history matches against
38/62. The **29/31 vs 1/31** return advantage disappears without
December 15 (1/2 vs 1/2). Greedily retain only histories and returns
without reused peaks on the first three receivers and the result is
10/11 vs 1/11, including 9/9 vs 0/9 on December 15. That is still
one dominant recording. Of 62 regular histories, 45 had eligible
returns, 15 lacked returns and two returned by decision time.
No missing detection establishes silence. A second implementation
using a spatial index rebuilt histories from the same detector and
confirmed the counts. It cannot validate species or exclude echoes.

## Testing a rebound

At 300 ms after the B pulse on Rec-B, take the latest distinct A
history ending 10–500 ms before B. Use only history matches with
C and D delays at most 280 ms later, allowing detector lookahead.
Exclude the final 2.5 s. If the previous lead was also 10–500 ms
and shrank by at least 20 ms, add 10 ms to B's three-gap median.
Score the first unambiguous B-path return after decision through
1.8 s. The six issued forecasts below include both missing returns.
Times in ms except Rec-B samples relative to second 600 at 100 kHz.

| Date | B sample | Previous → latest lead | Median | Observed gap | Absolute miss |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec 15 | 10732743 | −60.26 → 15.66 | — | missing | — |
| Dec 15 | 11336630 | 60.74 → 385.80 | 736.65 | 748.91 | 12.26 |
| Dec 15 | 11488632 | −335.80 → 26.60 | 748.91 | 774.24 | 25.33 |
| Dec 15 | 11716212 | 609.37 → 427.91 | 753.30 | 764.22 | 10.92 |
| Dec 29 | 2495752 | 1217.94 → 474.54 | 466.55 | 820.69 | 354.14 |
| Jan 4 | 3005478 | −35.64 → 24.41 | — | missing | — |

The other 56 regular B histories lacked a qualifying partner. No
date reached five adjusted cases, let alone two dates. Mean absolute
errors for median, rebound, adding 10 ms after B's own ≥20 ms
shortening, and always adding 10 ms were 16.17, 16.17, 16.17,
6.17 on December 15 and 354.14, 354.14, 344.14, 344.14 on December
29. With zero changed forecasts there is no estimate of the effect.

## Why the same four clocks give different answers

Only December 15 sample 11716212 had both histories and the B return
confirmed on the fourth channel with positive final leads throughout.
All retained best fits separated the sources by over 100 m. This is
localization from arrival differences, independent of the rebound
score. For the last two A and B pulses and B return, all 20 marks
had a single peak within 4 ms even before the spectral screen. The
fourth return was 293 samples (2.93 ms) later than projected. Our
detector already suppresses nearby peaks within 10 ms, so this check
cannot distinguish tightly spaced paths.

| Recorder | Previous lead ms | Last lead ms | Would trigger |
| --- | ---: | ---: | --- |
| Rec-B | 609.37 | 427.91 | No |
| Rec-C | 389.51 | 207.67 | Yes |
| Rec-D | 659.69 | 478.03 | No |
| Rec-A | 378.68 | 197.06 | Yes |

This post hoc check keeps pulse assignments fixed. It does not
rerun selection with a different reference. All four leads shrank,
but the earlier lead crossed the eligibility threshold on two.

### Could the earlier pulse have reached the second source?

Fit each source separately using its three delays relative to Rec-B,
straight paths and relative recorder positions at the pulse's whole
second. The guide describes GPS timing within 1 µs and positioning
accuracy of 2 m. Peak and path errors may be much larger. At an
assumed 1450 m/s, 32/38 fourth histories admitted a numerical fit
within 5 ms on each delay, all on December 15. Moving just the fourth
delay 50 ms earlier gave 0/38. A failed numerical fit is inconclusive.

Post hoc, let x and y be the last A and B source positions relative
to Rec-B. Subtract the propagation times to Rec-B and allow A's pulse
to travel to B. With speed c in m/s the available time in ms is

`427.91 + 1000 × (|x| − |y| − |x−y|) / c`.

A negative answer rules out that click triggering the current B
emission **under those assumptions**. The fitted optima at 1450 m/s
gave −958 to −574 ms. We challenged this by bounding all positions
within ±4 km on each horizontal axis at 20, 100 or 250 m below
the reference, allowing either source any of the three depths.
For the return, additionally require the same B position to fit its
next pulse. The last column gives feasible examples, not bounds.

| Assumed m/s | Upper bound for current click, ms | Next click examples, ms |
| ---: | ---: | ---: |
| 1400 | −254.0 | −191 to +182 |
| 1450 | −315.4 | −549 to +404 |
| 1500 | −359.5 | −929 to +332 |

[Cell check](../../experiments/arrival_bounds.py) divides each plane
into squares down to 7.8125 m width. Keep a cell unless a delay
necessarily exceeds tolerance. Across a cell of radius r, a range
difference varies by at most 2r. The tighter bound uses r times
the receiver baseline divided by the smaller minimum range, from
the difference of the two unit direction vectors. Add 4r to the
maximum center distance expression over retained cell pairs to
cover both ranges and source separation. At half the resolution
with only the 2r bound the upper limits were +4.35, −26.06 and
−33.52 ms. The coarse check alone could not decide 1400 m/s.

These bounds hold at the specified speeds and depths only. They
assume correct assignments, direct arrivals, a stationary reference
across adjacent track seconds and a stationary B for the return
examples. Motion, reflection, different depths or an erroneous
delay could change the inference. Nothing establishes hearing.
Seek additional dates with independently localized and identified
callers, direct arrivals on tags and overlapping histories that
actually trigger the rule. Use emission times and measured travel
before interpreting a lead as a possible response.
