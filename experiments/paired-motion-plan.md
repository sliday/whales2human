# T01 · Does the spacing of a shared call improve a depth forecast?

2026-12-20 · @sliday with Codex · exploratory

At click five on tag B, predict the change in B's depth over the next 20 seconds.
The annotations credit wearer A with the call. B is a possible recipient.
Let h equal the first two gaps divided by the first four gaps in total.
We expect lower forecast error when we add h to movement, activity and opening duration.
We do not predict a coefficient sign. Shared dive phase could explain both the spacing and B's next movement.

We know [F05](../theories/failed/fast-listener.md), the [paired departures](../theories/current/paired-voices.md),
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14),
[#49](https://github.com/DenisSergeevitch/whales2human/pull/49) and
[#112](https://github.com/DenisSergeevitch/whales2human/pull/112).
The [early share test](early-share-plan.md) uses the same fraction to predict another call.
We inspected file coverage, clock matches, role conflicts and overlap counts before this plan.
We found 137 possible events in 19 runs before release checks. We did not score the new models.
These dates include earlier tests. They cannot establish biological replication.

## One observation per shared opening

Use the [S01 dialogues](../SOURCES.md#s01-dominica-dialogues) from Sharma et al. and the Dominica Sperm Whale Project.
Check the credits in [S22](../SOURCES.md#s22-retagged-dominica-codas) from Assayag et al., also called S19A.
Use [S06](../SOURCES.md#s06-depth-and-posture) motion from Jacobs et al., version 2.
Verify both tables and the eight tag files against [the manifest](inputs.sha256).
Use these fixed offsets in seconds, second clock minus first.

| Date | First tag | Second tag | Offset |
| --- | --- | --- | ---: |
| 2014-04-29 | sw119a | sw119b | −1870.1604 |
| 2015-03-19 | sw078a | sw078c | −2466.8383 |
| 2015-03-31 | sw090a | sw090b | −1449.7543 |
| 2015-04-01 | sw091a | sw091b | −2000.2020 |

The first three offsets come from the [anchor study](../theories/current/dive-visibility.md).
For the fourth we took the median of 60 unique links in the busiest one-second offset bin.
Both tables agreed. The two tables disagreed by about 7,446 seconds on sw133a/b. Exclude that pair.
Clocks and role checks use full annotations. These are retrospective eligibility checks.

1. In each table separately, pair openings with four positive gaps.
   Require corresponding gaps to differ by less than 2 ms and aligned starts by at most 0.5 s.
   Keep only pairs unique in both directions. Count matches after displacing the offset by ±1 through ±10 s.
2. Require exactly one S01 wearer credit (Whale 1).
   On each tag require one S22 match in the same REC within 5 ms, using the same gap tolerance.
   Require those two S22 rows to form a unique pair with the same direction (Focal 1 on A and 0 on B).
   Reject another start on either tag from its first through fifth click in either table.
   Count the header as row one. Round times and gaps to nanoseconds before comparisons.
3. Keep one forecast per pair. Require finite pressure, acceleration, pitch, roll and heading on both tags
   from ten seconds before local onset through 60 seconds after local click five, as in the coverage audit.
   Apply the [W02 release limits](departure.py), including the 30 s margin. Report exclusions and missing records.
   Do not infer silence from missing marks.

## Forecast at click five

Use S01 gaps on B for h and natural log opening span in seconds.
Use each tag's own clock for movement. Take depth positive downward at 10 Hz.
Use the trailing five-sample median from [departure.py](departure.py).
Take the last sample strictly before a time. Step forward 200 samples from B's fifth click for the endpoint.
Subtract B's depth at the decision from that endpoint.

- For each tag, take depth and pitch just before local click one, and their changes over the prior two and eight seconds.
  Count local wearer starts in the ten seconds before onset, including the left endpoint.
- Include absolute depth separation before onset, log span and B's depth and pitch changes from onset to decision.
  Fit the same model with h as one extra input.
- Fit ridge regression on all other dates. Standardize on training rows with population standard deviation.
  Use one for zero spread. Minimize summed squared errors plus five times the sum of squared slopes.
  Leave the intercept free. Do not clip predictions. Compare with no depth change and continuing B's two-second speed at decision.

## Tests and limits

Give each date equal weight after averaging squared errors within dates. Report gains as baseline error minus augmented error.
Report each date, the largest errors and results after deleting each date and repeating the entire fit.
Refit with the first event in each run, splitting each pair's time series at gaps over 60 s between successive first-tag starts.
Also repeat on pairs with equal click counts and all gaps within the original tolerance on both views in each table.
As a shared movement check, predict B's depth change minus A's change over the corresponding local 20 s.
Use the same inputs. A's future movement enters only this alternative outcome.

For 999 controls, rotate h in time order within each date and caller direction.
Include zero offsets and leave singleton groups fixed.
Use NumPy default_rng(0), drawing offsets by sorted date and caller tag within each trial.
Refit across dates each time. Report the movable count and (1 + controls at least as good) / 1,000.
These rotations can break links to duration and motion. They cannot randomize a whale's exposure.

Require at least 80 events on four dates, each with at least five events.
With that support retire the update here for nonpositive gain.
For a candidate require at least 5% lower error than the movement model and lower error than both simple forecasts.
Require positive gains after each date deletion and on all three sensitivity checks, and a rotation fraction at most .05.
Otherwise call the result inconclusive. Four dates cannot support a general claim.
We lack independent locations, direct paths, evidence of hearing and independent caller labels.
Even an improved forecast would not establish a reply or translation.

Replay with NumPy and SciPy from the repository root.

```sh
python3 -I experiments/paired_motion.py "$D" --details
```

## Can any linear correction to the speed forecast meet the target here?

We saw the independent replay of the first test at `f1efc73`.
The 137 returns on four dates gave errors of 7.469 m² for speed, 8.590 for history and 9.668 with h.
We know the worst errors and the timing ranges. We keep the original decision.

We now ask whether the regression hid a useful correction to the stronger speed forecast.
Keep its coefficient fixed at one. Use the same events and outcome. Weight dates equally.
Compare three corrections to the predicted change in depth.

1. Fit a constant bias.
2. Fit a constant plus a slope on h. Allow either direction.
3. Fit a constant plus slopes on the first three gap fractions. The fourth equals one minus their sum.

Minimize squared error on the entire sample for each rule.
These scores give the greatest possible savings on these examples, even with access to the outcomes.
Use the constant correction as the reference to isolate the contribution from timing.
Compare with uncorrected speed too. Retain the 5% target.
If the best possible saving falls short, rule out that size of gain for this family on these cases.
Otherwise check whether a fit on the other dates reaches 5% and wins on each date.
Report those forecasts in either case. Use ordinary least squares with equal total weight per training date.
Repeat on first calls per run and on full matches. Show the effect of deleting each date on the full sample bound.
We cannot extend this bound to other populations, nonlinear rules or a different movement forecast.

## Does a surface limit explain the apparent improvement?

We saw 20.21% lower held-out error against the bias correction with all 137 openings.
With 133 full matches, the same correction raised error by 19.80%.
We saw four partial matches. On March 19, rows 1350 and 1501, speed predicted a 7.43 m ascent.
The recipient rose 0.08 m. We suspect that projecting an ascent past the surface helps the gap rule look useful.
We have not checked the depth at this decision or scored a surface limit.

Report the two click counts on each partial match and the result of removing each one before the fits.
Keep the original models. For a separate physical check, limit predicted final depth to at least zero metres.
Apply the limit after prediction to all four held-out rules. Keep measured depth unchanged.
Use B's trailing median at the decision as the initial depth.
Count negative final predictions and report changes to the comparison with the constant bias and with raw speed.
Show the result on all openings and on full matches. No new claim of a positive effect can follow from this check.
