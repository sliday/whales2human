# Does one track place its next click between the other's projected clicks?

23 December 2026 · @ormeilu with Codex · exploratory · T02

Closest is [T-789](../theories/current/quietjoin.md) on the same Ali–Daren
encounter (Mauritius, 4 May 2023, 081356 scenes 3/4 and 085452 scenes
8/9): if filling gaps is predictable from the partner, moving B's
next mark towards the space between projected A marks should beat
B's own rhythm and a false phase, even when B is not already moving that way.

We know the pooled maximum (147.61 vs 167.21 ms), the plot timing
results in [T-137](../theories/failed/sparring-tempo.md),
[T-563](../theories/current/sparring-sign.md),
[T-678](../theories/current/sparring-clock.md) and
[#614](https://github.com/DenisSergeevitch/whales2human/pull/614).
Here the cue is position in the partner's cycle, not a change of
pace. [T-451](../theories/current/click-avoidance.md) studied near
collisions in Dominica. No new scores seen. No fit or reserved
encounters. All panels, including weaker assignments 4 and 9,
are one used date. No other tags, partial dates or sessions added.

## Input and clock

Use only [Berkenbaum et al. S130](../SOURCES.md#s130-mauritius-sparring)
arXiv 2609.12593v1 PDF SHA-256
`7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa`.
Copy [T-137](sparring_tempo.py) stems (same profiles as [T-195](sparring_level.py)).
In each 1946 by 2149 RGB image take zero-based row 420, columns
964+x for integer x=35…835. Solve (R−G,G−B) = (38u−51v,30u+14v).
On each profile take SciPy find_peaks with height .16, prominence
.10 and wlen 5. Require counts below. Interpolate seconds linearly
between the two tick pairs. Use only marks inside [left,right).

| File / scene | PDF page | u, v | Counts | x to seconds |
| --- | ---: | --- | --- | --- |
| 081356 / 3 | 37 | Ali, Daren | 102,95 | 91.5→34, 834.5→48 |
| 081356 / 4 | 32 | Daren, Ali | 142,74 | 38.5→48, 766→66 |
| 085452 / 8 | 16 | Ali, Daren | 82,53 | 38.5→0, 800→22 |
| 085452 / 9 | 34 | Daren, Ali | 79,49 | 91.5→26, 834.5→40 |

One recorder time axis per panel, zero extra offset or drift correction.
Array bearings and photo-ID on video support two tracks, but timing
also entered attribution. The 256 kHz acquisition and 5 kHz high-pass
do not establish plot precision. No bound on differential path,
filter delay, drift, masking, clipping, missed marks or reflections.
No validated times obtained. No direct-path, hearing or response-order
claim. Treat tracks as retrospective labels only.

## Separate alignment from predictable timing

First reproduce [T-789's grid](quietjoin-plan.md). Split each tick
range into consecutive half-open 2 s bins. Require ≥3 marks each.
For each track rotate its consecutive gaps left by every offset
including zero and rebuild from its first mark. Let M(i,j) be the
largest adjacent pooled gap excluding edge margins for Ali rotation
i and Daren rotation j. Let G be its grand mean, R the mean with
Ali fixed at zero and C with Daren fixed at zero. Decompose
G−M(0,0) into G−R, G−C and R+C−G−M(0,0). The last term measures
the extra shortening specific to the joint placement after subtracting
both individual advantages against rotated partners. Average windows
within scene then scenes equally. Show each window and scene omissions.
This is descriptive. Even a positive residual could reflect shared
acceleration. Never use these windows or future endpoints to select forecasts.

## Forecast from the past only

In both directions, at each B mark t take its last three gaps ending
there and A's last three ending at its latest mark a ≤ t−100 ms.
Require all six gaps in [50,600] ms, a ≥ t−600 ms, and t+600 ms
≤ right tick. Check in order B history, A age, A history, edge.
These gap and age limits follow T-137. The lead buffers recorder
order under half-pixel rounding, not propagation. Score the next
plotted B gap y if present and ≤600 ms, including short gaps.
Otherwise censor and count by proposed shift sign. No silence labels.

Use medians b and p of B's and A's three gaps respectively (as
in T-678). Repeat b. At that prediction compute r=(t+b−a) mod p
in [0,p). Target the midpoint of the surrounding projected A clicks.
Set d=p/2−r (zero instead if r=0, a tie between midpoints), clipped
to [−b,b]. Forecast b+d/4, a modest correction like #614. Also score
the opposite step and a false clock moving a by p/2 with the same
age eligibility and pace. Rotate d by every nonzero index within
scored scene and B, averaging losses over offsets (singleton unchanged).
These controls keep local setting or the sequence of updates but
break the proposed phase link. As a diagnostic bound compute the
right slope of mean absolute error at zero for b+λd: +|d| on a
baseline hit, otherwise sign(b−y)d. A nonnegative slope excludes
improvement at every positive strength by convexity.

Primary score is mean absolute error in ms, pooled within each
of scenes 3 and 8 separately. Give both directions, equal-scene
mean, each scene alone and weaker 4/9 separately. Require ≥20
scored forecasts per primary scene and ≥5 per direction or leave
inconclusive. Retire this plot rule if either primary scene saves
less than 2 ms over repeating b (T-137 target). Otherwise require
strict wins over all controls and positive gain when d times
(last B gap minus penultimate B gap) ≤ 0 in each primary scene.
Empty subset or guard failure leaves the mechanism unresolved.

Repeat the forecast with 199 independent uniform [−.5,.5] pixel
perturbations per stem before clipping, NumPy default_rng(789),
draw order by ascending scene then Ali, Daren then x. Require positive
2.5th percentile gain per primary scene (linear quantiles, report
97.5th too). Count changed decision keys and sign reversals. These
are sensitivity ranges, no sampling interval for one encounter.
Print exclusions, all predictions and misses with
`python -I experiments/sparring_midpoint.py paper.pdf --rows`.
Check counts and errors independently and verify prefix invariance.

## 23 December, after the planned scores

The quarter step lost (20.44129 → 22.72523 and 20.86525 → 28.62284
ms). Right slopes at the plotted times were positive in all scenes.
Rounding can make repeating an integer number of columns exactly
right, producing an artificial corner in absolute loss. Check the
same 199 perturbations post hoc. In each scene and draw grant an
oracle the best single weight λ in [0,1] after seeing every target.
Check zero, one and every interior (y−b)/d for nonzero d, the only
possible corners. Count draws reaching the same 2 ms target and
give maximum saving. This is a bound within each simulated draw,
not a new forecast, a worst case over all rounding or a new test set.
