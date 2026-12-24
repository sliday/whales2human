# T-451 · Can a second tag recover a click at an apparent interruption?

@SeiOkami with OpenAI Codex · 2026-12-22 · plan before scoring

A caller enters just before a steady wearer train's projected fourth
click. If that click is unmarked on one tag but clearly marked on a
second view of the same train, a single-view interruption inference
fails for that event. Actual interruption can produce a shared absence.
Masking, detection and annotation can produce a difference between views.

[T-451 (#451)](../theories/current/click-avoidance.md) measured a signed
shift among observed continuations. [#532](../theories/current/prolong.md)
modeled recorded stops at any overlapping entry.
[#81](../theories/current/two-tag-order.md) used full equal-count
matches to compare start order. We match prefixes before examining
suffixes. [#1045](https://github.com/DenisSergeevitch/whales2human/pull/1045)
examines false pauses between microphones.
[#1678](https://github.com/DenisSergeevitch/whales2human/pull/1678)
examines deduplication for next voice. Here the unit is a linked ongoing
coda with a projected within-coda beat, and the discriminator is an
asymmetric on-time **fourth** mark in a fixed beat window.

## Archive, pairing and clock

Reuse only Assayag, Gero, Paradise and Diamant's
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged table from the
Dominica Sperm Whale Project, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
No audio or waveforms. The dates and tag pairs are fixed from #81:
2014-04-29 sw119a/b; 2015-03-19 sw078a/c; 2015-03-31 sw090a/b;
2015-04-01 sw091a/b; 2016-05-12 sw133a/b. All are spent, including
S01 representations of the same DSWP encounters. Prior results,
inventories and schema were read. No outcome for this rule was
counted. Both views of one event stay on one date.

Use TsTo in seconds and accumulate positive ICI values until a gap is
unknown. Use row number including the header. To obtain a coarse offset
per pair, take the mode of rounded offset seconds among onset pairs
with equal first three gaps to 1 ms and at least four known clicks,
breaking mode ties toward the smaller offset. Within 1.5 s of that
offset keep only mutual unique matches as timing anchors. The coarse
offset is retrospective clock calibration. For each wearer prefix use
only anchors whose first four clicks on the wearer tag precede its
onset, and whose starts on the companion tag are at least 2 s before
its coarse mapped onset. Take the median offset of the last five
such anchors within 600 s; abstain if fewer, or if the anchor offsets
differ by more than 50 ms. Require a mutual unique companion with
first two gaps matching within 1 ms and onset within 50 ms of that
local offset. Reject a prefix if both rows claim focal credit or if
their Focal flags are unknown. Only test prefixes with one focal view.
Use the third B mark as the local origin on each recorder, so a
clock offset enters only the pairing. Reject comparisons whose clock
or prefix match changes under shifting the local offset by ±5 ms.
Report offset anchors and pairing failures by date. This alignment
cannot correct an undocumented clock break or resolve direct paths.

## Exposure and fourth marks

B is the focal coda on its tag, with three known marks, the last two
gaps in [30, 300] ms and their ratio at most 1.20. Take their mean
on B's tag as the predicted gap from B3, carried unchanged to both
views. On each view, the annotation response window is ±5 ms
around that projected beat. The cue is the first non-B row onset
after B3, received 5–25 ms before the projected beat, on either
view. If both views qualify as near, report a shared-exposure group.
Predict at this onset using the existing B prefix. For the paired
audit, require a unique copy of A's first three marks in the other
view by the same prefix timing rule and offset tolerance. Use this
pairing only for retrospective adjudication, neither A's gap vector
nor B's eventual length defines the forecast. Require local roles
for A and B to differ on both views, opposite Focal flags on each,
and the median positive IPI from their first three clicks to differ
by >0.10 ms on both views (at least two measured spacings per
prefix, excluding the 65535 missing code). Marks failing this
source screen remain unresolved. Neither credit nor timing alone
establishes what B heard.

Treat the second view as clear only if no mark other than B's
falls within 30 ms of its projected B beat, considering every row
in B's REC and requiring A in that REC. Require A in B's REC on
both views, and another marked row in each REC beginning within 30 s
after the deadline. This witnesses continued annotations. No mark in
these tables proves acoustic silence. Abstain if a row beginning
within 2 s before the local beat has an unknown suffix and could
reach the response window (its declared Duration reaches the
window or Duration is missing). Also abstain on tied credit or
overlapping B-mark candidates within 2 ms of the scored fourth mark.
An on-time fourth mark must be the next stored B mark and within
the ±5 ms window. A nominal recovery needs positive fourth-mark IPI
within 0.10 ms of the recovered B prefix median. Mark unresolved
edge or attribution cases separately. Repeat the audit with ±3 ms
and ±7 ms outcome windows to show sensitivity.

## Decision and replay

Count unique prefix pairs; report both marks, neither annotated,
close only and clear only. Use all eligible different-clearance
pairs once. For the comparison group require both views clear
under the same ±30 ms rule, and the same prefix and follow-up
conditions. Match without replacement on date, focal tag and prior
non-B row starts in the previous 3 s (0, 1, 2+) in the view
assigned as close. Orient control views like their matched pair.
Require predicted gaps within a factor 1.25; process near cases
by focal tag and onset and take the closest log gap, ties by row
number. Primary descriptive contrast is close-view mark loss minus
clear-view mark loss, less the same difference in matched controls,
averaged over dates. Show the date breakdown and remove each date
once. Require at least ten matched events over three dates to
assess direction. Above this floor a nonpositive contrast or a
nonpositive leave-one-date contrast fails the directional
prediction. Below the floor, report support only. A clean
individual recovery can contradict an apparent interruption in
that annotation. A shared absence leaves the two explanations
unresolved. Unmeasured movement, relative bearing, received level
and selection by visible prefixes constrain any interpretation.

Replay from the repository root with
`python -I experiments/paired_interruption.py ../private/retag.csv`.
The method will check the pin, report all selection stages by date,
and list locators and both marks for every disputed or contradictory
case. Independently check paired timing and dispositions. No raw
recording, full annotations or new field observations are included.
