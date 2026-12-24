# Does an isolated spectral winner survive removal of the event?

Post hoc stress test of hydrocontext. #2151 and #2155 already
removed a single linked candidate. #2154 considered unlinked
queries and shifted times. #2156 compared neighboring peaks.
Here exclude a full detector separation around the expected event,
then replace the pool with a nonoverlapping minute from the same
recorder pairing. Prior peak normalization is the candidate method,
raw spectrum the comparator and earlier background a diagnostic.
Known performance on the intact windows motivates this challenge.

Use all 949 A queries and the frozen hydrocontext detector,
features, normalization and test ranges. Keep six later windows
and three next windows separate. For every A query at frame q
remove every B candidate within 2400 frames inclusive of q plus
48 times the fixed offset in ms (+5 for device 9, +6 for 11,
−304 for 15). This 50 ms interval on each side equals detector
spacing and exceeds the 3 ms link tolerance. Verify removal of
all fixed and local time links. Report originally fixed-linked and
unlinked separately. The former allow a direct removal check.

Also replace B with the next chronological minute among the three
available for this same device pair, wrapping at the end. Use
each file's own prior normalization. Equalize sizes between this
replacement and the masked original by retaining m, the smaller
count, in each. For n ordered peak times retain zero-based index
floor((j+0.5)n/m) for j=0..m−1. Also report the full masked case.
Do not consult spectra or query timing for this subsampling.

Rank by cosine distance. With at least three remaining candidates
and positive second distance, issue only for (second-best)/second
strictly above 0.20457400070136805, where the numerator means
second distance minus best distance. Otherwise refuse. No new
thresholds or matched issuance. Count offers and refusals per
date, stage and file, with distinct winning B counts. Recheck
intact spectra and raw linked deletions when exactly one was
removed. Multiple queries reuse candidates and files. Any offer
after replacement is wrong for exact event retrieval. For masking
this is relative to the clock reference. Compare prior peaks with
raw without claiming calibration, identity or biological source.
