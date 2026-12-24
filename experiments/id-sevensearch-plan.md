# What breaks when all seven times have to be found in the audio?

[#1477](id-detector.md) and [#1508](id-transfer.md) detect four-mark
interleavings. [#1561](id-stitch.md) uses six supplied times. Here
keep the [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172)
67 components fixed. Apply both frozen #2167 gates to seven peaks
selected without individual timing hints. The crop count, exact number
seven and approximate endpoints are privileged information. This
tests a bounded search on familiar recordings. #1395/#1399 matched
detected peaks to catalogue patterns to construct the anchors. Thus
reference times are acoustically selected and not independent truth.

## Fixed inputs and search

The timing audit found continuous PCM from 100 ms before to 100 ms
after the target span in every component. Reconstruct one shared
44.1 kHz PCM array from all labelled crops using #2144 offsets.
Require byte agreement on every intersection and gap-free coverage.
No switching based on mark identity. Search on the common component
clock from first time rounded down to a 50 ms grid minus 25 ms to
last time rounded up to that grid plus 25 ms, inclusive. Use 1,102
samples for the 25 ms margin and 882 further samples per side for
filter context. Only extract these bounds from the two endpoints.

Give the search only the resulting audio and constant margin.
Fourth-order Butterworth bandpass 3–20 kHz, forward and backward,
then absolute local maxima. Greedy strongest first with earlier
samples winning ties, require >441 samples from every earlier pick.
Stop at seven. No threshold, no model rescoring of candidates,
no changing the search interval or replacing clipped trials. Flag
new clipping. Fewer than seven or constant signal cuts force abstention.

## Frozen assessment

Pair to the seven reference anchors within 88 samples (about 2 ms),
also report 44 and 176 sample diagnostics. Distinct targets and
detections are >441 samples apart. Count matching marks, all seven
matched, missing and extra picks. Distinguish extra picks near other
#2144 marks from unlinked peaks. Unknown peaks are not proven noise.

Use #2172 raw PCM cuts and frozen S04 and Remote logistic models.
Reproduce all reference probabilities and decisions before comparison.
Primary success requires a proposal on a two-row trial, all seven
marks matched and exact row grouping. Every proposal on an incomplete
set fails this target even if real sounds were found. Count proposals,
single-row calls, precision and two-row recovery on all 67 trials,
each date and each date omission. Report the 62 single-crop cases
and the 35 two-row cases separately. No catalogue scoring.

For each original correct proposal partition losses into composition
(any unmatched reference), timing (complete seven but shifted cuts
lose the proposal or grouping) and retained. Count new correct proposals
separately. Also move just the matched anchors to their detected
positions while leaving unmatched anchors in place to diagnose jitter
with membership held fixed. This is a retrospective oracle. No
selection changes. Flag failure to preserve at least 80% of original
correct proposals or to keep proposal errors at or below 10%, with no
claim of validated safety. No identity or source attribution.
