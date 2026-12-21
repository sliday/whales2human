# T01 · Do whales turn together after an opening with shorter late gaps?

21 December 2026 · @sliday with Codex · exploratory

We expect more simultaneous turns in the same direction when the last two gaps are short relative to the first two.
The alternative is that both whales keep their prior pace or share a dive or a stroke cycle.
We predict movement of the pair. Even a positive result cannot identify which whale led.

We know the [depth results](../theories/failed/vertical-gap.md) on these four dates and the source and clock disputes.
We checked field availability and decision times. We have not scored this turn measure.
Other analysts tested [alignment](https://github.com/DenisSergeevitch/whales2human/pull/90),
[turn direction](https://github.com/DenisSergeevitch/whales2human/pull/309)
and [accelerating openings](https://github.com/DenisSergeevitch/whales2human/pull/341).
We compare the same five turns at matched and mismatched seconds.
The animals can turn together without facing the same way. These tags do not establish distance or travel direction.

## One observation

Reuse the [selection and clocks](paired-motion-plan.md#one-observation-per-shared-opening) for 137 shared openings.
Use [S01](../SOURCES.md#s01-dominica-dialogues) with [S22](../SOURCES.md#s22-retagged-dominica-codas) to assign A as possible caller and B as possible recipient.
At click five on B, transfer that instant to A with the fixed offset. Do not wait for A's fifth click.
On each [S06](../SOURCES.md#s06-depth-and-posture) tag take the last sample strictly before that instant as index zero.
Require finite pressure, pitch, roll, heading and acceleration from −15 to +7 seconds inclusive on both tags.
Report missing windows. We use future coverage and full marks for eligibility alone.
The 10 Hz records and partial annotations cannot establish direct arrival, hearing, silence or source identity.

## One outcome

Use the horizontal components of the forward axis, cos(pitch) times (cos(heading), sin(heading)).
At each endpoint average the last five samples including the endpoint. Do not normalize.
For each second compute 100 times the signed determinant of its two mean vectors, start then end.
This unitless score discounts steep pitch and cancels any constant heading offset on either tag.
Count one-sample heading changes above 90° after wrapping to ±180° over the full 22 seconds.
Also count forecasts with absolute pitch at or above 60° on either tag during the outcome, including the first trailing window.
Repeat on the remainder as a diagnostic. Future pitch cannot select a live forecast.

Use endpoints +1 through +6 seconds. This gives five one-second turns per whale after the decision.
For two turns x and y, count sign(xy) times the smaller absolute score.
Average these values for coincident seconds, then subtract the average across all 20 unequal pairs.
Call the difference C. A positive C means closer timing of turns in the same direction relative to these other pairings.
Constant turns and a motionless partner give zero. Staggered turns can give negative C.
Report each mean and C by date. This comparison preserves each whale's five movements.

## Forecast at click five

Compare zero, the previous C, and a ridge forecast from movement, shared conditions and opening duration.
Use endpoints −5 through zero for the previous C. Include the following inputs.

- For A then B use the five prior signed scores in order and their mean absolute value.
  Add depth and pitch at zero, their changes since −5 seconds and the count of wearer starts in the ten seconds before zero.
  Use the paired analysis's filtered depth and raw pitch. Count S01 starts in the half-open interval before the exact decision.
  Omit the current opening on both tags.
- Add previous C, absolute depth difference at zero and the natural log of B's first four gaps combined in seconds.

Add one cue h, the first two gaps on B divided by the combined first four.
Use the [paired ridge fit](paired_motion.py) with penalty five, training means and population deviations.
Hold out each date in turn. Average squared errors within dates and give dates equal weight.
Report error saved against movement, all date scores, the signs of the fitted cue coefficients and the largest benefit and cost.
Count overlapping outcome windows on a common clock across both caller roles.

## Challenges and decision

1. Rotate h within date and caller in the original event order. Use 999 draws as in the paired analysis, seed zero.
   Count savings at least as large as observed. Include the original in numerator and denominator.
2. Repeat after omitting each date and refitting. Also use only full matches and only the first opening of each [run](paired-motion-plan.md).
   Check all events with A's sample index shifted by −5 and +5 samples, including its inputs and activity clock.
3. Use a placebo decision nine seconds earlier on both tags. Recompute all motion and activity inputs there.
   Keep the same duration and h as future labels. Test the five seconds ending three seconds before the real decision.
   Compare the date-balanced mean of C before and after the opening. The placebo is a retrospective association.
4. Require 80 openings on at least three dates for the primary comparison. Require at least 15 runs for the run check.
   Retire the forecast on this sample if h adds no saving against movement or fails to beat zero.
   For a candidate require at least 5% lower error than movement and a win over both simple alternatives.
   Require a positive coefficient on each fold, positive savings on three dates, all deletions, both subsets and both clock shifts.
   Require a rotation fraction below .05 and higher percentage savings than on the placebo.
   Require positive mean C after the call and a higher mean than before. Call other results inconclusive.

Check the event times and key scores with a separate implementation. Preserve misses and earlier tests.
No clock setting or coverage check creates an independent encounter. A new claim needs independent dates.

## Can four partial matches explain the change of sign?

We set the primary test in `1760df7d`. We saw all aggregate checks, slopes, and the largest benefit and cost.
Adding h reduced error by 2.46% against movement but lost to zero. All four training coefficients were negative.
We saw a 5.37% increase on full matches. The four partial matches and the prior depth results are known.
We retain the failed primary decision. This exploratory check concerns the cause of the score difference.

Use the same folds and each date's mean squared error. Compare these four combinations.

1. Train and score on all eligible openings in their respective dates.
2. Leave partial matches out of the score alone.
3. Leave partial matches out of training alone.
4. Leave them out of both.

Average the effect of each exclusion over the two orders of exclusion. Report the two contributions to lost saving.
Remove each partial match in turn from both fitting and scoring and repeat.
Print the four S01 row pairs and their original errors. Compare the largest influence with all other single removals.
Keep dates separate. Count the improvements, losses and ties.
Check the result after keeping one call per nonoverlapping six-second window, in decision order on the first tag.
These are checks of influence, not reasons to select a new subset or change the forecast.

## Did the influential case stand out after the opening?

We found the largest change from removing [rows 1350 and 1501](../theories/failed/speed-correction.md).
The saving changed from +0.05004 to −0.04437. At this opening we saw C of +2.151 and h of 0.409.
We know the overall earlier control and the other analysts computed individual values.
We selected this case after scoring. It cannot provide a new test of translation.

Use the original earlier window from −8 to −3 seconds and the original outcome from +1 to +6 seconds.
Verify that both first clicks follow the earlier window. Keep the two five-second sequences unchanged on B.
Compare the aligned score, the unequal score and C before and after, shifting A by each integer sample from −5 to +5.
Report the five signed scores on both tags at the nominal clock and the contribution of each matched second to C.
Report the largest absolute pitch and wrapped heading step for each window, including the first five samples.
We require positive C after the opening and an increase over the earlier window at all eleven settings to call this contrast stable.
This clock check does not establish that the sounds caused a turn.

For these two rows alone, separate the effect on training from the effect on scoring as above.
Report the saving for each held date with and without this opening in training.
Do not tune the forecast further. New evidence requires other encounters.

## Did those turns start before the first click?

We saw a stable contrast in this one selected case. Both tags gave negative scores in seconds +1 to +2 and +2 to +3.
We have not located the start of that trend. The earlier comparison ended three seconds before the decision.
Use these same signed one-second scores on each tag at 0.1 s intervals.
From the endpoint at +2 s, walk back to the earliest endpoint in the uninterrupted negative stretch.
Search down to −8 s and report censoring if necessary. Repeat for all eleven offsets.
Compare the endpoint with that tag's own first click and the forecast time.
Report the last signed score ending before each local first click, with the score ending before the decision.
An earlier negative endpoint shows that a change in that direction preceded the cue on that record.
A later endpoint cannot establish when the animal began to turn or why.
Keep this chronology separate from the forecast decision.
