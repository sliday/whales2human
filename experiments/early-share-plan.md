# T02 · Does an unexpected change in the other opening predict a small shift?

2026-12-20 · @sliday with Codex · exploratory

We know the [steady returns](../theories/failed/steady-beat.md), their four gaps and the
[delay results](../theories/failed/late-return.md). We chose this test after those results.
We did not score the new model. These dates cannot confirm an independent prediction.

At the first click of the wearer's return R, predict the fraction of the opening before click three.
Call that fraction h. Divide the sum of the first two gaps by the sum of all four gaps.
We expect a larger fraction after the other voice A allocates more time than expected to its first two gaps.
The rival explanation is shared pace, activity and movement. A common stretch of all gaps leaves h unchanged.

## Cases

Reuse [the selection rules](steady-beat-plan.md) and [code](steady_beat.py) for the 90 development
and 24 later steady forecasts with a cue. P and Q precede R on the wearer. Score one result per R.
Use [S19A](../SOURCES.md#s19a-retagged-deployment) labels and [S06](../SOURCES.md#s06-depth-and-posture) motion.
We know the role labels and duplicate flags from the full annotations.
Require five usable opening clicks, without limits on the final count or total duration.
Use the last A between Q and R. Its fifth click must precede R by at least 100 ms.
Keep the original exclusions and report unusable returns and missing motion.
Exclude 133a for its [clock disagreement](../theories/failed/fast-departure.md). Omit May for lack of paired motion.
Use [the delay study](late_return.py) for sensor times and release cuts.

## Predictions

Use the same inputs X for two ridge regressions. Predict h(R) minus h(Q) and h(A).

- Include h(P), h(Q), natural log spans in seconds for P, Q and A, and the intervals Q−P, R−Q and R−A.
- Count A and wearer starts in the same recording from ten seconds before A, inclusive, up to A, exclusive.
- Use depth, pitch and their changes since two seconds earlier.
  Take the last sample strictly before A and step back by the rounded number of samples in two seconds.
  Exclude incomplete or nonfinite windows. Repeat with the cutoff one second earlier.

Standardize each feature on training rows with population standard deviation. Use one for zero spread.
Minimize the sum of squared errors with penalty 5 on each standardized coefficient. Leave the intercept free.
Hold out each development date in turn. Fit once on all development dates for the later check.
Do not clip forecasts. Use the same cases for these comparisons.

1. Repeat Q or take the mean of P and Q.
2. Add the fitted change to h(Q). This is the baseline.
3. Add 10% of the difference between observed and fitted h(A) to that baseline.

## Decision

Average squared errors within dates. Give each date equal weight. Require 30 cases across five dates per sample.
Retire the update for nonpositive savings against the baseline with enough support.
For a candidate require a 5% reduction, a win against both simple rules and positive savings after each date omission.
Require a one-sided fraction at most .05 among all sign reversals of date savings. Otherwise report an inconclusive result.
Report the best weight from zero to one after scoring as an upper bound on this linear rule.

Compare A with other eligible A calls in the same recording within 10% of its span.
Exclude any donor that shares a P, Q or R row with the target or uses the same A.
Keep X fixed. Substitute the donor's h(A) only. Average over donors per target and then over dates.
Report unavailable controls. Later donors cannot serve as forecasts.

Repeat development without 061b before fitting. Inspect the held-out errors where Q finished before A
and no Q or A opening clicks coincide within 2 ms. Check the subset with consistent wearer pulses
and an A pulse more than .20 ms from Q. Show the largest benefit and cost with row numbers.
Keep these controls separate from the primary decision.

We lack independent source positions, direct paths and travel times. We cannot establish hearing or intent.
We predict spacing after R starts. We cannot infer a decision to respond or translate a call.
