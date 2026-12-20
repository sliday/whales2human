# T01 · Do fast openings cluster in the first minute of a rapid descent?

2026-12-20 · @sliday with Codex · exploratory

We know the first-minute counts from [#94](https://github.com/DenisSergeevitch/whales2human/pull/94)
and the [comparison with ascent](../theories/current/dive-visibility.md).
We examined the times and depths of the first marks. We know earlier
work on several individual dives. We did not score the next minute for
this comparison. We will not treat the later dates as new observations.

## Competing predictions

If rapid descent suffices, two successive minutes at similar rates on
the same dive should yield similar counts. If the start of descent
matters, we expect more fast openings in the first minute.
Depth, orientation, other whales and annotation effort can change.
A difference for all calls could reflect general activity or coverage.

We compare marks on the same recorder. We include all local roles,
including possible echoes. We lack independent evidence of a caller
or recipient. We use future motion for selection. This is a timing
comparison, not a forecast of another whale's departure.

## Fixed comparison

- Start with the 87 [primary exits](departure-events.csv), the same
  pressure filter, release limits and depth criteria as [#94](departure-plan.md).
  Use the first sample deeper than 10 m as time zero.
  Require no new five-second visit to the top 10 m through 120 seconds.
- Compare [0, 60) and [60, 120) seconds. Compute net depth gain over
  each minute from the samples at 0, 60 and 120 seconds. Divide by 60.
  Require both rates ≥0.9 m/s and an absolute difference ≤0.30 m/s.
  Select whole minutes before counting marks. Exclude short trips and
  report unmatched rates. Use one pair per qualifying tag excursion.
- Count a window once if it contains click five of an [S01](../SOURCES.md#s01-dominica-dialogues)
  opening under 500 ms with four positive gaps. Measure arrival on
  the tag. Report slower fifths, any fifth and any first click.
  Repeat with [S22](../SOURCES.md#s22-retagged-dominica-codas).
  Give counts for dives with any fifth on both sides. A zero means
  no annotation of that type. Do not infer silence.
- Average first minus second proportions across dates with equal weight.
  Use all sign reversals of whole dates for a one-sided comparison.
  Require ≥30 pairs, ≥5 dates, ≥10 percentage points, tail ≤0.05,
  positive differences after each date deletion and a positive S22 result.
  Report an inconclusive result if any condition fails.
- Check all eligible two-minute trips without speed selection, both
  rates ≥0.9 without the difference limit, and the first primary tag
  per date with the original limits. Compare minutes two and three
  with the same speed limits between them on trips through 180 seconds.
  Move both annotation clocks by ±2 seconds in separate checks.
  Assess duplicates on the three [linked tag pairs](../theories/current/dive-visibility.md#did-another-tag-pick-up-a-missing-call).
  Flag exits within 60 seconds after alignment. Show a 120-second check.
- Repeat the fixed comparison on the 43 later exits outside `sw133a`.
  Keep the extra tags `sw103a`, `sw114a` and both `sw133a` clocks
  separate. Use the actual sample rate in each [S06](../SOURCES.md#s06-depth-and-posture) file.
  No training or tuning. Have a second analyst reconstruct the rows.

We distinguish the fast count from a claim about tempo. To support a
specific change in tempo, require ≥10 pairs with fifths in both minutes
across ≥5 dates. Apply the same difference and sign criteria to those
pairs. Treat this subset as descriptive because it conditions on later calls.

## Follow-up after the two-minute result

We found 14 fast first minutes and 18 fast second minutes on 81 dives.
Thirteen had both. On the later dates we found seven, nine and seven.
The predicted first-minute excess failed. We saw counts for minutes
two and three and produced individual timelines. We did not score the
forecast below. This new question is exploratory.

Can we forecast another annotated fast opening after a full minute's gap?
Does knowing the tempo help beyond knowing that a call started?

- Begin with all departures from a five-second visit to the top 10 m.
  At 60 seconds require ≥0.9 m/s net descent over the first minute.
  Require at least 120 seconds of prior sensor history before departure.
  Exclude a new five-second shallow visit completed by forecast time.
  Require sensor coverage through 180 seconds for evaluation.
  Do not require a later depth, later speed or the original 100 m target.
- At 60 seconds predict a fast fifth in [120, 180) seconds if one
  arrived in [0, 60). Compare with a constant negative forecast and
  a positive forecast after any first click in [0, 60). Also compare
  with any fifth. Count each forecast once. Report false alarms and
  misses. Check clock shifts of ±2 seconds on the primary data.
- For a movement comparison, exchange the fast forecast within tag and
  first-minute speed class (below 1.3 m/s or at least that fast).
  We chose the split after seeing rates in the first test.
  Keep the number of alarms per class. Calculate expected correct
  predictions exactly. This assumption cannot control changes in activity.
- Compare accuracy by date. Give dates equal weight. For each comparison
  require ≥5 percentage points gain, one-sided whole-date sign reversals
  ≤0.05 and positive gain after each date deletion. Require ≥30 forecasts
  on ≥5 dates and the same direction in S22. Require success against
  both activity controls before crediting tempo. Check the first tag
  per date. Retain all comparisons and report the later dates apart.
  No tuning or training. Do not infer hearing, silence or a response.
