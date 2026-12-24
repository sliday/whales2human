# Does the higher-scoring query change when membership reverses?

Exploratory @alitsvin check after #2540. Audioabsent d9db9feeb
keeps one gallery and compares a member to an outsider. Audiofalsewinner
conditions on their common prediction. Audioswap 0f8f79b53 changed
three-name trained rosters for one query. Here hold two later clips
and one earlier distractor fixed while switching which of those
two labels has an earlier example. A constant query preference
cannot produce a correct reversal. No true source or listener claim.

Use all frozen audioabsent duration and nested unmixed comparisons.
Each orientation already requires four distinct components, the
archive-wide 2 ms screen, common rhythm and counts, four or more
detections spaced ≥486 samples and duration ratio ≤1.10. Join to
the reverse member/outsider clip pair on the same later date with
identical earlier date and identical third-label reference clip.
Require five distinct PCM components and joint duration max/min
≤1.10 across all five. No cross-date borrowing or relaxed alternative.
Enumerate each combination once, sorting the query labels ascending.

Report support by filter, date and label, and after deleting each
date or name from every role. Compute maximum PCM-disjoint sets and
maximum simultaneous disjoint query days by binary packing at zero
relative MIP gap. As in audioabsent, fewer than two simultaneously
disjoint query dates stops the panel at support. Otherwise use frozen
maximum profile cosine, closest mean click dB level, and absolute
cosine gap comparisons. Credit both strict wins as correct reversal,
both losses as reverse error, one win as constant preference, any
tie within 1e-12 separately. Record both directions of constant
preference. Report raw counts and means with equal query dates,
then equal exact query pairs within date, then equal admissible
reference triples per query pair. Bound raw correct reversals across
maximum disjoint packs. Require more correct than reverse errors and
more correct than both baselines after every supported omission,
flag absent support. This tests query preference, without inferring
independent validation, rejection thresholds or caller identity.
