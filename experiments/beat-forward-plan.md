# T02 · Can the beat predict the next search click?

22 December 2026 · @sliday with Codex · exploratory

We know the full results of [#1171](../theories/current/side-by-side.md) by @lemonleks.
The estimated shift was about two milliseconds. One September minute supplied over a third of the excess.
We have not yet scored the forward comparison. The earlier team measured phase between two clicks of A.
We ask whether we can use past clicks of A to improve the next interval on B beyond B's recent pace.
Shared activity, misassignment, echoes and a short run of drifting pace could produce apparent alignment.

## Data and clock audit

Use only the [derived tracks](beat-pace-trains.txt) at `8f13f38fc`, SHA-256 `50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398`.
Use the frozen [S08 inventory](beat-clicks.md5) and [track description](beat-pace-plan.md). Do not combine other views.
Each row below covers all retained directions on the same NOAA array, including any earlier uses by F01, #55, #74, #433 and #1090.

| UTC start | Detection | Minutes | Split within each minute |
| --- | --- | ---: | --- |
| 2017-07-16 03:30 | 53 | 117 | fit first 30 s, score next 30 s |
| 2017-09-18 19:06 | 287 and 291 | 270 | same |
| 2017-10-28 17:38 | 264 and 266 | 277 | same |
| 2017-07-31 23:08 | 121 and 123 | 235 | development in #1171, absent here |

No untouched encounter. Keep each date intact for uncertainty. Tracks are local directions on a 50 kHz array, not tags or known individuals.
The tracker used intersensor delay and dropped short tracks. It can miss clicks, split or merge sources.
Use integer 10 μs ticks and the last completed ten-second bin for direction, never the current bin.
We cannot check direct paths, masking, filter delay, receiver distance or the time at B from these summaries.
Array arrival order cannot establish arrival at a whale. Claim only a forecast on anonymous tracks, conditional on extraction.

## Decisions and exclusions

- Use fixed 60 s periods from each file origin. At a retained B click, predict the next retained B interval.
  At that instant require 18 or more clicks so far on both tracks and all five latest completed intervals on each track within 25% of their own median.
  Require each median in [0.3, 2] s. Use inclusive bounds throughout unless stated otherwise.
- On A use the most recent click at or before B. Require its age from 15 ms to 1.25 times A's median.
  Require separate track IDs. Both directions must exist in the preceding completed bin and differ by at least 0.5 ms.
  Exclude possible copies if at least ten of the last twelve corresponding intervals differ by at most 1.5 ms, aligned at the two latest clicks.
  Record missing next B clicks as unknown. Do not select by the future phase, direction, length or later activity.
- Predict B's interval by the average of its most recent interval and its five-interval median.
  Let y be the observed interval minus this forecast in ms, capped to [−50, 50] for loss and calibration.
  Thus we test short timing corrections. Count capped errors and report uncapped absolute error separately.
- Phase is 2π times A's age divided by its median. Put cosine and sine in X.
  Fit one model per ordered pair per minute. Require 12 qualifying first-half decisions with targets strictly before the midpoint.
  Center both columns on the fit means. Fit w = (X′X + 20 I)⁻¹ X′y.
  In the second half use the same centers and predict correction Xw. Keep all qualifying decisions, even if a target lies outside the minute.
  Do not fit on the test half. Check that withholding later clicks leaves earlier predictions unchanged.

## Comparison

For each B decision average squared losses across qualifying A forecasts, then average decisions within dates and give dates equal weight.
Compare with zero correction. Gain = 1 minus the ratio of these two mean losses.
Report partner counts, shared targets, ties, misses, date deletion and the largest single minute's contribution.
Call the timing forecast useful here only with at least 1% gain, improvement on all three dates and a win over both displaced comparisons.
Require at least 1,000 distinct scored B decisions on each date. Otherwise abstain for support.
Retire this forecast if it loses overall or even the best global scale and phase rotation cannot reach 1%. Other results are inconclusive.

Challenge the rule without changing the primary score.

1. Compute an optimistic ceiling. Allow a common rescaling and rotation chosen on the test outcomes.
   Project y on the correction and its quadrature (rotate w by 90 degrees), with the same weights and no intercept.
   Also allow separate coefficients per date. These are diagnostic upper bounds for this family only.
2. Repeat with all A times moved by +120 s and −120 s, including their direction bins, within the same recording.
   Rebuild both halves and retain the ID exclusion. These controls can change coverage and do not estimate a causal effect.
3. Repeat with a minimum 100 ms A age and 1 ms direction difference together. Also check the last B interval and the median alone as references.
4. Plant a coherent 2 ms and 5 ms cosine in the capped residual on both halves of each qualifying pair.
   Add after capping without changing tracks. Use 100 independent uniform phase draws per pair-minute with NumPy seed 20261222.
   Report the median gain and fraction above 1%. These artificial targets are local to each pair. They measure sensitivity only.

Use Python 3.12 and NumPy. Run `python3 -IB experiments/beat_forward.py --details` to print the decisions, errors and summary.
Rebuild the primary selection and scores independently. Record differences and preserve failures.

## Track selection check before scoring

We found an additional full-track screen in [the upstream loader](beat_pace.py).
It keeps only tracks with a beat window or a pace bin. Eighteen past clicks alone do not ensure that a track appears.
Keep the planned comparison conditional on that published list.
Repeat with a sufficient past-only certificate on both A and B at each decision, including calibration.
Require five regular intervals starting in a single ten-second bin on that track.
For each such interval require the five subsequent intervals that enter its centered median to have finished by decision time.
Use the upstream strict 0.3–2 s and 25% tests on integer ticks. Truncate the centered window at track start.
Stop using that track until this condition first holds. It then qualifies regardless of future marks.
We knew the input fields, track counts and screening code. We had not computed the new forecasts.

Use half-open windows and provide separate missing-target counts.
For each artificial experiment use cosine of the observed phase plus a random angle constant in that ordered pair-minute.
Keep the original calibration and test case sets. Refit the correction to the augmented calibration responses.

## Array clock check

Before the forward results we found irregular integer start times in the October file list.
The extraction uses the integer seconds of the filenames. The rows have no subsecond clock corrections.
Repeat the main score with October minutes 40–43, 220–223 and 226–228 removed (zero-based).
These cover the three irregular steps and neighboring minutes.
Do not infer continuous audio or an online detector. Filtering and detection can use later samples.

## A different prediction after the support check

The local model had just 84, 97 and 43 distinct test decisions.
We saw the published results, the first scores from the independent calculation and the selection counts.
We must abstain on the pair-specific prediction. We will not tune its thresholds.

Instead ask whether a **common function of phase at the array** can improve timing on a different date.
Different path delays could cancel a real effect, so this question is narrower than whether whales affect each other.
Use all eligible decisions throughout each date, including the first halves, without requiring a pair-specific fit.
Use the earlier track certificate on both tracks and all other original phase screens.
Keep the same capped target and give each B decision one vote split over qualifying A tracks.
List unknown targets separately. The date split groups all tracks and microphones.

- Train a weighted least squares model on two dates and predict the third. Weight the two training dates equally.
  Include a constant, B's and A's five-gap median intervals in seconds and B's latest three intervals minus B's median, each capped at ±50 ms.
  This captures the previous click's prediction advantage and shared pace. Add cosine and sine of the current extrapolated phase and refit.
  Repeat for all three choices of held date. Predict the same bounded residual y as before.
- Score the reduction in mean squared loss relative to this fitted history model.
  Keep the original 1%, 1,000 distinct decisions per date, all-date improvement and both displaced comparison requirements.
  Repeat with the strict timing and direction screen and after excluding the October clock breaks, including from training.
  Report losses, individual errors, date omissions and the largest minute's contribution.
- For an optimistic check allow a separate intercept, amplitude and phase offset on each held date.
  Fit to the history model's held errors on that date. Bound how much adding those three terms could improve that forecast on those decisions.
  Also report the phase-only ceiling without the intercept. Label both as in-sample diagnostics.
- Repeat synthetic checks with one common angle across all tracks and dates per draw for 2 and 5 ms, 100 angles with seed 20261222.
  Refit both models on their training dates. These are observability checks conditional on the extracted phase, not simulations of the audio or propagation.
  Check results with a second implementation. All results remain exploratory on the three previously studied encounters.

## Missing endings and a more flexible phase rule after scoring

On 16,002 distinct B decisions the shared model increased mean squared loss by 0.002%.
We saw the individual errors and shifts, and the per-date intercept plus sinusoid could save at most 0.218% overall.
On another 173 eligible decisions the track ended. We cannot infer a missed click or silence.
We add two diagnostic questions. Keep the primary results and 1% criterion.

1. Could unknown targets reverse the decision? Freeze both history and phase coefficients from the original training dates.
   Include every eligible B decision, regardless of a later mark, and recompute date and partner weights.
   For each unknown B let its bounded residual range independently over [−50, 50] ms, shared across all of its partners.
   Bound the reduction in mean squared loss for these fixed forecasts over all such completions.
   At a proposed fractional gain g minimize and maximize full loss minus (1−g) times history loss.
   For one B this is a quadratic. Check endpoints and any interior stationary point. Find the limiting gains by bisection.
   The bound does not cover missing earlier clicks, retraining or unobserved tracks.
2. On the observed decisions allow any additive correction by phase octant instead of one sinusoid.
   Start at zero, wrap at one cycle, use left-closed bins and fit separately on each scored date.
   Minimize loss in each cell by its weighted mean history error. Report that optimistic gain, and repeat with 16 equal bins.
   These fits use the answers. They bound the specified bins, not arbitrary responses or other phase origins.

## Final sensitivity after the completion bounds

The upper limit with unknown targets was 0.05923%. The original date omissions dropped evaluation dates without refitting.
Following the [review guide](../.agents/skills/scientific-critical-thinking/SKILL.md), repeat all three omissions with refitting.
Train on one remaining date and evaluate the other in both directions. Keep all original weights and feature screens.
Report unknown targets by phase quadrant, counted per partner forecast since partners can represent different phases on the same B decision.
These are post hoc checks on the same observations.
