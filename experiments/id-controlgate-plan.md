# Does the weakest of seven picked peaks help screen proposed partitions?

Exploratory follow-up by @alitsvin. [#2250](https://github.com/alitsvin/whales2human/blob/e2c82a3e93ff47d822f1b5714f639b2a309c0853/experiments/id-emptysearch.md)
already measured proposal counts on same-file intervals without worksheet
marks. [#2249](https://github.com/DenisSergeevitch/whales2human/pull/2249)
changed peak selection using individual preceding RMS levels. [#1477](id-detector.md)
used local MAD to screen detections before grouping. Here the original
proposals and all seven peak positions are fixed. A group with one weak
peak relative to its whole window may be unreliable. The strongest rival
is recording activity, duration or channel rather than grouping accuracy.
No silence assumption, caller, recipient, behavior or attribution claim.

## Fixed panel

Replay #2250 on its 388 matched Remote and 146 matched S04 pairs.
Keep only its issued proposals (opposite-panel cutoffs .6386461593711293
Remote and .7195215232941661 S04). Retain clipped inputs. #2250 outcomes
and [#2247](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer.md)
accuracy are known. Classify issues for evaluation only as unmarked,
exact original or other original. Use #2247 search-stage correct credit,
requiring all seven within 2 ms and exact worksheet partition on two
rows. Unmarked controls have unknown content and no correctness label.
Report missed and wrong original splits separately where available.

Use raw channel one. Within each stored inclusive context filter the
entire waveform with SciPy fourth-order Butterworth bandpass 3–20 kHz,
SOS forward and backward as in #2247. Verify published picks by absolute
local maxima (find_peaks defaults), excluding the outer 20 ms at both
ends, descending amplitude, earlier ties, requiring >10 ms separation.
At the end of each context score the smallest absolute filtered amplitude
among those seven divided by median absolute filtered amplitude over
the entire context, including filter margins. Give zero on zero median
and count. Do not select or tune a cutoff.

## Equal volume

Within panel and stored day group, pool originals and controls together,
irrespective of file, pairing and outcome. Keep half the total issued
weight by largest ratio, compare with largest published grouping score
and uniform half weight. Split cutoff ties fractionally. Batch ranking
only. Of 396 Remote proposals 19 of 23 day groups have both sides.
Only one of two S04 days has both among 79 proposals, making S04
descriptive. Filename proxy groups need not be distinct dates.

Show category totals retained and lost including baseline abstentions,
day counts, each Remote day omission, both S04 dates and file contributions.
Check concentration by repeating the half-weight comparison within each
file. To favor ratio require fewer control proposals, more exact originals
and no more other original proposals than confidence and uniform retention
on Remote, persisting against confidence after each day omission.
A smaller unmarked burden alongside more incorrect original groupings
fails this joint criterion. No inference from reused intervals as if
independent. Verify allocation and input hashes independently.
