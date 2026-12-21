# T01 · Does a creak mark precede a shorter distance to the source?

2026-12-21 · @sliday with Codex · exploratory

We expect the other two whales to be nearer the marked source two minutes later than their prior movement predicts.
Both companions could follow the same prey or turn during a shared dive.
We predict distance between tags. A change does not tell us which whale moved.
We cannot establish who heard the sound.

We know the clock, the coverage of the source plots and the candidate mark counts.
We read [#344](https://github.com/DenisSergeevitch/whales2human/pull/344) on companion depth
and [#351](https://github.com/DenisSergeevitch/whales2human/pull/351) on ascent after approach.
We have not scored this distance forecast. These records cover one trio on one day.
The marks indicate possible feeding creaks. This is a separate test from social codas.

## Records and clock

- Use the SWSS report (S174G, Figure 5.7.6) and LATTE appendix (S344L, Figure 1) from #344.
  Use the same checksums, pixel template, axis calibration and alignment.
  We infer a common encounter on 11 September 2002. The LATTE appendix lacks the field date.
- Read plotted depths A, B and C and ranges AB, BC and AC every three seconds.
  Reject a range more than 20 m below the absolute depth gap or without both depths.
  Omit a complete triangle if the longest side exceeds the others' sum by more than 20 m.
  Do not fill missing measurements.
- Require the depth-only alignment of #344, upper to lower B, C, A with local seconds equal to LATTE seconds plus 37,732.
  Refit all six permutations and three-second offsets with full clock coverage, using 11:15 through 13:15 inclusive.
  Use mean absolute depth error across the three profiles with equal panel weights.
  The rival excludes offsets within 300 s of the best for that permutation.
  Require pooled depth error below 25 m on 13:16 through 15:30 and at least 20 m better than the rival.
  Otherwise stop at the clock check.

## Decisions

Use local minute boundaries t from 13:16 through 15:28 inclusive.
Use 11:15 through 13:15 separately as a timing check. Allow only marks in the minute from t−120 s through t−60 s, excluding the end.
Keep one flag per panel per minute, regardless of adjacent pixels. Require exactly one marked panel.
No mark does not establish silence. Leave one full minute between the marked interval and the forecast.

Use samples on the clock grid at t−120 s, t and t+120 s.
Require three valid distances at each time. Count missing history and outcomes separately.
Require all three depths at t to reach 50 m for the primary test.
Count one decision per minute. Include both distances from the marked source, with equal weights.
Score mean absolute error against the two measured ranges at t+120 s.

1. Hold each current distance fixed.
2. Derive each horizontal distance as the square root of the squared range minus the squared depth gap.
   Limit the radicand to zero from below. Project each horizontal distance and each depth by half its prior two-minute change.
   Limit each projection at zero. Combine the two projected depths and horizontal distance to obtain predicted range.
3. Reduce both horizontal distances to the marked source by another 20 m before recombination. Stop at zero.
   Keep the same depth forecasts. We expect smaller errors than in both earlier rules.

## Challenges and decision

For specificity score all three edges. Compare the reduction toward the marked source with the same reduction toward each unmarked source.
Average the two alternative errors per minute. Also test a reduction toward all three.
Hold times, ranges and coverage fixed. The sources differ in behavior, so assignments are not exchangeable.

Report the number of sources and minutes, the largest gain and loss, ties, errors by source and gains after deleting each source.
Repeat with clocks shifted by plus or minus 30 s, keeping the marked minute fixed.
Split the primary window into successive 20-minute blocks. Report savings by block and after omitting each block.
Repeat with decisions at least two minutes apart, keeping the first then skipping the next minute.
Check the result without the depth requirement and at a template threshold of 32 instead of 31.
Show the best constant reduction on a 0 to 100 m grid in 1 m increments after scoring as a diagnostic.

Require at least 20 scored minutes, two sources and three blocks for a decision.
Retire the 20 m correction here for nonpositive saving over movement with that support.
For a candidate require at least 5% lower error than movement and an improvement over unchanged ranges.
Require lower error on all edges than the alternatives and positive gains under source and block deletions, clock changes and thinning.
Otherwise call the result inconclusive. The scores cannot provide independent biological replication.
The plots could use later observations. Treat results as retrospective tests of timing, not live forecasts.

## Can timing uncertainty or a smaller correction change the decision?

We set the first rule in `4f05d99a`. We saw 29 decisions with 57.42 m error from movement and 59.05 m after the cue.
We saw individual errors, two examples and the best integer reduction (2 m).
Moving the clock offset down by 30 s reversed the sign. Choosing the other sources still gave lower error.
We keep the first decision. We now ask whether this clock shift changed the sample or changed the result on shared minutes.

1. Use each three-second offset from −30 through +30 s. Keep marks fixed.
   Report both available minutes and the intersection across all 21 offsets.
   At each offset compare 20 m with movement and the other source assignments.
   Check for any offset with a 5% gain and lower all-edge error than the two alternative assignments on average.
2. Bound the best possible error for any fixed horizontal reduction from 0 to 100 m at each offset.
   Use a 0.1 m grid. Changing the reduction by d changes each predicted range by at most d.
   Thus the minimum grid error minus 0.05 m is a lower bound, even after we see the outcomes.
   Report whether a single correction could reach 5% on all offsets. Do not select a new clock.
3. For the primary minutes, count actual decreases greater than 20 m in both, one or neither source distance.
   Count these changes over the two minutes before and after each decision. Compare with the other edge.
   Count cases that lose the two-distance decrease at any tested offset on the shared minutes.
   A decrease can reflect motion by the source or a shared dive. It cannot establish a social approach.

## Did both distances reverse direction?

We saw six two-distance decreases and two that survived every tested clock.
At 14:19, one source distance had decreased by 113 m before the marked minute.
At 15:11, both distances had increased by over 140 m in that earlier window.
All three distances then fell by over 20 m during the forecast. We selected this example after scoring.
This is a check on a trajectory, not another test of forecast skill.

Use the two minutes ending at the start of the marked minute and the two minutes following the decision.
Require increases over 20 m for both source distances before the mark and decreases over 20 m after the decision.
Require the same reversal at all 21 offsets. Count missing history and failures separately.
Check the identical rule for each other tag as the putative source. Also check minutes with no mark or several marks.
Preserve the same depth and range requirements. These comparisons cannot establish silence.

For each survivor, split each change at the fitted clock into vertical and horizontal contributions.
Derive horizontal separation from reported range and the depth difference.
Average each component's effect on range over both orders of substitution.
Report any impossible vertical lengths. Inspect distance trends in the minute before the mark
and in each minute up to the decision. Report when each pair attained its maximum from t−240 to t+120 s.
Check whether the earliest possible cue could precede each maximum at each offset.
Treat missing points and tied peaks as unresolved. We cannot infer who turned or why.

## Can an earlier portion challenge the apparent association?

We found three reversals on the later portion. The panel with the two reversing ranges had a mark in all three.
Two minutes had more than one marked panel. We know the earlier period's aggregate forecast score and clock fit.
We have not counted earlier reversals. These are exploratory checks within one encounter.

Keep the reversal rule and the 21 offsets unchanged. Repeat it for decisions from 11:15 through 13:09.
That leaves room for the four-minute history and two-minute outcome of the later comparison.
Require at least three reversal cases on two tags in this earlier portion to assess consistency.
Any reversal without a mark on that panel refutes perfect coverage in the plot.
Lack of a mark would not establish a silent whale.

In each period group all three mark flags into one vector per fully eligible minute.
Rotate this sequence jointly over the eligible minutes in time order, including zero displacement.
Keep all reversal events and tag labels fixed. Count offsets that cover as many reversals as the original flags.
Compare marks on those tags one and two minutes before and after the chosen mark window as timing controls.
Keep all four steps separate. Rotations preserve the pattern of marks within the eligible sequence,
but can move a mark between dives. The fraction is descriptive and cannot establish causation.
Stop here. Any subsequent claim of transfer needs a new encounter.
