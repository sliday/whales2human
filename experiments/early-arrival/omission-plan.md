# Could unlisted trains change the conclusions?

23 December 2026. Exploratory extension after b6b4133a4, prior to measuring the new
contrasts. First read [the original test](plan.md) and [forward test](forward-plan.md).
We know the original Brier signs by day (+20, −23 May), the cap results, the per-file
totals and second-judge strings in [#1647](../../theories/current/missing-codas.md),
and our a15/b19 overlap. We have not overlaid these finds on the evaluation clocks.
b19 is outside both target panels. Its new leads cannot change a scored row.
Do not use a retrospective coda finder as an online predictor.

* Rebuild the forward searches of [#1647](../missed-codas/find.py) just on the 19
  role-marked launch worksheets. Verify the score ≥0, unscreened count, chronological
  order by (first,last) and [second-judge](../missed-codas/answers.csv) y/p count for
  each against [recordings](../missed-codas/recordings.csv). Use each find's complete
  sequence of 60 kHz peak positions. Keep the corrected answer field, so “s” never
  passes as a new coda. First try all y/p. Then allow all the screened-in candidates,
  including rejected and duplicate possibilities. These pools are finite, outcome-aware
  challenges. We do not know whether the labels are true or who produced these sounds.
* Matched sets. Hold each B history, winner, set, baseline distribution and original
  annotation fixed. Add any subset of the pool as other starts to that worksheet only.
  First insert all accepted, then all y only, then all screened-in. Separately bound
  over *every subset* by relaxing each alternative independently to all its possible
  categories with any subset. Combine this with independent 0 or ±20 ms intervals
  on each first and third mark, for added marks alone and for all marks. Use the
  six-case optimizer from [joint.py](joint.py). Include the corrected answer “s”
  only in the unrestricted all-find challenge. Report the denominator floor, bound
  on residual and on the ratio where defined. Check if the original 50% hurdle
  survives on adjusted and uniform probabilities. A failed relaxation is inconclusive.
* Independent of any finder, a hidden other start can only affect one stream's clocks
  in (a,a+1 s]. Give the adversary any union of k such intervals and allow any upgrades
  O→E/G and E→G there. With everything else fixed bound loss of the residual and
  half margin by weighted coverage. If total old O mass touched in a set is x,
  its cap can rise by at most x/(e+o). In the margin subtract t*x from this charge
  for O mass actually moved, t=0 or 1/2, adding winner charges 1 for E and t for O.
  Charge zero to previous G. Independently bound loss of the excess denominator by
  covered O mass. Use dynamic programming across times within streams, no double
  count, keep left endpoint open. Stop at first uncertified k or 150. For an upper
  witness put one new train 0.5 s before each E winner, gaps .15 and .15 s and
  at most one new train per selected winner, no data-dependent change of duration.
  Use chronological, most recent first, and owner-group-independent greedy loss
  (largest actual margin decrease over remaining choices). Give the best and the
  other results. Check small synthetic cases by exhaustive enumeration. These are
  stress tests, not estimates of the number of missed codas.
* For the 17 forward recordings only, classify each candidate as absent, A or B.
  Reconstruct the complete histories, eligibility and target on the .2 s clock for
  **each assignment**, using the original 20 ms lead for A, no new delay for B,
  and the same fully trained older coefficients, with and without E. Use the two
  losses in the forward plan. Ask if adding any subset with **any source roles**
  can make the transfer improve on 23 May or fail on 20 May. Then allow each
  additional train to shift as a whole by −20, 0 or +20 ms independently of its role
  (seven options including absence). Shifts are discrete probes. For a file that
  would require more than 100,000 scenarios, report the no-shift case and say so.
  Do not move already listed calls. Exclude any shift crossing a file edge. Do not
  discard implausibly close assignments whose inclusion can only weaken a guarantee.
  Use additivity over clips for the exact extrema of each ratio of sums. Find the
  zero of the sum of per-clip optimal margins (gain minus λ times tick count),
  check a realizing assignment and check a direct Cartesian product where tractable.
  Check zero additions against the original predictions. Fixed encounter data only.

## Continuous offsets, follow-up after 05fe6dcc7

The y/p pool had 32 rows on the 19 sheets. On the 17 forecast clips, all 16 screened-in
candidates, including nine y/p, gave opposite Brier signs by day over the three-point
timing probe in every role scenario. No candidate lies within 20 ms of an original B
start or 40 ms of another candidate in its file. Even a ±20 ms shift remains in the
file. This makes a continuous check possible. We know the discrete extrema already.

* Use a separate implementation with the #1810 independent reader, xlrd, rational
  sample positions, and logistic regression fitted afresh by BFGS on the older
  design checked in independent.py. Compare the 17 clips with no additions, then
  recalculate the discrete extrema by conditioning on total eligible ticks and
  adding per-clip attainable sums at each count (no ratio optimizer). Verify both
  daily endpoints and pooled endpoints against the previous routine.
* Hold all original rows fixed. Permit every one of the 16 finds to be absent,
  A, or B with a constant real time shift on the whole train anywhere in ±20 ms.
  For each tick bound eligibility, target and histories with intervals. An onset
  that can cross t is either at/after t or too recent for an eligible tick.
  Hence the latest B in an eligible history is the last one certainly before t.
  Its identity is invariant within a fixed role assignment at that tick. Use lower
  and upper counts, ranges for due status, age, available clicks, last gap and
  categories. When eligible or absent are both possible, allow a zero contribution
  from an omitted tick. Bound the change in squared loss from ranges of logits and
  their difference. Combine conservative bounds at every eligible tick and sum
  by clip. Relax dependence across ticks but keep roles consistent per clip.
  This can lose precision. It does not rely on smooth loss across a label switch.
* The target is the sign in each May arm with a strictly positive number of scored
  ticks and positive pooled gain. Compare bounds to individual discrete checks.
  If the range spans zero, report inconclusive. Scores are floating-point evaluations
  of real-arithmetic inequalities, not interval-certified machine arithmetic.
  The extension is about omissions at these locations only. It cannot repair
  misidentified listed codas, other omissions or dependence within a day.

## Can four hidden trains defeat the May bound? What can an E-only forecast save?

Written after 8eaac0aa6. The first coverage bound gives 4–5 hidden trains in May
and 8–14 in S19A to lose the half-margin. We have seen that all 16 detector finds
together leave the Brier signs intact under continuous offsets. The questions below
are post hoc. Keep the old checks in place.

**Tightening the coverage charge.** Use the independent synthetic derivation
(FRONTIER3). In each set let q be the winner probability, s=e+o, u the total
covered O mass excluding the winner. Put α=1/s−t for s>0 and zero otherwise.
Whenever the winner is E or O and s>q, set δ=q/[s(s−q)], otherwise zero.
At fixed coverage the sharp loss in the independent relaxation is

    αu + I(winner covered) [W + δu]

where W=t(1−q)+eδ for O, 1−oδ for E with s>q and zero otherwise. To see this,
send the covered winner to G and every covered nonwinner O to E. The former
minimizes the winner contribution including the cap for fixed competitors,
the latter keeps the non-G denominator and adds the most possible to the cap.
For an upper charge to the winner replace u in the bracket by the greatest O
mass that can be covered with it in the same budget. Compute that by giving
the winner weight one and the other O their actual probability, then subtract
one. Re-run the global coverage bound for each k up to the first explicit
counterexample or uncertified k. Evaluate t=0 and 1/2. Keep zero-denominator
sets explicit, avoid subtraction of nearly equal masses. Also bound capacity
conditional on any physically ordered third mark by relaxing the duration and
using the fact that no winner can be ready before a missed start. Use the most
favorable ordering to the adversary. A constructive attack is valid only if its
clock, marks and updated labels can be recomputed. A gap between the lower bound
and the best witness must remain a gap.

**Selective repair ceiling.** The .005 absolute reduction used on a different
target in [#1301](../../theories/failed/risk-availability.md) is a design reference,
not a preregistered success criterion here. Suppose H+G is fixed and a new predictor
can alter any tick carrying E but no other forecasts. Even seeing all the outcomes
cannot save more than the total original squared error on E, divided by *all*
eligible ticks. Check this on the two actual forward days and upper bound it over
the same 16-find continuous assignment set. Allow p on E to become exactly y.
Also report the analogous cap if forecasts on E can only increase. These are
ceilings on this particular deployment rule, not on a retrained regression which
may change probabilities on O and G. Do not select a replacement model by May loss.

### Independent four/five verification after d46e7a200

The improved floating-point upper bound 5.153095 is below the May margin 5.185511.
Five constructed additions reduced the ratio to .499413. Verify the gap independently
at t=1/2. Take the actual binary probabilities, renormalize exactly by set, and repeat
with the independently fitted probabilities. Use rational arithmetic and round the
charges UP on a 10^12 scale before a separate end-anchored window recursion. Round
the original excess and margin DOWN per set, with signed rounding. Confirm a
constructive attack with five fixed .15/.15 gap trains beginning .5 s before an E
winner. Check all starts and ends against the file length. Rebuild membership on
every affected alternative from the exact clocks. Show the minimum distance from an
existing mark as a caution, regardless of value. Existence of an artificial attack
does not mean any of these signals was present. No field times in the delivery.

## Does shrinking the update solve the forecast problem?

Post hoc after edea6cb88. The full update helped 20 May and hurt 23 May across
all considered assignments. We know the two retrospective optimal step sizes
(1 and about 0.107 on the original labels). This is a calibration diagnostic,
not a second attempt to pass the original forecast test.

For the two frozen H+G and H+G+E columns p,q, write d=q−p. For each scenario compute
A=2Σd(y−p), B=Σd² on its own eligible ticks. The summed Brier gain at any common
step λ in (0,1] equals λ(A−λB). If a single assignment has A≤0 and B>0 no positive
step is robust on that day. Otherwise bound the largest protected step by the
minimum A/B. Test the listed rows, accepted finds only and all screened-in finds
under absence, A or B, with and without the three-point independent shifts.
No selection of step from May as a deployable model. For a failure identify
the minimum number of new rows and the source labels needed for a witness.
Keep the continuous-offset test of the *full* update separate.

On the unchanged forecast table, split the effect among E ticks into two parts.
The mean term is n_E times [2 mean(d) mean(y−p)−mean(d)²]. The centered remainder
is 2Σ(d−mean d)((y−p)−mean(y−p))−Σ(d−mean d)². Divide each by *all* ticks.
Report unexposed change from the regression refit separately. Check the signs
using a second calculation for the four candidates of 23 May. Keep all negative
and inconclusive results.

### Role plausibility check after the shrinkage calculation

On 23 May, two accepted additions, one A and one B, sufficed to make the initial
slope negative, with or without a clock shift. That witness could assign a faint
or overlapping signal to B. Before examining its sound, independently reconstruct
all May 23 assignments with a fresh BFGS fit and exact cutoffs, including the fourth
screened-in but rejected candidate. Check the negative derivative and the smallest
number of additions. Count the fraction of scenarios with nonpositive slope only
as enumeration, with no probability interpretation.

As a challenge impose two new B eligibility filters, each alone and both. (1) No
overlap of closed first-to-last intervals with any other listed or inserted B
in its clip. (2) No more than 6 dB below the quietest labelled wearer in that
clip, motivated by [#1647](../../theories/current/missing-codas.md). Use the median
click envelope/background from its detector, as in its listed coda comparisons,
choosing the closest detector peak for each listed mark and the actual sequence
of detector peaks for each find. A shift changes membership only, not loudness.
Test all y/p as A, optional A only, all y/p necessarily present with unknown role,
and y/p with both filters. Keep every original label and all originally conflicting
assignments fixed. Do not apply the filters to A. Loudness and timing cannot
validate roles. Prepare whole-file blind passes for independent annotation,
separately from the b19 pilot. Do not publish audio, times or keys.

## Triage before blind review

After 717155304 we know a negative slope is possible on 23 May for three of 27
assignments of the three accepted candidates, and for one of eight if all three
must be present. Neither the 6 dB rule nor excluding overlaps removed all failures.
Test which role information is sufficient. Order findings by the corrected #1647
detector order within sw143a clip 2. No new assumptions on their identity. For
each combination of absent, outside, wearer, record the sign of the linear term
at original times and over the three discrete offsets. Ignore additions rejected
by #1647 for this exercise. Seek a *smallest fixed subset* whose exact roles
determine that sign for all other assignments. Test all subsets, not just the
obvious witnesses. Also examine which one-candidate readings by themselves would
settle the sign. Repeat with the continuous outer bounds for 2(y−p)(q−p),
using both ends of the logit interval and the possible symmetric extremum for
q−p. If any bound straddles zero report that role combination as unresolved.
This diagnostic addresses shrinkage only. No information from it goes into the
blinded listener folders. The roles may not be identifiable by listening.

### Narrower intervals after 197dae722

The continuous outer check left ABA unresolved. Preserve that first result. For
this role pattern only, split each additional A shift at every threshold
t−.8−A1, t−.02−A1 and t−.02−A3 inside [−.02,.02], retaining both endpoints.
The three predicates are right-continuous in the offset. Use the left point on
each piece and the rightmost singleton. Split the single remaining B interval into
closed equal halves when the bound still spans zero, at most 12 levels deep.
Intervals share endpoints, so no boundary value is lost. Reuse fixed tick
contributions outside the 16 s history and .2 s outcome range of every addition.
Independently compare with all discrete choices and a grid of intermediate shifts.
If unresolved, keep that status. Do not use this subdivision to select a new cue.
