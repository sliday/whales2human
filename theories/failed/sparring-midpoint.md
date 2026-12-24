# Does one whale click midway between its partner's expected clicks?

T02 · [#1790](https://github.com/DenisSergeevitch/whales2human/pull/1790) ·
@ormeilu with Codex · 23 December 2026 · [plan](../../experiments/sparring-midpoint-plan.md)
· [replay](../../experiments/README.md#sparring-midpoint)

**Retire this forecast on the plots.** Repeating the whale's own
recent rhythm missed its next mark by 20.65 ms on average. Moving
a quarter of the way towards a gap in its partner's projected rhythm
raised that error to 25.67 ms, weighting the two primary scenes
equally. Even a smaller positive fraction cannot help on these
plotted centres. The two tracks together still have unusually short
gaps under [T-789's comparison](../current/quietjoin.md).

## One encounter and two different questions

[Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring)
linked Ali and Daren to acoustic tracks using array bearings and
video off Mauritius on 4 May 2023. We read the same four figures as
[T-137](sparring-tempo.md), [#614](https://github.com/DenisSergeevitch/whales2human/pull/614)
and T-789. Scenes 3 and 4 share recording 081356, 8 and 9 share
085452. Scenes 4 and 9 have weaker assignment support. All are
exploratory, with no training or holdout. The plot extraction and
earlier results were known before [91afb84](https://github.com/ormeilu/whales2human/commit/91afb848158a43ac78ecc42c9c45d777a88b3833).

First take two seconds at a time and measure the longest gap between
consecutive marks from either whale pooled together. As in T-789,
16 of 34 windows had at least three marks per track (448 marks).
We rotated the order of each track's gaps while keeping its first
and last marks in place, counting all 2,686 combinations across
windows. Both tracks rotated gave 167.21 ms against 147.61 observed.

How much of that 19.60 ms difference needs **both** orders intact?
Fix Ali's actual order and rotate Daren. The mean falls by 2.16 ms.
Fix Daren instead and it falls by 10.93 ms. Subtracting both leaves
**6.51 ms** extra shortening for the joint arrangement. This is a
decomposition relative to this particular comparison. It cannot
assign credit to either animal or distinguish shared changes in
speed from coordination.

| Scene | Windows | Actual ms | Rotated ms | Ali alone | Daren alone | Joint remainder ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 6 | 125.62 | 149.01 | −3.27 | 13.39 | 13.27 |
| 4 | 4 | 105.15 | 124.47 | 2.06 | 12.30 | 4.96 |
| 8 | 3 | 221.49 | 241.07 | 8.99 | 5.46 | 5.14 |
| 9 | 3 | 138.18 | 154.29 | 0.88 | 12.56 | 2.67 |

Omitting each scene in order leaves 4.25, 7.03, 6.97 and 7.79 ms.
The largest window difference, scene 3 at 44–46 s, is 71.02 ms.
Keeping Daren alone accounts for all of it. At 42–44 s the joint
remainder is 44.27 ms. At 34–36 s it goes the other way (−2.06 ms).

## Can we place the next mark before seeing those endpoints?

At a click by B, repeat the median of B's last three gaps. Use the
latest A mark at least 100 ms earlier, extend A's three-gap median
as a regular beat, and nudge B's forecast towards the nearest
midpoint between beats. Both histories must be recent and in range
under the [frozen rules](../../experiments/sparring-midpoint-plan.md#forecast-from-the-past-only).
The forecast uses no window selection or future endpoint. Its target
is the next plotted B mark within 600 ms. Both directions count.

Mean absolute errors in ms. Reverse moves the same distance away,
false shifts A's clock half a beat, rotated uses all other updates
in that scene and direction in cyclic order. Wins, ties and losses
compare midpoint with own. The target was ≥2 ms saved in **each**
primary scene, with ≥20 scores and ≥5 per direction.

| Scene | B Ali / Daren | Own | Midpoint | Reverse | False | Rotated | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 89 / 76 | 20.44 | 22.73 | 23.07 | 23.52 | 22.81 | 36 / 39 / 90 |
| 8 | 40 / 14 | 20.87 | 28.62 | 27.02 | 27.15 | 27.82 | 10 / 10 / 34 |
| 4 | 44 / 46 | 28.04 | 30.07 | 29.04 | 29.21 | 29.48 | 10 / 40 / 40 |
| 9 | 30 / 51 | 18.38 | 21.49 | 20.27 | 20.12 | 21.09 | 21 / 12 / 48 |

Both directions lost in every scene. In scene 8 the error for Ali
rose from 14.45 to 24.38 ms and for Daren from 39.21 to 40.76 ms.
Ali mark 4 used Daren mark 37. The forecast shortened three plot
columns to 2.25, but the next gap took four. At Ali mark 5 the same
partner mark helped, moving four towards the observed five to 4.625.
One partner mark can serve several predictions. Scenes 3 and 8 used
134 and 31 distinct partner anchors across the two directions.
Even excluding cases where the last change in B's gap already
pointed along the update, error rose by 2.72 ms on 123 scores and
7.81 ms on 43. This check includes zero changes and zero updates.

First exclusion only, both directions combined. Of 676 extracted
marks, 27 lay outside the tick ranges. Each censored decision
lacked a next mark by the horizon. Three proposed a later time
(scenes 3, 8, 9), one no change (4), none an earlier time.

| Scene | In ticks | B history out | A age out | A history out | Edge out | Censored | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 189 | 6 | 15 | 2 | 0 | 1 | 165 |
| 8 | 129 | 6 | 67 | 1 | 0 | 1 | 54 |
| 4 | 209 | 27 | 81 | 10 | 0 | 1 | 90 |
| 9 | 122 | 6 | 32 | 2 | 0 | 1 | 81 |

## Could a smaller adjustment work?

For fixed cases the mean absolute error of b + λd is convex in
the weight λ. Its slope just to the right of zero was positive
in every scene (table below). Every positive weight therefore
increases nominal error. Exact own hits, including 69/165 and
27/54 on the primary plots, could be partly due to rounding.

We perturbed every mark independently by up to half a column and
rebuilt eligibility 199 times. Ranges give the central 95% of
simulated savings, with negative values favouring own rhythm.
Changes count entries plus exits from the decision set before
censoring, flips count opposite nonzero directions among common
anchors, both summed over draws. **After** seeing the initial scores
we [added](https://github.com/ormeilu/whales2human/commit/7edaaeac6)
a check allowing the best weight from zero to one in hindsight
for each draw. None reached 2 ms even with this advantage.

| Scene | Slope ms | Saving range ms | Changes | Flips | Best saving in any draw, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | +9.14 | −2.45 to −0.22 | 61 | 5,791 | 0.51 |
| 8 | +31.03 | −8.98 to −2.65 | 54 | 1,227 | 1.05 |
| 4 | +8.11 | −2.73 to −0.20 | 1,663 | 4,117 | 0.44 |
| 9 | +12.45 | −4.43 to −1.08 | 2 | 2,116 | 0.26 |

This is sensitivity to rounding only. It gives no interval across
encounters or guarantee over all possible timings. The graph scale
is 18.84–28.89 ms per column. A [timestamp replay](sparring-tempo.md)
changed a different forecast's sign. Requests for the validated
tables timed out here.

Codex checked that removing future partner marks left each nominal
decision unchanged. A [second implementation](../../experiments/sparring_midpoint_check.py)
recovered all 390 scored keys, anchors, adjustments, targets, errors
and slopes using separate colour arithmetic and exact time scales.
A separate recount using modular shifts of points between endpoints
also recovered all three components of the pooled difference.

The array and video help identify the pair, but timing entered the
original assignments. The two paths, competing peaks, echoes,
filter delays and missed marks cannot be checked from figures.
A gap in plotted marks cannot establish silence. Neither the 100 ms recorder lead
nor the spacing of plotted clicks establishes arrival order at B.
Repeat on new days with synchronized recordings, source labels
assigned independently of rhythm and direct arrivals bounded at
both animals. Keep the same forecast and compare it with B's own
pace before attributing any gap filling to the other whale.
