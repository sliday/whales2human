# Does spectral pairing concentrate on the detected pulse?

Follow-up to #2216, whose temporal partners beat other peaks in their
block 66.67% and 64.73% of the time on the two BLE AMAR panels. Its
controls displaced only the time predictions, changing the candidate
sets. [Wave twin](wave-twin/plan.md) shifted both cuts on a Hawaiian
array using two-event contrasts. #2189 studied delays on one receiver
and #2191 compared late tails to other clicks. Here move both cuts
around each fixed AMAR pair and also subtract its local background
spectrum. No silent baseline, source, identity or species is assumed.

Use all original aligned competitive queries from #2216 at b3f995307,
793 on six transfer dates and 2,711 on four automatic-only interior
dates. Keep the two panels separate, no timing-screen files, no new
pairing or changing candidate membership. Header and timing audit
shows complete 8 ms cuts with ±8 ms offsets at every mark. Closest
paired-mark spacing is 195 and 192 samples respectively. The dense
detector has a 192-sample exclusion distance. An adjacent cut can
still overlap the vicinity of a different peak.

Use channel 2, #1622's 12 centered log-power bands, Hann 128 samples
at 16 kHz, and the same #2216 Euclidean rank, half ties, fractional
top-one, nearest other B competitor by original time. Evaluate center
and both nonoverlapping immediate flanks (±128 samples) with no
recentering. Fourth feature is center minus the arithmetic mean of
both flank vectors per receiver per mark. Require matching original
per-query ranks at center. Average queries per block, blocks per
file, files per day and days equally.

Flag each flank if its 128 samples overlap any other dense #1615
channel 2 peak's 128-sample cut on that recorder, even when the peak
did not qualify for the sparse stream. Report prevalence, and as a
sensitivity check keep original query scores and all candidates but
summarize rows where neither side of the paired query has any flag.
Never remove a flagged alternative. Nearby unresolved arrivals,
reflection tails, level and selection on a peak can affect all scores.

Require center rank to exceed each flank by five percentage points
and remain ahead of each after every day omission. Require subtracted
rank above 0.5 after every omission and the same directional checks
on unflagged queries in aggregate. Report raw and nearest scores and
top-one recovery for each condition, including unsuccessful checks.
Apply separately on both panels, no pooling or adjustment of offsets.
