# T02 · Do whales change the gaps inside a call while keeping the beat?

2026-12-20 · @sliday with Codex · exploratory

We expect some wearers to change their opening pattern while keeping their previous period.
We also predict that the preceding voice helps predict the new proportions of the four gaps.
A rival explanation is that both whales follow a common tempo and the wearer repeats its own pattern.

We know [W03](../discoveries/paired-starts.md), [T-88](../theories/failed/third-click.md),
[#8](https://github.com/DenisSergeevitch/whales2human/pull/8),
[#135](https://github.com/DenisSergeevitch/whales2human/pull/135) and
[#152](https://github.com/DenisSergeevitch/whales2human/pull/152).
Our previous local delay test used these starts. We saw individual gaps including rows 2684 and 2687–2689.
We know pulse coverage. We have not scored this test.
We distinguish internal proportions from both call duration and the time between calls.

## Select before calculating changes

Use the [S19A table](../SOURCES.md#s19a-retagged-deployment), one tag per date.
Development uses sw106a, 114b, 119b, 061b, 078a, 085a and 090a.
Use sw091a, 097a, 100b, 103a, 115b, 133a and 134a for a separate check.
These dates include spent observations. No new biological replication.

- Within tag and REC sort by start and CSV row. Count the header as row one.
  B is Focal 1 and Whale 1. A is any explicit nonwearer (Focal 0, Whale other than 1).
  Take three consecutive B starts P, Q, R. Never skip a disputed or short B to make a triple.
  Exclude tied starts or unclear roles from P through R, inclusive.
  Flag duplicate wearer claims across tags of a date when click counts match
  and every gap differs by at most 2 ms. Exclude both claims. Also show counts without this veto.
- Require Q−P and R−Q each in [2,8] seconds. A steady return has absolute period difference ≤0.5 s.
  Count returns outside this tolerance separately. This test begins at R's first click.
  We do not predict whether R starts or infer silence from missing marks.
- A usable opening needs at least five clicks with each of the first four gaps in [15,600] ms.
  Require P's fifth before Q and Q's fifth before R. Record unusable R outcomes.
  Keep longer calls for the opening forecast. Never use R's length or duration as a predictor.
  Use the last A start strictly between Q and R. If absent or unusable, abstain from the partner forecast.
  Require its fifth click at least 100 ms before R. Do not search back for a different A.

## Measure a change in the wearer

Let q be the four opening gaps divided by their sum. Compare Q and R with half the sum
of absolute changes in q. A distance of .10 means that at least 10% of the opening time
would need to move between gaps to turn one pattern into the other.
Report all steady returns, including unchanged ones, and the off-beat comparison.

For a stringent example, require all three calls to have exactly five clicks.
Require R's span to differ by at most 10% of Q's and require a change of at least .10.
Challenge the change by letting each gap in Q and R vary by ±2 ms.
Take the subset of positions whose share increased. Minimize its share for R and maximize it for Q.
Keep the example only if the resulting difference remains at least .10.
Exclude any triple with a click of a different mark in the REC within 2 ms of any of its 15 clicks.

Check continuity with pulse spacing **within** clicks on P, Q and R.
Use the median of at least three positive first-five readings below 65535.
Require three readings within .10 ms of that median.
Require each median within .10 ms of the median of stable, undisputed B calls in other RECs on this tag.
Require at least five reference calls. These checks are retrospective.
Report the strongest examples and all failures of these checks.
Require at least two dates with a surviving example to retain a cross-date observation.
Otherwise keep the evidence limit and the maximum change that survived the other conditions.
Neither pulse consistency nor spacing proves identity.

## Predict R's four proportions

Compare repeating Q, an average of P and Q, and an update one quarter of the way from Q toward A.
Also move the two-call average a quarter toward A. Score the sum of four squared errors.
Give every scored date equal weight. Primary comparison is the Q update against repeating Q.
We need ≥30 forecasts on ≥5 dates per sample. With support retire the update on nonpositive savings.
Require a 5% reduction, improvement over both history baselines, positive savings after omitting any date,
and one-sided sign reversal fraction ≤.05 across dates to retain a candidate.
Otherwise call the result inconclusive.

Rotate whole A vectors within REC among scored cases. Compute expected error over all cyclic offsets.
Require the real update to beat that control. Report how many cues can move.
Report the best possible saving for any common weight from zero to one for both baselines.
Use the quadratic loss identity. The optimum uses the answers and cannot serve as a new forecast.
Check the pulse-consistent subset and off-beat cases separately without tuning.
The pace restriction and rotation cannot exclude shared movement, missed marks, echoes or incorrect labels.

Use `python3 -I experiments/steady_beat.py "$D" --details --later`.
Keep source locators, date results, exclusions and counterexamples.
Check the reconstruction and forecasts with separate implementations.

## What changed after we saw the S19A results?

Among steady returns we saw 8/331 large changes in development and 1/75 later.
None remained among 255 and 57 triples of five-click calls at similar spans.
One example (483, 485, 487) failed because P had six clicks.
Another (1760–1762) failed because R was much shorter.
On 90 forecasts we saved 2.65% against Q by using A, with gains on just one date.
Averaging P and Q beat both. The later check had 24 forecasts.
We keep these results and thresholds. The original prediction remains inconclusive.

### Can we predict the shape by repeating the wearer?

Try a simpler description. At R's first click predict that its four proportions stay
within distance .10 of Q. Do not select by R's eventual duration or exact count.
Use all steady returns with five usable opening clicks.
Count all misses, including calls with more than five clicks.
Require at least 90% hits on each sample with equal date weights and ≥30 returns per sample.
Show the worst date. Compare with equal gaps, with P and, where available, with A.
Report wins and ties by absolute distance. Compare Q against other B openings in the same REC
by averaging over all eligible Q positions except the target row itself and its actual Q.
Keep repeated positions in that historical list once. Use only steady cases with a decoy.
This last comparison is retrospective. It tests proximity against the local repertoire.
Check the score with and without cued cases, and separately for off-beat returns.
We chose this after the S19A counts. Use May as a separate test, with two dates at most.
Do not treat broad accuracy as evidence of turn-specific information if the alternatives tie.

### May, two additional recording dates

We inspected file availability, annotation counts, roles, format and audio coverage.
We know [W03](../discoveries/paired-starts.md), [#48](https://github.com/DenisSergeevitch/whales2human/pull/48)
and [T-88](../theories/failed/third-click.md). We have not scored these tests in May.

Use the 27 [S04](../SOURCES.md#s04-may-recordings) first worksheets.
Omit 140b/27 and 143a/8 for disputed roles and the eight worksheets without focal assignments.
Keep sw140b/11,12,13,14,25 on 20 May 2018 and sw143a/1–7,9 on 23 May.
Reserve sw140a/2,3,15,16 for duplicate detection and an alternate view of May 20.
Use numeric Focal 1 for B, 0 for A. Use one file per REC.
Take the declared number of click times from column E. Count the header as row one.
Apply the same rules for duplicate credits, time limits, scores and changes.
Keep the original S19A pulse check separate. S04 supplies one estimate per call.
Check that each wearer estimate is positive and within .10 ms of the median of at least five
undisputed positive wearer estimates on that tag outside the worksheet.

Independently check the first two clicks in the matching mono FLAC files.
Use [the T-88 windows](third_click_transfer.py) from −1 to +8 ms at 60 kHz.
Subtract the window mean and normalize to unit norm.
Use maximum absolute correlation at lags from −30 through +30 samples with zero padding.
Require ≥.50 within each of P, Q and R and ≥.50 for each of the three between-call medians
over the four first-two combinations. Keep failures in the original score.
For available A require ≥.50 within A and the weakest wearer median to exceed the strongest A-to-wearer median by ≥.10.
Report how many steady returns and forecasts retain this support. This is a retrospective check, not a location.
Confirm individually whether any large change survives the span, pulse, collision and waveform checks.

## What survives a stronger comparison?

We set the May test at `1b15810`. Q hit on 41/41 steady May returns.
We found 28 with waveform support and seven forecasts, two with waveform support for both roles.
On the later S19A dates, the corresponding hits for Q and a same-recording decoy were 99.21% and 99.19%.
The .10 tolerance may hide differences. We will not change it.

On the 90, 24 and seven eligible steady forecasts, R was nearer Q than A in 79, 19 and six cases.
We saw these counts. Check two explanations for that pattern on the same recordings.

1. **Voice or duration?** For each steady forecast compare the distances of R from Q and A.
   Count ties as half a win for Q. Compare absolute differences in log opening span as a second rule.
   Repeat where A and Q spans differ by at most 10% of Q and both have exactly five clicks.
   Check a separate subset with consistent B pulses and a stable A pulse more than .20 ms from Q.
   In May use the two-role waveform check instead. We cannot infer a permanent identity.
2. **Recency or local repertoire?** For the same forecasts, replace Q by each other eligible steady Q
   in this REC, excluding the actual Q and R. Compare the mean distance to R against A.
   Report the same test for P on all forecasts. Use only a second call from the same REC
   with a complete five-click opening for each decoy. Keep one position per row.
   Compare the real A with the other eligible A openings from steady forecasts in this REC.
   Exclude the actual A. Average over those alternatives per target. Report lack of alternatives.

Summarize within each sample, weight dates equally, omit each date in turn and report all ties.
Check the one-sided sign fraction by reversing whole-date differences between mean distances to Q and A.
These are exploratory checks of associations. Neither A nor Q is a random assignment.
Keep the original forecast decision, even if a diagnostic gives a smaller error.

## Challenge the one May case that favors A

Q was nearer on six of seven May forecasts. Total span picked the same winners.
The only exception to Q occurred in `sw143a_Coda_5`, P2, Q4, A6, R7.
Both roles passed the first-two waveform check. The four shapes, spans, roles,
onsets and published pulse estimates are known. The spacing of pulses on the two roles is similar.
We selected this exception after scoring. It cannot confirm matching.

- Use all annotated openings in that file. Rank A6 against every other usable row except R7
  by distance to R7. Keep earlier and later rows separate. Check the nearest preceding and
  following nonwearer and the next two wearer calls. Could another row explain the resemblance?
- Extend the waveform check to all five opening clicks. Use the same windows, lags and cutoffs.
  Use the median of ten pairs within each call and 25 cross pairs between calls.
  Report the weakest wearer comparison, strongest comparison to A and any clipped windows
  (at least one PCM sample at either 16-bit rail).
- For each of the 20 marks pick the largest absolute sample within ±2 ms, ties to the earlier sample.
  Recompute the distances. Also allow an independent ±2 ms per marked gap.
  Bound each normalized share by moving that gap up and the others down, then vice versa.
  Sum the smallest and largest possible absolute differences per share and halve both sums.
  These are conservative bounds. Report whether the preference survives both checks.
  Do not treat agreement as evidence that A caused the change.
