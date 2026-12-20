# T01 · Can we infer current descent from a fast opening?

2026-12-20 · @sliday with Codex · exploratory

We know the [caller results](../discoveries/dive.md), [F04](../theories/failed/dive-state.md)
and the [minute comparisons](phase-plan.md). We saw individual cases and
the later dates. We have no untouched test set. Freeze the following
rule before we assess it outside selected dives.

## Candidate and alternatives

At the fifth click predict that the presumed caller was descending at
≥0.9 m/s before the first click if the first four gaps total under 500 ms.
Predict a lower rate otherwise. Pressure gives us an independent label
for movement. It cannot tell us what the whale meant. We have no assigned
recipient or human message. Neither direction of translation follows.

A fast opening could occur across activities or reflect the voice of
a different whale. The earlier analysis selected dives. This time select
from the annotations without using depth, speed or subsequent dive length.

## Fixed sample

- Use the 12 primary and eight later tags from the minute forecast.
  Keep the two sets apart. Use the same [S06](../SOURCES.md#s06-depth-and-posture)
  filter and release cutoffs. Include all depths.
- Start with [S01](../SOURCES.md#s01-dominica-dialogues) role 1 and
  at least five clicks with four positive gaps. Require a unique
  [S22](../SOURCES.md#s22-retagged-dominica-codas) match on the same tag
  with start difference <1 ms, equal click count and first four gaps
  each within <2 ms. Require Focal 1.0. These labels can share errors.
- Discard claims by two wearers. Look on any other S01 tag that day
  for role 1 with equal click count and all gaps within <2 ms, regardless
  of offset. Remove both claims. This can discard real repeats.
- Require the start at least 60 seconds into the tag record and pressure
  through click five. Exclude another S01 start on this tag from 60 seconds
  before click one through click five inclusive. Use one opening after a
  gap in the annotations, without assuming silence. Also show the wider
  sample without this 60-second separation, excluding competing starts
  from click one through click five. Do not treat repeats as independent.
- Estimate speed from trailing pressure medians at the last samples
  through one and six seconds before click one. Divide their difference
  by five. Use tag and date groups. Do not fit any parameters.

## Criteria and errors

Show hits, false alarms, misses, correct negatives, coverage and dates.
Compare with exchanging fast labels within tag, keeping their number.
Use equal-date accuracy differences and whole-date sign reversals.
Report the range after omitting each date. Require at least 90% precision
and recall on ≥30 openings and ≥5 dates per set for a reliable context cue.
Require ≥5 percentage points above exchange, a positive difference after
each deletion and a one-sided tail ≤0.05. Otherwise abstain from a
reliability claim. A counterexample rejects an exceptionless rule.

Within tag, look for the closest two fast openings on opposite sides
of the speed cutoff, at least 60 seconds apart. Minimize the maximum
absolute difference of the four gaps. Report the two rows and their
speeds. Report the wider sample apart. Do not equate similar openings
with identical calls, voices or meanings.

## After the first comparison

We found a pair whose first four gaps differed by at most 0.7251 ms.
One call had nine clicks and the other had 18. During the independent
check we also saw similar five-click calls. We then counted complete
fast calls of equal length with all gaps less than 2 ms apart, on the
same tag at least 60 seconds apart. We inspected rows 1778 and 1889
for competing marks, agreement between tables, a ±2 s clock shift
and maximum depth through 180 seconds. This is a retrospective example.
