# A second check after the first score

23 December 2026 UTC. Retain all original results. On the stereo date the
correction lost 40.72 deg² on eight cases. Only one improved, line 110,
one of three incomplete annotations. Its first zero gap follows the
first-second prefix. In the Bahamas the no-call correction gained 19.48
deg² over damped momentum but lost to straight. On the other tag dates
only nine had a score, and one had no qualifying pre-turn. The original
simulation required nine wins and failed by construction. No change to
the biological prediction, endpoints or original gates. New checks:

## Can we measure sensitivity without an impossible gate?

Compare the *correct* and *opposite* side rules on the same trials.
For an active pre-turn (|p| ≥3) one rule subtracts 5 sign(p) degrees from
history and the other does nothing. Their midpoint is the automatic
reversal rule. If not crossing the wrap boundary, the difference of
their squared errors divided by 10 is the signed residual about that
midpoint. Use the wrapped residual itself, bound its influence to ±15°
(three intended corrections), multiply by the assigned side, and average
over active pre-turns per date, then equally over informative dates.

Run simulations on precisely the first model's held-out movement residuals.
No new optional tags. Keep eight informative days if confirmed. Use
one-sided exact group sign flips, inclusive upper fraction ≤.05, all
2^D flips, on the above bounded score. This is a calibration for randomized
sides only. Never treat a natural side as randomly assigned. Use
default_rng(20261223), 2,000 draws per scenario, in order 0, .5, 1
response probability, and 0 then .2 sign error within each. Draw an
independent uniform sign per active row, a uniform vector to choose the
10° interventions on away turns as in PLAN, and a uniform vector for
independent sign errors. Remove inactive rows before these draws.
Show false positives and recovery, plus a hard null of a uniform
10° return against p on every active trial regardless of side. Do not
use the new check to decide a biological result on the one stereo day.

## Can geometry alone create an apparent response?

On the same S185B geometry subtract the straight forecast and recheck
a 5° correction from straight on separating cases, with and without a
10° response. Also report how many cases would clear a hypothetical
2 m per-point error radius. Keep the unmodified score.

Use another source only for a geometric artifact check. The published
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
tables from @abarsegov's #1254, #1256 and #1522 hold passive acoustic track
bearings, with range smoothed across time. No directional coda or wearer
is identified. The source uses whole-file linking, a ≥5° two-track screen
and a copy screen. Work in angles only to avoid using estimates of range
in the forecast. All days already examined by the project. The 60 s
season and 30 s heading windows stay separate. Both windows and pair
lists are pinned. No fitting, no holdout. Already read the published
shared-course and neighbour results, column definitions and inventory.
We have not computed this comparison.

For every directed listed pair and recorded B window j with observed A
and B at j−1 and j, compute the wrapped signed bearing of A minus B in
degrees as seen from the recorder. Require 15° to 165° absolute difference
at both times, same sign s. Count B as moving away in projection if
s times its wrapped angular change is negative, and require absolute
separation to increase. Neither condition establishes range change.
Require B at j+1 and j+2 for outcome, reporting losses separately.
Score s times the angular change of B over j→j+1 and j+1→j+2 in
degrees per window. The former shares an endpoint with selection,
the latter does not. A positive value points toward A in projection.
Average over opportunities within calendar date then over dates, never
weight days by number of pairs. Show number of recordings, dates,
between-date bootstrap 95% interval (10,000 resamples, seed 500
reset per panel) and leave-one-date ranges. No causal inference from a lag
difference since there can be real curvature and interpolation.

Inject instrument error only, without changing any underlying motion.
Start again from complete four-window cases with both unperturbed angular
gaps between 16 and 164° and same sign. For each add both possible signs
of 0.25° error to B at j (a stress, not a measured error). Reapply the
away and increasing-gap gates to each copy. Compare the selected pair's
immediate outcome using this same perturbed midpoint versus an independent
equally likely ±0.25° midpoint in scoring only, integrated over both
signs. They refer to the exact same movement and selections. Average
as above. This isolates error shared by the selection and response
calculation. The difference is an artifact by construction. Check the
difference directly by counting dates' one-sign and two-sign admissions.
This diagnostic never estimates real sensor error. An applied remedy
is to guard the side and separation with error bounds and obtain the
turn from an independent sensor or a disjoint time window.
