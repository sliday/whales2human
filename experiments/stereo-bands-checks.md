# How much spectral change can the delay labels tolerate?

T02 · @ZabelinK with OpenAI Codex · [Study](../theories/current/stereo-bands.md) · [Plan](stereo-bands-plan.md) · [Extension](stereo-bands-rotation.md)

## Bounding the winner without a grid of filters

At a fixed click, retain the two synchronized 120-sample cuts, apply the Hann window and compute the real 240-point Fourier transforms. Let C be conjugate left times right. For band b and lag t in 1/32-sample ticks, sum the real part of

    C[k] exp(2π i k t / 7680) / 240

over that band's bins, counting positive bins twice. Divide all contributions by the product of the original time-domain channel norms. Denote the six numbers by v(t). The sum reproduces M1, including its treatment of the old Nyquist bin after padding. The weighted score is g·v(t). The weighted energy in either channel is the sum of g times squared coefficient magnitudes divided by 240, with DC and original Nyquist counted once and other bins doubled. Apply the same original normalization factor to these energies. Their geometric mean is common to every lag. Multiply **both** channel spectra by √g to verify a reported switch using inverse transforms and time-domain norms.

For each lag t and rival s put d=v(t)−v(s). Maximize g·d by taking the upper endpoint of each gain interval when d is positive and the lower endpoint otherwise. If the result is below −10⁻¹¹ for any s, t cannot win. Compare first to the nominal winner then to all 307 rivals. Keep a lag even when beating different rivals might require different gains. Widen the interval to the whole grid if an edge survives. No widening was needed in the measured cases. These are conservative numerical bounds on the computed spectra.

Take separate medians of the lower and upper endpoints. This encloses the median under any choice of one lag per accepted click by monotonicity. Multiply the endpoints by two for exact integer comparisons. One doubled tick represents 1/7.68 µs. A gap **strictly over** 4 µs requires 31 or more doubled ticks. The primary bound fixes acceptance. A failure to certify can therefore include lags at which the detector would reject a click.

## Attainable switches

Try low, unity or high in each of six bands, giving 3⁶ = 729 vectors per non-unity budget. For a nominally separated pair try 729² combinations of weights, one per coda, and the 729 diagonal choices where both codas share the filter. Require every originally accepted mark in those two codas to have a unique interior maximum with normalized correlation ≥.7 and the same numerical guard on its winning margin. All enumerated peaks fall within the outer bounds. At the primary budget and screen, just three nominal separations can disappear, each even on the diagonal.

| S19A lines | Common gains from low to high frequency | Original gap | New gap | Lowest correlation |
| --- | --- | ---: | ---: | ---: |
| 13→14 | .5 1 2 .5 .5 .5 | 33 | 22 | .70074 |
| 142→143 | .5 2 .5 .5 .5 .5 | 42 | 24 | .95237 |
| 66→67 | .5 .5 2 2 2 2 | 52 | 4 | .81323 |

The gaps are doubled ticks. An achievable small gap demonstrates dependence on the frequency balance. It cannot establish that the real sources shared a direction.

## A filter shared across all recordings

The rest of the frequency analysis is retrospective. Among the 729 diagonal choices, 34 removed the first separation, 112 the second and three the third. No choice removed two. This discrete search misses a weighting removing **both** J737 separations. A search inside the remaining feasible boxes followed by direct replay found one such example below.

There is a simple continuous exclusion for all three at once, even without requiring quality. Split just the 5–10 kHz gain at 2/3, a choice made after inspecting the bounds. When it is at most 2/3 the doubled median intervals for 142 and 143 are [−48,−20] and [12,16]. When it is at least 2/3 the intervals for 66 and 67 are [−38,−32] and [−114,−70]. One of those gaps must therefore be at least 32, or 4.167 µs. This does not impose a common spectrum on actual whales.

### Which clicks must still pass the quality check?

This post hoc check uses the fixed 3 ms marks and one power weighting throughout each specified set. A preserved mark has a unique interior winning lag with the original margin rule and weighted normalized correlation at least 0.7. The scores below count full-coda separations above 4 µs. A minimum is sharp when a common weighting attains the lower bound. Here are the three power vectors in increasing frequency order.

| Required marks | Sharp minimum #737 | Sharp minimum #548 | Example power gains |
|---|---:|---:|---|
| 245 in #548 alone | — | 13/18 | 0.5, 0.5, 2, 2, 2, 2 |
| 658 across both sets of pairs | 29/37 | 14/18 | 0.5, 1.5, 0.8, 1.9, 1.9, 0.5 |
| All 1,272 accepted | 30/37 | 14/18 | 0.5, 1, 1, 0.5, 2, 1 |

The first vector reduces the gap on 66→67 from 52 to 4 doubled ticks. It keeps all 245 #548 marks above 0.7300 correlation but fails six of the 413 #737 marks. The second keeps all 658 over 0.7276, erasing 13→14 and 142→143. It drops line 106 rank 1 to 0.6841. No pair uses that line. Rechecking the same peak centers would also admit 217 rank 3 at 0.7786. Neither change alters the pair counts for that vector. The last vector erases only 13→14 and leaves all 1,272 accepted marks above 0.7053 and all eight low-correlation rejects below 0.6961. The last minima therefore also hold if the originally rejected marks must stay rejected.

These results depend on holding the original scoring roster fixed. They do not bound changing the detected peak centers or refitting medians after arbitrary admissions and deletions. The distinction between rows reflects constraints from other recordings on an assumed common filter. It provides no evidence of caller identity or perception.

### Reproducing the exclusions with [the box check](stereo_band_certificate.py)

Supply the original 3 ms accepted marks as `tracks[line][rank] = (scores, energy)`, preserving one-based ranks even after rejection. Use six rows of cross scores in lag order −153 through +153, and the two channels' six band energies in a 2 × 6 matrix. Scores and energies use the same normalization. The required lines 13, 14, 142, 143, 66, 67 have 4, 5, 3, 5, 5, 3 accepted ranks respectively. Also include line 106 rank 1 and line 191 rank 5. Line 191 retains ranks 1, 3 and 5. Calling `common_exclusion(tracks)` gives `(7910, 1522)` boxes visited, none unresolved. A search hitting its limit raises an exception.

The earlier per-mark bounds leave only two possible losses for #737 and one for #548. The first calculation excludes losing both #737 gaps together if line 106 rank 1 still meets 0.7. The second excludes losing the #548 gap if line 191 rank 5 still meets 0.7. This mark belongs to the #737 pair 191→192. These two marks were selected after inspecting the failures. Each calculation drops every other correlation constraint and allows ties and edge winners. An exclusion under these weaker conditions applies under the full rule.

For gains g in [0.5, 2]⁶, a winning tick must match or beat the nominal winner and each neighbor. Each comparison is linear in g. Maximize the difference over a box by choosing the high endpoint for positive coefficients and the low endpoint for negative coefficients. Discard a tick only if a necessary inequality cannot hold. Maxima for different inequalities may use different corners.

For the additional mark let X and Y be the two positive channel energies, each linear in g. Bound √(X/Y) between a and b using all 64 corners of the original box. This works because X/Y at any convex combination is an average of corner ratios weighted by the convex coefficients times Y. Expanding (√(X/Y) − a)(√(X/Y) − b) ≤ 0 yields √(XY) ≥ (X + abY)/(a + b). A peak clearing 0.7 must therefore reach at least 0.7 times this linear lower bound. Apply the same box test to that necessary inequality.

For each call, taking medians of surviving lower and upper tick endpoints bounds its median by monotonicity. The absolute gap between doubled medians must be at most 30 for a loss. One doubled tick is 1/7.68 µs. Drop a box when any required mark lacks a candidate or any requested gap cannot close. By positive homogeneity normalize the largest gain to 2, leaving six faces to search. Bisect surviving boxes and retain both closed halves. Splitting priorities affect runtime only.

This is a floating-point exclusion on computed spectra. Scores are in units of the original product of channel norms. Inequalities retain a slack of 10⁻¹¹ and the ratio range expands relatively by the same amount. The search stops explicitly if boxes remain when the work limit is reached.

## One common weighting and all accepted clicks

This post hoc check asks what happens if every previously accepted click has to preserve a correlation floor under one common set of six power gains. Hold the original detected windows and mask fixed. The same calculation covers both collision screens because the relevant windows are unchanged. Require both full-coda separations 13→14 and 142→143 to fall to at most 4 µs.

**A floor of .691636 works. A floor of .691645 is impossible.** In particular no weighting in the box can do this at .7. The obstruction is on line 106, rank 1, outside the two pairs. The weaker rule requiring quality only on the tested pairs answers a different question.

### Why the upper bound holds

Write i.j for line i, rank j. Lags here use **single ticks** of 1/32 sample. Twice a median is an integer. A lost separation means the two doubled medians differ by at most 30, since 4 µs corresponds to 30.72 doubled ticks. For each click and lag, score is linear in the six gains. Comparing each lag with all competitors gives conservative ranges as in the main calculation.

1. Every lag on line 143 is at least 6. To lose its separation from 142, the median of 142 must be at least −9. There are three clicks and 142.3 is below −9. Thus 142.1 must reach at least −9. Its scores have decreasing first differences on the relevant range from −10 through its largest possible winner, checked at the gain-box extremes. Consequently the score at −9 must at least tie −10.
2. On line 14 the first two lags are at most −57 and the third is at most −56. For that third click to win at −56, its score must at least tie −57. The last inequality and the one from step 1 have no joint solution in the box, by the vertex check below. Thus the median of 14 is at most −57.
3. Losing 13→14 now requires a doubled median of at most −84 on line 13. This sum of the two middle lags is at least the sum of the two smallest among the first three. Lags at 13.1 and 13.2 are at least 9 and −11 respectively, so 13.3 has to be in the smaller pair. Set u to the smaller of 9 and the lag at 13.2. Then −11 ≤ u ≤ 9 and the lag at 13.3 is at most −84−u. Again the score differences decrease on the required ranges. At 13.3 the score at −84−u must at least tie its right neighbor. When u < 9 the score at 13.2 at u must at least tie its right neighbor. These are necessary conditions. We do not need the lag at 13.4.
4. For each u intersect these linear inequalities and the one from step 1 with the gain box. A nonempty bounded polytope has vertices. At each one, six independent constraints are active. Enumerate h active score comparisons and 6−h box endpoints for every h up to the number of comparisons. Solve the remaining h coordinates by determinants, retaining all feasible vertices. For the main padding only u = 4, 5, 6, 7, 8 survive with 7, 15, 15, 12, 12 vertices.
5. For every lag of 106.1, the score S and both channel energies X and Y are linear in the gains. The geometric mean √(XY) is concave on positive energies. Therefore S < q√(XY) at every vertex implies the same throughout its polytope. The [check](stereo_quality.py) verifies this for all 307 lags with q = .691645.

For numerical protection, divide scores and energies by each click’s original norm product. Round each coefficient to the nearest 10⁻⁹ and allow ±2 units around that rounded value, including slack for the 10⁻¹¹ tie guard. Use the favorable side of each interval for a proposed winner, upper scores and lower energies for 106.1. Double the gains to use [1,4] without changing peaks or correlations. After rounding, comparisons, vertex enumeration and the squared quality bound use integer or rational arithmetic. Even widening the coefficient intervals to ±10⁻⁶ keeps the upper bound below .699. This checks sensitivity of the computed coefficients. It does not bound changes to detection, filtering, masking or source attribution.

### How the lower example was found

At the best vertex of the relaxed check u = 4. Keep gains 1, 5 and 6 fixed at .5, 2 and .5. Solve three linear equations in gains 2, 3 and 4 for normalized score margins of 10⁻⁸ at 142.1 (−9 over −10), 13.3 (−88 over −87) and 13.2 (4 over 5). Rounding the solved gains to ten decimal places gives [.5, 1.5806126311, .8391308656, 1.7377406930, 2, .5]. The doubled medians are −84, −114, −18, 12 in line order 13, 14, 142, 143. Every accepted peak stays interior, with a unique maximum. The smallest quality is .69163637 at 106.1. The next smallest is .73053689 on the 3 ms screen. These fitted gains describe a sensitivity of one measurement rule. They are no estimate of the instrument response.

## What the rotation comparison guarantees

A target earns one hit if any qualifying cue starts in the preceding second, including the target start and excluding exactly one second before it. The original comparison allows every cue of the opposite role. The retrospective opening checks exclude partners that could never satisfy the measurement rule. All three comparisons use the same shifts.

### What moves together

J737 holds wearer targets fixed and shifts other starts. J548 holds other targets fixed and shifts wearer starts. Each direction has its own reference distribution. The two directions reuse the same recordings.

Order all rows on the tag by onset, breaking ties by input line. Start a new cluster after a gap of more than 30 s beyond the running latest known click. Incomplete rows contribute their known prefix. For a target, the immediately preceding row of its role must be complete, in the same cluster and end strictly before the target by at most 60 s. Wearer history runs across the tag. Other history uses the recording and whale labels together. Only the matched block supplies targets and cues.

Freeze this roster, the cluster clocks and each row's measurements. For a cluster starting at A with latest reach B and length L = B − A > 0, draw one continuous uniform shift h in [0,L). Every cue at s moves to

    A + ((s − A + h) mod L).

A cue shared across targets has one shifted start. Equal cue times stay equal, even if the rows have different acoustic eligibility. Distinct targets at the same time remain distinct rows. Shifts are independent across clusters. A zero-length cluster stays fixed. Recording boundaries inside a cluster do not block rotated matches. The gaps between clusters prevent matches across clusters.

### Exact count distribution

For a target at t, intersect its window (t − 1 s, t] with [A,B). Set d = min(1 s, t − A). A permitted cue at s covers a shift arc starting at (t − s − d) mod L with length d. Only the cue wraps. No missing part of the target window is borrowed from the cluster's end.

Split arcs at the cut and take their **union for each target**. Sweep the resulting endpoints together, combining changes at equal coordinates. Between consecutive endpoints the number of covered targets is constant. The sum of lengths with count j divided by L gives the cluster probability of j. Isolated endpoints have zero mass. Observed hits use the original unwrapped times and exact window inequalities, including ties. Convolve the cluster counts using integer lengths from the decimal clocks, then divide by total mass. The binary clock check compares roster membership and observed pairs. It does not set the sweep lengths.

### Two tighter bounds for openings

**Availability** requires both rows to have an accepted first click and at least three other accepted clicks. The detector and overlap screen stay fixed, even if a hypothetical shift would change which sounds overlap.

**Geometry** additionally requires a possible assignment of lags. Each click lies in its supplied interval. Monotonicity puts each median between the medians of the lower and upper endpoints. In doubled lag ticks, individual clicks and odd-sized medians are even integers. A gap over 4 µs requires at least 31 ticks.

Try each orientation. The upper full median's maximum must exceed the lower one's minimum by at least 31. Allow this choice independently of the first clicks x, y and remaining medians u, v, listed lower row first. The other requirements are

    y − x ≥ 31,    v − u ≥ 31,    2x < u + v < 2y.

The last inequalities put the first clicks on opposite sides of the midpoint, each closer to its own remainder. Decreasing x and increasing y can only help, so take those extremes. For each permitted u, check whether v's interval contains an integer of the required parity between max(u + 31, 2x − u + 1) and 2y − u − 1 inclusive.

This admits extra combinations. A full median may depend on the very clicks being compared. Different pairs may require incompatible values for a shared row or different filters. Allowing those choices separately only enlarges the count at each shift.

### Why use the same observed count?

Let K count observed targets with at least one certified pair. The full rule requires at least three accepted clicks per row and more than 4 µs separation throughout the full median intervals. Openings must also meet the availability rule and keep the first clicks and remaining medians separated by more than 4 µs in that same orientation. Each first click's largest possible distance to its own remainder must be smaller than its smallest possible distance to the other remainder. Thus every admissible assignment gives an observed count Z ≥ K. The rotated opening count Y obeys, at every shift,

    Y ≤ X_geometry ≤ X_availability ≤ X_unrestricted.

For the full-coda test use only the unrestricted bound. For any applicable upper count X,

    Pr(Y ≥ Z) ≤ Pr(X ≥ K)
    Z − E[Y] ≥ K − E[X]
    Z / E[Y] ≥ K / E[X]    when E[Y] > 0.

The cutoff is the smallest integer k with Pr(X ≥ k) ≤ .05. A larger upper tail leaves the actual tail unresolved. The inequalities hold even if lag choices vary by shift within the same fixed bounds. They need no probability model for the gains.

Dropping one recording removes its cues and targets while preserving the original histories, clocks and masks. Recompute K and the entire distribution. This measures concentration within a deployment.

The calculation gives exact probabilities for the stipulated shifts. New detections, changing acoustic bounds or reselected clusters can invalidate the comparison. It gives no calibration for choosing a test after seeing the results, and cannot establish that an animal heard or answered a cue.
