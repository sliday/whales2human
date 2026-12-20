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
