# Does blocker spacing track an isolated mark's pulse lag?

Post hoc mechanism check. #2248 traced worksheet links to competing
peaks on Remote/S04 and #2288 did so on nonisolated stereo tag marks.
Nameattrition found 24 fully suppressed and one rank-only miss among
80 selected S07 anchors. Here compare signed offsets and lag agreement
with every other clean anchor in full seconds **outside all 18 selected
PCM components**. The second panel reuses known catalogue recordings.
Neither marks nor their lags provide independent source truth.

Rebuild complete 44.1 kHz component seconds and #2296 exhaustive peak
order exactly as nameattrition. Use globally unique 441-frame cuts
isolated >441 frames against all component anchors, even across second
boundaries. Count hits through rank 13, later matches, no local
maximum and complete suppression within ±88 frames in the second.
Only complete suppression enters blocker analysis. For the strongest
eligible local maximum (earlier ties), take the first earlier greedy
admission within 441 frames. Measure blocker minus original anchor
in signed samples. Count links within 88 frames to every other
catalogue anchor on the component clock, including outside this
second and excluded marks. Count zero, one and several matches.

Compare absolute spacing to the #1399 first maximum of absolute
normalized autocorrelation over 89..220 samples on the original
demeaned [-88,353) mark cut. Use absolute difference in samples
without tuning a match radius. As a dependence diagnostic repeat
using the first maximum of the mean curves of all other globally
unique isolated marks of that clip (including tails), excluding the
query itself. Report absent support. This reduces direct sharing of
the measured interval but cannot remove acoustic selection.

For each panel and lag definition separately, average errors within
component then equally across components. Shuffle lags among supported
suppressed marks within their own dates 9999 times, default_rng seed
2298 reset per comparison, fixed offsets and grouping. Report lower
tail with plus one and number in variable date strata. Also report
signed counts, median spacing, dates and date omissions. Require
lower error than shuffle mean and tail <=.05 in both panels and
both lag controls before pursuing personalized lag agreement.
These shuffles are diagnostics only because recording and clip
structure can affect both quantities. No causal echo claim.
