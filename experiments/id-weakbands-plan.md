# Does an alignment chosen in one spectral half survive the other?

Post hoc after #2323, weakclock and hydroblindweak. #2155 ranked
full-band candidates, bandagreement compared spectral partitions
on annotated quartets or larger sets and weakveto tests reciprocal
ranking. Here choose a single weak candidate and integer offset in
one band and evaluate waveform correlation at exactly that offset in
the complementary band. Same 638 queries and B pools. Full-band
detection means the two views are dependent.

## Freeze before timing

Split each already filtered 20–55 s stream by real FFT projection
onto [3,11.5) and [11.5,20] kHz. No per-cut spectral filtering.
Use 480-sample A cuts and every B center with the same 289 offsets
as hydroblindweak. Maximize absolute Pearson correlation in the
lower half across all candidates and offsets. Break exact ties by
earlier B candidate then earlier displacement. Evaluate absolute
Pearson in the upper half at that same candidate and displacement
only. Repeat high to low. Never use clocks or held scores to choose.

Repeat with B from the other later minute of the same device pair.
Check both full lists and equal-length lists truncated to the earliest
common number of B candidates in the two minutes. No tuning. Save
all frozen choices before checking labels.

## Comparisons

Primary measure is mean held-band score difference between real
and wrong minutes across all queries (query means within file,
file means within date). Report same-size controls and omissions.
Evaluate fixed ±144-sample timing on detected B centers without
applying the selected offset. Report all, original below-cutoff,
and the retained fraction of the original 29 May hits. Compare to
the four shifted references (±250 and ±500 ms) and wrong-minute
centers. For time-linked winners show held-band excess against the
same A at B positions shifted by those four intervals with the
original displacement fixed. The same shift control on all queries
diagnoses spectral selection even without a link. No new alignment.
Require positive held-band difference versus wrong minutes at both
pool sizes and temporal hits above all shifted and wrong-minute
counts on both dates and supported file omissions for transfer.
No attribution of physical source or statistical independence.
