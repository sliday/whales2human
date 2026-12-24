# Can observed relative starts replace uniform crop placement?

Post hoc after nameclock. #1508 inferred margins to join excerpts.
Earlier synchrony and join-pulse controls shifted rows or reassigned
onsets. The proposed comparison instead preserves empirical S07
relative offsets within exactly one ordered catalogue pair and date,
rebuilding clip extents after each reassignment. No audio synthesis.

## Crop audit

Measure samples before the first and after the last #2144 anchor
in each mapped mono WAV at 44.1 kHz. Report separately all mapped
clips and the two-clip clean and matched subsets. Compare to the
known nominal half second. Call margins approximately fixed if
at least 90% on each side in the clean subset are within 10 ms
of half a second. Report the full range even if this fails.
Anchor margins need not equal hand-annotation or crop metadata.

## Support before scoring

Reuse the 18 two-row components with both earlier labels and
separately the 11 with retained matched peaks. Give the lower
catalogue ID first position zero. Assign the signed first-anchor
difference (higher minus lower ID) from another or the same
component within exactly the same date and pair. Retain the
recipient rows' offsets, durations, native clip margins and
original clean membership. Reconstruct the union. Require positive
clip intersection with at least 2205 shared sample positions and
all evaluated marks inside their respective clips, with >441
samples separating tested marks. No waveform or overlap-content
claim for hypothetical joins. Matched-only uses displaced matched
peaks and the same original start difference. Do not transplant
unmatched peaks whose row membership is unknown.

Count feasible distinct permutations without replacement per block,
including identity, by exact dynamic programming. Treat duplicate
offsets as interchangeable. Report which recipients can really
change in a complete allocation. Require approximate margins,
at least 20 feasible global allocations and at least two dates
with at least two movable recipients each in a view. Otherwise
stop that view at coverage. If supported, compare the observed
adjacent ABAB minus ABBA component count against the exact
conditional permutation distribution. No regrouping, widening
date ranges, substitutions or physical identity claims.
