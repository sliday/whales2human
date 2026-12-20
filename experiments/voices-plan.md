# Do these five clicks tell us who called?

2026-12-20 · @sliday with Codex · exploratory · [T01](../theories/current/dive-intention.md)

We know [earlier timing results](../theories/failed/descent-phase.md),
the three [clock offsets](../theories/current/dive-visibility.md),
five paired exits and the example of rows 2184 and 2472 in
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14).
We read [Gero, Whitehead and Rendell](https://doi.org/10.1098/rsos.150372)
and counted dates, labels and call lengths. We did not score the tests below.
We cannot infer what a whale understands from a correct label.

## Individual timing or a shared repertoire?

We expect the timing of five-click calls to help identify an individual
within a social unit across dates. A shared repertoire, encounter or
tempo could give the same impression.

- Use [S01 DominicaCodas.csv](../SOURCES.md#s01-dominica-dialogues)
  through 2012. Use exact five-click calls, four positive gaps,
  and a four-digit IDN other than 0000 or 9999. Treat the labels as
  provisional. Count exclusions. Do not use pulse intervals within clicks.
- At the annotated end of a call, choose between two known members
  of the same unit who each have eligible calls on the test date
  and at least one other date. This is a retrospective identification
  test with known candidates. No receiver response or future action.
- Hold out the entire calendar date. For each candidate take the mean
  of the four gaps on each other date, then average the daily vectors.
  Predict the nearer vector by sum of absolute differences. Use the same
  method on total duration alone and on four gaps divided by their sum.
  Normalize each call before averaging. Give ties half credit.
- Average within each label in a pair, then across both labels, pairs
  within a date and dates. Count reused calls once for coverage.
  Compare with 50% and with total duration. Give per-date scores,
  single-date and single-unit omissions. Hold out calendar years as
  a sensitivity check. Check the two published types 5R1 and 1+1+3
  separately, including training. Those labels use the corpus.
- Test the primary score with 1,999 permutations. Within each unit and
  date shuffle whole bundles of calls between the labels present.
  Refit all folds. Use Python Random(1701), ordered unit/date groups
  and sorted IDs. Count ties with the observed value within 1e-10.
  Add one to numerator and denominator. Require ≥10 dates, ≥2 units,
  ≥60% accuracy, a one-sided fraction ≤0.05 and >50% after each
  date or unit omission. Require a five-point gain over duration to
  credit the four gaps beyond tempo. Otherwise withhold that claim.
- Keep later [S22](../SOURCES.md#s22-retagged-dominica-codas) tag
  records separate. Ask if at least two older candidate labels in one
  unit recur on a single newer date. Count potential comparisons.
  Do not treat a second copy of the same label as independent evidence.

## Coordination and contact at departure

We know that several exits overlap. Two tags may record one emission.
Test the specific idea that paired fast marks reflect a prompt exchange.
This is a case audit on selected dives, not a population test.

- Use all 87 pressure-defined [#94 exits](departure-events.csv) and
  the three linked pairs. Use the previous median second-minus-first
  offsets. Flag pairs within 60 seconds, then 120 as a check.
  Use the later exit as zero on a shared clock. For an isolated exit
  use that exit. Require [S06](../SOURCES.md#s06-depth-and-posture)
  coverage on both tags from −60 through +70 seconds.
  Report extrapolation outside the span of the clock anchors.
- In [0,60) count fast fifths on each recorder. Keep all roles.
  For each first-tag fast fifth look for one second-tag fast fifth
  in this window. Require start residual ≤0.5 seconds and differences
  <2 ms in each of four positive gaps. Require one-to-one links.
  A strict link also needs equal length and differences <2 ms for
  every gap. Compare with offsets displaced by ±1 through ±10 s,
  holding the selected windows fixed. Shift the window by ±2 s.
  Repeat with S22. Compare paired departures with isolated ones.
- A contact candidate needs a shared fast opening with one wearer
  and one explicit nonwearer credit. Take the earliest such opening
  per event. On each tag take the first subsequent start after click
  five within eight seconds. Require the same unique four-gap match,
  reversed credits and agreement across tables. Flag competing starts
  during the cue, unresolved marks and differences in full length.
  Report prior movement of both wearers from six to one seconds before
  the opening. Do not call a shared emission or a missing mark a reply.
- Require at least one unambiguous reversal in both tables to retain
  even a case candidate. Examine its timing, echo and role alternatives.
  Two recording dates cannot establish that the whales exchanged a
  message. Do not infer simultaneous departures from two microphones.

## After the primary identification test

We observed 66.94% for the raw gaps, 64.14% for duration and 74.25%
for normalized gaps. The raw gain over duration missed five points.
We saw 82.81% within 5R1 and 56.94% within 1+1+3 on different subsets.
We found one later same-unit pair on 10 April 2015. We know the counts
and two conflicting starts. We have not scored that pair.

- Compare a repertoire rule on the original choices. Learn the fraction
  of each candidate's five-click calls in each published type on other
  dates. Average fractions across training dates per candidate. Choose
  the more likely caller for the observed type. Count ties as half.
  The published types use the corpus. Treat this as a diagnostic only.
- Check the three gap rules with at least two training dates per
  candidate. Also train on earlier dates alone, with one or more
  earlier dates per candidate. Report losses of coverage.
- Apply all three original gap rules to the one later pair. Train only on
  the older records. Use S22 focal marks with positive gaps on `sw100a`
  and `sw100b`. Exclude competing starts on the tag during each call
  and possible double credits with all four gaps within 2 ms on the
  other tag. Also report all 71 marks. Show performance by label,
  and count repeated calls after a gap of at least 60 seconds from any
  preceding marked start. One date cannot confirm transfer.
- Keep the original result. No threshold changes. We cannot assign
  individual identity to a later nonfocal mark from the deployment name.

## Remove knowledge of the two names

The type control scored 77.17%. On the one later pair, raw gaps
scored 60.25% after exclusions. We knew which two animals to compare.
We now know older labels, later unit membership and recurrence.
We did not score the full roster. This stress test addresses an obstacle
to using the two-choice result outside the recordings.

- For each social unit, learn one profile for each older IDN with five
  valid clicks on at least two dates. Use all such labels regardless
  of later presence. Use a known unit as side information, never a
  tag name or later caller list. Fix the profiles through 2012.
- On all S22 focal five-click rows with valid four-digit labels,
  positive gaps and a known unit, remove competing starts through the
  last click and double credits as above. Exclude both claims for an
  equal-length focal match on another tag that day with all gaps <2 ms
  apart. Exclude unspecified labels including 9999. Count exclusions.
- Require two or more reference labels in the unit. Count the rest
  as unsupported. Evaluate unseen labels from supported units as a
  separate test of false recognition. Do not silently drop them.
- Use raw gaps, duration and normalized gaps as before. Give equal
  credit to tied nearest candidates. For the raw rule also abstain
  unless a unique winner has at most half the distance of the runner-up.
  Report a uniform choice and the most frequent label by training
  call count as baselines. Split ties. Show per-date and pooled results.
- Call the selective rule reliable only if it answers at least half the
  supported calls, achieves ≥90% precision, rejects ≥90% of unseen-label
  calls and has at least five dates each with known and unseen examples.
  Treat a missing group as inconclusive. Keep errors and abstentions.
  No further changes to the profiles, thresholds or test set.
