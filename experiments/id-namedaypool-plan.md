# Local diagnostic of expanded per-second search on catalogue crops

Exploratory after namefour 5f9bc8a39 found the one-per-second component
budget infeasible. #2173 used named seven-mark groups, #2175 searched
known endpoints, and tagfour applied an aggregate cap on a different
recording. Here allocate four or 13 independently within every whole
second. This changes the budget. No name or caller inference.

## Freeze before joining annotations

Use the full 257-second namefour grid over 173 labelled #2144 PCM
components. Merge all labelled 44.1 kHz PCM16 mono crops by exact
clock offsets and byte agreement. Start at the earliest labelled
sample. Use every complete half-open second. Context is 882 samples
on both sides with reflection at missing edges, including any real
partial tail. Fourth-order 3–20 kHz Butterworth SOS forward/backward.
Take default find_peaks of absolute filtered pressure inside the
second, descending height with earlier ties, greedy spacing strictly
above 441 samples. Freeze 13 picks, also score their first four.
Keep clipping (raw core reaches .999), flag short lists, no
replacement. Do not access catalogue IDs or reference times in
selection, or compare amplitude between seconds.

## Outcomes

Rebuild namefour clean marks by excluding all repeated 441-frame
window IDs and any mark within 441 frames of another anchor in the
component. Keep original name multiplicity before exclusions. Match
the unique nearest same-second original mark within 88 frames
inclusive. No match, ties or an excluded nearest anchor give no
credit. Report their counts separately. Distinct credited marks are
required. Score at least two matches of each of exactly two names
within the 38 eligible seconds and 21 with prior support. This
is a ceiling conditional on the frozen ranks and matching rule.

For each second group the two highest peaks versus ranks three and
four. Classify hierarchically as too few picks, other than two
original names, insufficient clean support, unmatched or ambiguous,
unbalanced, balanced with wrong pairing, or exact homogeneous pairs
with distinct labels in either order. Include all 257 seconds.
Report per date, and counts of distinct components. Diagnose accidental
overlap by shifting all reference times circularly within the second
by round(j*44100/101) samples, j=1..100, retaining their original
eligibility flags. Keep the same linear matching rule. Report mean
shifted credits per budget as a geometry check only. No unmarked
peak is necessarily noise. No adjustment of ranks or eligibility.
