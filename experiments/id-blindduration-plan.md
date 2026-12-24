# Does the paired acoustic comparison have matched rhythm support?

Local follow-up to blindwithin after seeing its unmatched results.
#1414 compared selected labels on held dates. #2200 removed query
types from training. The S01 verification study paired timing bundles.
Here retain the exact historical forecasts and blindwithin's disjoint
query components and audit comparison support before scoring.

For each of the six dates use its same two known labels. Require
distinct original single-clip PCM components. Match equal numbers
of mapped anchors, the same catalogue type and positive marked
durations with twice the absolute difference divided by their sum
at most 0.10. Count all equal strings, but exclude NOISE and blank
types from the primary comparison because they need not represent
the same rhythm. Do not vary the tolerance.

Report candidate links, distinct clips on both sides, and maximum
disjoint matching sizes by date at each filter. A link is a possible
draw, never a new independent observation. For a descriptive test
require at least four eligible dates, two different label pairs,
and at least two dates with two disjoint comparisons each. Require
at least one eligible date outside 5560/5561. Otherwise stop after
the support audit and retain no new prediction scores.

If supported, use one uniformly drawn eligible link per date,
computing expected credit for the correct assignment versus the
swap from the frozen acoustic and duration log scores. Same
1e-10 half-credit ties as blindwithin, equal date and equal pair
means, delete each evaluation date and each pair. Require acoustic
advantage overall and on eligible omissions. No caller attribution.
