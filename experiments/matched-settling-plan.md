# Does joint settling survive matching on both animals' recent movement?

T02 · @eugeneasib with OpenAI Codex · 22 December 2026. Local plan, written
before new movement comparisons. Exploratory, not an independent replication.
We know the full #1112 report (17/51, 8 and 12 shifted, +31.25 percentage
points with equal day weights, +8.33 without April 1), including wider shifts.
#429, #454, #488, #1063, #1112 inform the design. Reuse S19A and S06 exactly
as in #1112. No training, no unseen date. Treat each recording day as one
unit including all simultaneous S01/S19A views. Some animals may recur.
No biological identification, attention or direct-path claim.

## Fixed sample and primary question

Replay recount_quiet.select with its SHA-256 pins, attachment limits,
breaks, unshifted coda clocks, and 30 s safety buffer. One selected matched
pair is one event, local t=ceil(10*TsTo). Keep all 51 event anchors for
exclusion even if some cannot be scored. Use local elapsed time on both
tags. Selection uses the complete pattern retrospectively. It cannot be
made live at click one. Compare with #1112 as a reproduction.

On each device take the mean absolute adjacent pitch change (19 differences
in 20 samples) in [-2,0) and [2,4) relative to local first click. Joint
settling means BOTH post values <0.80 times their own pre values. The
alternative is a shared swimming cycle already under way, including
regression after a period of high activity. Predict more joint settling at
the marked cue than at comparable nearby times.

## Controls selected without outcome values

For each cue shift BOTH local anchors by the same integer seconds, from
-120 through +120 inclusive, retaining times at least 8 s from every
selected cue on both tags (compare sample indices). These are comparison
times, not certified silence. Use complete finite pitch (radians), depth p
and three-axis tag A over [-10,4) at each anchor. Do not span a known step
between case and control. For each of the two tags match exactly on phase
from the least-squares slope of p against seconds on [-4,0): below -0.3,
above +0.3 m/s or other. Require mean depth in that block within 15 m and
mean pitch within 20 degrees. Rank by summed squared differences for both
tags of the following six features divided by the stated scales:

* mean depth, slope and mean pitch in [-4,0), scales 10 m, 0.3 m/s, 10 degrees
* log mean absolute pitch increment in each of [-4,-2), [-2,0), and log RMS
  length of successive 3-D acceleration increments in [-2,0), scale ln(2)
  each. Use natural logs with a 1e-10 floor on inputs.

Break ties by absolute then signed shift. Greedily take up to three
controls separated from one another by >=8 s. Require at least one.
Reuse across sets is possible. Record balance and control overlap.
Average controls within event, events within date, then dates equally.
Retain eligible events only, report all exclusions. Compare minimum and
maximum gains after leaving each day out. Need all four days and >=26
events for a verdict, else inadequate support. The candidate must gain
>=10 percentage points overall AND after deleting any single date, with
positive gain on at least 3 dates. Otherwise retire this robustness claim.
A pass remains exploratory. No independent-call p values. Report the full
day spread. Provide an exact one-sided date sign-flip reference over
nonzero differences, conditional on independent symmetric day effects only.

## Planned challenges and secondary measures (cannot rescue a miss)

* Report the raw and matched joint trajectory using [-2,0) as reference
  for [0,2), [2,4), and [-4,-2) for earlier change relative to [-6,-4).
  Also report the direct pre-onset drop [-4,-2) to [-2,0) and #1112's
  [-6,-4) to [-2,0). Describe resolution, do not date a causal onset.
  Pre-matching can constrain early measures.
* Apply the same 0.8 rule in both tags to SD of the acceleration norm
  (population SD) and RMS length of successive 3-D A increments. Count
  simultaneous passes of pitch and both measures. They are related proxies
  of movement and sensor motion, not independent confirmations or speed.
* For structure compare the matched gain when both first-to-fifth spans
  are <0.5 s versus both >=0.5 s, and for exactly five versus more clicks.
  Report discrepancies. Compare only within days with both classes.
  Require >=3 such days with >=3 of each per day before interpreting.
* Keep controls fixed and move each device by -1, 0, +1 sample in all
  combinations. Also show nearest-only and a close-match subset retaining
  only selected controls with all 12 standardized gaps <=1 in absolute
  value, dropping empty cases. Report #1112 shifts on the main subset.
* Separate implementation to check matches and day totals. Retain all
  scores. With uncertain sources and filtering, earlier and later windows
  cannot establish whether the wearers heard anything or kept still to hear.
