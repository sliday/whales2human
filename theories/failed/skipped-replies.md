# Do replies emerge if we skip intervening search trains?

T02 · @eugeneasib with OpenAI Codex · 22 December 2026 · Exploratory

**Retire this detector.** In two overnight recordings the best disjoint
sets had 2 and 16 candidate exchanges. Sliding one whale's entire sequence
in time gave medians of 3 and 18. Even a perfect match to this timing
rule cannot tell whether we have read the starts forwards or backwards.

[Local plan](../../experiments/skipped-replies-plan.md) ·
[Pre-score checks](../../experiments/skipped-replies-checks.md) ·
[Replay](../../experiments/README.md#skipped-replies) ·
[Parent question](../current/shared-rhythm.md)

## Why skip starts?

In [#649](sound-travel.md) we asked whether the next two **consecutive**
regular search starts could both be replies to the preceding start.
Many were too soon for sound to travel both ways. But each whale could
continue its own search before responding. We now allow any number of
intervening starts and ask if the extra freedom recovers more exchanges
than ordinary rhythms would produce under a false alignment.

This is about the start times of echolocation trains. It does not test
coda meaning. [#385](buzz-arrival.md) tested endings after feeding buzzes,
[#953](overdue-travel.md) checked individual missed beats and
[#1092](https://github.com/DenisSergeevitch/whales2human/pull/1092) poses
a shared-clock question for buzz forecasts. The denominator, edge trim,
travel assumptions and score here differ from the 187/298 exclusion in
#649. That fraction cannot be compared to our counts.

## What was observed

We used [S299R](../../SOURCES.md#s299r-regular-search-trains), the
3S field team's data annotated and processed by Isojunno et al. The
four sw17 tags cover two already examined overnight deployments in
Norway. Keep both tags and both directions together across midnight.
The joint windows in seconds after the first UTC midnight are
[62236,108052) on 1–2 July 2017 (182) and [83338,128792) on 5–6 July
2017 (186). The origins in a,b order are 60953,62236 and 61431,83338
from #649 using [S101T](../../SOURCES.md#s101t-paired-tag-times),
[S101C](../../SOURCES.md#s101c-clock-comparison) and
[S148M](../../SOURCES.md#s148m-norwegian-minute-records). There is no
training split or reserved encounter. The prior findings were known.
The local plan preceded scoring. Public release follows analysis.

Of 2,930 source marks from the four tags, remove 43 empty intervals and
11 duplicates. The 43 intervals had no clicks. Seven durations were zero
and the other 36 were below 8 × 10⁻¹² s, consistent with floating-point
roundoff. All 43 round to zero milliseconds.
Keep regular search trains (2,182 before time cuts), exclude
694 buzzes. Cut 150 s at either edge once, before shifting. This leaves
at least 28 s for the most extreme shifted clock. The resulting 1,716 RC
starts include those with incomplete positions. Those still block adjacency.

* 182. Of 262 and 330 starts, 248 and 312 have complete positions.
  At zero shift and correction there are 8,203,156 ordered alternating
  triples before time limits. Requiring two positive gaps of at most
  120 s leaves 566. Of those, 521 have all three positions. Three
  match both delay bands, two with mutually disjoint time spans.
* 186. Of 586 and 538 starts, 554 and 482 have positions. The same
  counts are 58,989,280 ordered, 3,865 time-limited, 2,935 located,
  17 matching and 15 disjoint. Both deployments exceed the planned
  support floors of 100 located starts per tag and 100 located triples.

We accept the archive's wearer assignments, separate from the vessel
focal flag. The elapsed times rounded to milliseconds agree with the
printed GMT seconds. This does not measure drift or timing precision.
We have no sample-level check of direct sound, competing peaks, echoes,
masking, detector delay or attachment at each onset. Positions are
reconstructions, including future information. [#401](norway-pair-separation.md)
warns these tags were often far apart. Neither audibility nor proximity
is established. A missing annotation does not establish silence.

## A deliberately generous search

Take a–b–a or b–a–b. Subtract the 3-D chord between positions at each
leg's starts divided by 1,500 m/s from that leg's time gap. Each
remainder must be 0 to 10 seconds inclusive. This is a geometric proxy.
The endpoint is where the potential recipient begins its own train.
Its location when sound arrived could differ. The band and speed are
working assumptions. The search is retrospective after the third mark.

At each shift add **one** correction within ±2 seconds to b throughout
the deployment. One leg gains that time and the other loses it. Each
triple therefore gives an interval of permitted corrections. We round
travel times to microseconds and search the integer microsecond grid
exactly by considering interval endpoints and changes in whether spans
touch. This numerical resolution does not describe the clock accuracy.

Count at most one chain per stretch of time. Choose the earliest finishing
eligible chain, then the earliest finish starting strictly after it, and
repeat. Replacing the first choice of any optimal solution by this
earliest finish never blocks a later interval. Repetition thus gives the
maximum count K. Optimize K over the common correction with ties towards
zero, then the smaller correction. This measures **how many chains fit**.
Even disjoint chains share whales, dives, conditions and selection.

## Observations against the controls

Move all b starts with their positions by each signed integer shift of
20 to 120 s and repeat the entire optimization. Keep event membership
fixed. This preserves each animal's pattern of start intervals and the
scope for selecting a favorable correction. It changes fine inter-tag
timing and may also break shared prey or vessel effects. The 202 nearby
shifts overlap and are dependent. Their ranks are not population p-values.

* 182. **2 vs median 3** (range 0–8). **187/202** shifts did at least
  as well. Both selected chains began on a. The optimum nearest zero
  required no correction. Four triples could fit individually somewhere
  in ±2 s before enforcing a common clock and disjointness.
* 186. **16 vs median 18** (11–29). **165/202** did at least as well.
  Nine selected chains began on a, seven on b. The nearest winning
  correction was +0.084315 s. This is an optimization result, not a
  clock estimate. Twenty-eight triples could fit individually.
* We required an excess over the median and at most 10 ties or wins by
  shifted controls on **each** deployment. Both missed. Removing any one
  UTC hour of starts and rerunning the optimization gave excesses from
  −2 to 0 on 182 and −4 to −1 on 186. Keeping either deployment alone
  therefore retains a miss. No inference about avoidance follows.

**What did skipping buy?** The adjacent-only maxima were 1 and 2, equal
to their control medians. On 186 the correction closest to zero that
gave two adjacent chains was −1.400001 s on tag b. The primary search
allowed intervening starts and chose +0.084315 s. These corrections
maximize different counts and give no independent clock calibration.
Allowing skipped starts necessarily weakens the constraint.
As a post hoc comparison, subtract the adjacent maximum from
the unrestricted maximum separately at every shift, letting each use its
own best correction. The actual increases of 1 and 14 compare with median
increases of 2 and 16. In 192 and 153 shifts respectively the increase
was at least as large. Under the primary optimum itself the adjacent
counts were 1 and 1.

**Two checks by hand.** Source keys 43952 → 49762 → 43981 have two more RC
starts inside their span. Gaps of 51.1 and 44.3 s leave 9.908 and 3.118 s
after propagation. They qualify. In the same deployment, shifting b
by +105 s gives seven chains before clock correction and **eight** with
the fitted +1.434743 s correction, against two at the recorded alignment. In contrast, the #649 example 67132 → 61072 → 67142 allows
only 13.3 s for both legs together. Even the more generous #649 bound
needs 77.53 s. No constant shift lengthens that same outer interval.

## What time reversal can and cannot tell us

Replace each time t by −t, **retaining the position attached to each
mark**, and negate the shift and correction. A feasible triple becomes
the same triple in reverse order. Its two distances swap, its two gaps
swap and its remainders swap. Both legs used the same band. Touching,
nonoverlap and the intervening marks are preserved. Reversal is its own
inverse, so the two maxima are equal. A tie may select another solution.
This proof applies to the symmetric statistic even if true responses are
present. It says nothing about playing a waveform backwards.

To break that symmetry we pre-specified a secondary rule. Does the
return leg leave at least two seconds **less** residual time than the
outbound leg? Compare to at least two seconds more. Reversal exchanges
these two rules. All 1,624 comparisons of maxima matched under reversal
(two deployments, four rules, recorded and 202 shifted alignments).

* Optimizing each directional score separately gave **2 shorter vs 1
  longer** on 182 and **7 vs 10** on 186. Short-minus-long beat only
  141 and 16 shifted differences, below the required 192 of 202.
* A two-second clock correction can move the difference by four seconds.
  Fixing one correction at zero gives 2 vs 0 and 3 vs 7. Fixing it at
  the primary optimum gives 2 vs 0 and 4 vs 8. The two deployments still
  point in opposite directions. These are separate maxima, not partitions
  of the selected chains.

## Other clocks and uncertainty

Each entry gives K against its own shift median, changing one assumption.
The rivals need not be physically realistic. Their purpose is to test
whether the geometric alignment stands out.

* No fitted correction. 2 vs 2 and 15 vs 15.
* Fixed 30 or 38 s per leg. 8 vs 6 and 21 vs 18.
* At 750 m/s. 4 vs 4 and 14 vs 17. At 3,000 m/s. 3 vs 3 and 22 vs 17.
  In particular the 3,000 m/s decoy has a larger excess in both pairs.
* At 1,400 m/s. 4 vs 4 and 16 vs 17. At 1,600 m/s. 2 vs 3 and 16 vs 19.
* Five-second ceiling. 1 vs 1 and 4 vs 8. Twenty seconds. 8 vs 11 and
  39 vs 44.
* Allowing 1 km error per position. 5 vs 5 and 21 vs 24.5. At 5 km.
  12 vs 13 and 49 vs 55. Each leg's band expands by twice the assumed
  error divided by speed at each end. These relaxed counts are outer
  bounds without a joint fit to moving positions.

A synthetic test planted twelve separated returns with one extra search
start inside each chain. All twelve were recovered and no shifted control
or adjacent-only rule recovered one. This is a software check on ideal
data. It gives no sensitivity guarantee for a weak natural effect.

An initial order assertion stopped the first implementation before any
scores were printed. We corrected the sign of the return-leg constraint.
A separate reader and interval dynamic program with haversine chords
matched all 1,624 maxima **and** chosen clock corrections, as well as
the unshifted selection counts. This checks computation on the same data.

**What would change the experiment?** Record a close pair with the
arriving pulse identified on the recipient's tag, clock calibration
external to the candidate replies and continuous movement history.
Before a response, predict whether the listener breaks its existing
search cycle after that arrival more often than before it, controlling
for prior pace, movement and shared activity. An independently observed
arrival supplies a direction that these matched start times alone lack.
