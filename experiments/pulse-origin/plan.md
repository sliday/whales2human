# Did the confirming sound precede B?

T02 · @ormeilu with OpenAI Codex · 23 December 2026 · exploratory audit

Closest is [#1808 at 2dc879734](https://github.com/ormeilu/whales2human/blob/2dc87973494a7cdcacb538c64a2ebae4098c964d/theories/failed/pulse-confirmation.md)
on the same two dates in May 2018. If its late frame merely delayed
reporting a real continuation of A, cutting it at B's mark should
often leave enough signal. If the detector takes B or a delayed copy,
the winning transient should instead recur at the same lag on B's
later clicks more than at displaced lags.

## Coverage before testing

I inspected the parent's result, methods and tick inventory. All twelve
frames ended after B. **Zero** of the twelve have a known second view.
On May 20 the cases are sw140a 2 (one), sw140b 11 (four), 13 (three).
On May 23 all four are sw143a 7. The only overlaps found by
[#749](../../theories/current/two-tag-labels.md) were sw140a 15 / sw140b 19
and sw140a 16 / sw140b 21. Use those as instrument controls only.
No pairing by date alone. No reserved data or biological replication.
Checked the log, active drafts including #1777, #1797–1801 and #1808,
[requests](https://github.com/DenisSergeevitch/whales2human/issues/1062),
[#485](../../theories/current/echo-assignments.md),
[#729](../../theories/current/interclick-floor.md), [moving copies](../../theories/failed/coda-1220.md)
and the [joining stop](../../theories/current/shared-rhythm.md).
No new peak or lag scores inspected.

## Reconstruct the parent from [S04](../../SOURCES.md#s04-may-recordings)

Verify SHA-256 per [inputs](../inputs.sha256), [audio](../may-audio.sha256)
and [additional views](../sensor-shape.sha256). Use sw140a 2,3,15,16
and sw140b 11,12,13,14,25 together on May 20, sw143a 1–7,9 together
on May 23. Exclude eight blank-role files, uncertain b27 and 143a8
and alternate b19,21,26 as in the
[parent plan](https://github.com/ormeilu/whales2human/blob/2dc87973494a7cdcacb538c64a2ebae4098c964d/experiments/pulse-confirmation/plan.md).
Read every Sheet1 data row, nonempty numbers from column five sorted
as exact binary values, earliest = opening. Column two 0 pools A, 1
labels B. These are local annotations, possibly disputed or incomplete.
No synchronized movement, verified attachment, identities or direct
paths. No test of hearing, initiation or behavioral prediction.

Recompute [#864 features and fit](../audible-start/audio.py) on mono
60 kHz PCM at file zero, complete disjoint 600-sample frames. All
levels 10 log10(power + 1e−14). Peak = maximum squared adjacent
difference inside frame. Noise = median preceding 100 peak levels
(left pad with zeros). Fit A opening in frame on the opposite date
from frame index 100, zero scores before that. Use summed squared DFT
magnitudes after division by 600 in bins 1–19,20–49,50–99,100–179,
180–299 as levels, peak, peak minus mean squared difference level,
noise, peak minus noise, peak minus each preceding 20 and 100 frame
maximum, count above current noise +12 in preceding 100. Standardize
by training population mean and SD (floor 1e−6), clip to ±10, logistic
summed natural loss plus 2.5 times sum of squared slopes, free intercept.

At 3 s then every .2 s through last full .2 s horizon require prior
B opening age 1–8 s inclusive and first B opening b in [t,t+.2).
Search all frames j starting in [t−.8,t−.2) with score ≥.01. First
confirmation k among j+6 through j+45 inclusive requires peak > own
noise +12 dB and within ±12 dB of j. Choose earliest k across j,
break ties by earliest j. Report incomplete searches, no alarms,
unconfirmed, ready by t (early controls) and frame end past t (late
cases). Early controls use all B targets with ready alarms. Stop on
failure to recover the parent's 8 and 4 late targets.

## Distinguish frame availability from peak time

For each confirmed tick, take the earliest maximum absolute difference
in k, timestamp of the second sample. Recompute the same level test
for all j giving that k, with only samples strictly before b in k
(fewer than two fails), full previous frames unchanged. This tests
sufficiency inside the published winning frame, never allows spending
a partial frame at t. Repeat at b ±2 and ±10 ms for label uncertainty.
Predict at least half the late ticks on **each** day retain confirmation
at b and b−2 ms. Otherwise retire the frame-boundary explanation as
a majority account. Inconclusive below three late ticks per date.
Report counts by day, deletion of each file, no population interval
with two dates. A retained peak still needs source evidence.

Flag any A or B mark within ±2 ms of the peak, A second clicks from
the band separately, clipping (absolute PCM ≥.999 in k), and competing
peak within 6 dB in k at least 1 ms away. Check if B's own frame was
in the chosen j's search but exceeded its level by >12 dB.

For a diagnostic of repeated sound take the 60 raw first differences
centered on the peak (30 before, peak and 29 after), no smoothing.
For each subsequent mark in that B row predict mark plus peak minus b,
round to nearest sample (ties even). Search ±120 samples for maximum
absolute normalized dot product of those 60 differences (zero norm
scores zero). Compare median across subsequent marks against the larger
median after shifting predictions −6 or +6 ms, same search. Require
all windows complete, at least two subsequent clicks. Restrict to
peaks from −2 through +30 ms of b. Flag B-associated repetition if
median ≥.6 and ≥.1 above that control. Report both scores. This is
offline evidence of a repeatable transient near B, vulnerable to
periodic interference, pulse slips, clipping and moving paths. It
cannot distinguish body transmission from an echo. No flag means
unresolved. Check the peak and prefix counts independently from PCM.

## Can paired delays distinguish a substitution?

On each overlap use **only clicks three onward** to link worksheet
rows of equal size ≥5 with all corresponding tail gaps within 2 ms and
third-mark b-tag minus a-tag time within 30 ms of +1.190 or −18.280 s
respectively (coarse clip offsets from #749). Require unique both ways.
No tested first or second click selects the partner. Record anchor
availability separately using the latest other linked row ending
on both tags before the opening, median tail mark delay ±30 ms as
search support for both tested delays. No anchor or either delay
outside support means abstain. No extrapolation of a clock zero.

At each of marks one and two on each tag take the strongest absolute
adjacent difference with second sample within ±120 samples of rounded
mark, earliest tie. Define delay as b-tag minus a-tag time. Compare
absolute change from first to second delay against substituting the
second delay of the nearest other anchored row with opposite a-tag
Focal, within 30 s by a-tag opening, ties by earlier worksheet row.
This is a mismatched-row control, not a known other whale. Also report
rows with opposite flags across tags only (both rows must qualify).
For each delay allow every peak within 6 dB and ≥60 samples from its
maximum on either tag, using outer limits including the maximum.
Widen each delay-change interval by 150 ppm times elapsed absolute
a-tag mark time between compared clicks (#749 drift stress) plus
one sample. Require same-row upper bound strictly below substitution
lower bound to call a robust win. Also report raw strict wins,
clipping in any pick window (≥.999), removing clipped comparisons,
and the effect of allowing another ±3.5 ms per delay for a pulse slip.
Require ≥5 comparisons and ≥80% robust wins in **each** window
before recommending this discriminator, otherwise fail if supported
or call underpowered. Show each window alone. One date, no independent
estimate of transfer. No inference from these controls to the twelve
individual cases.

Run `python3 -I experiments/pulse-origin/audit.py DATA` with DATA/S04.
Print case locators, misses, ambiguities and controls. Retain all
failures. Only code and derived results leave local storage.
