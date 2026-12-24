# Does fixed waveform review transfer to the opposite receiver direction?

Post hoc stress test. [#1600](id-twoarrays.md) and [#1631](id-lagtag.md)
used AMAR384 queries. [Asymmetric](id-asymmetric.md) searched in
both directions on a different detector-disagreement subset without
competing seeds. #2327 selected a per-file half on 384 queries. Here
start from all source files, including forward failures, to ask the
same question on AMAR705 queries. No independent new recordings.

## Freeze inputs and support

Use #1600's 20 pairs (first pair per date as screen, remaining 14
transfer) and #1631's 46 separate interior pairs. All 40 main files
are in the published delta table. The extra table lacks all 92
interior files. Their complete 92 local track caches and FLAC files
are available. Read the latter caches, retain empty tracks explicitly
by file count and provide reproducible mark hashes. Verify the forward
transfer and interior multi-seed windows, group IDs and query lists
against the JSON before any reverse waveform evaluation. Do not select
windows by forward success.

Use nine 20 s windows per pair on the same corrected clocks. Offset
AMAR705 by the filename offset minus 51 seconds, leave 384 at zero.
Make fresh links using 705 anchors in [2,7) with at least five marks
and 384 tracks in [0,10). Integer millisecond grid ±2 s, ±80 frames,
one vote per anchor. Require four votes and 70%, break ties by smaller
absolute lag then signed lag then track ID. Remove links with shared
384 partners. Keep all windows with two or more links. Save coverage
for every date including no, single and competing seed counts and
overlap with forward windows. Use at least two dates with calls for
a panel comparison. Keep screen descriptive and panels separate.

## Frozen review

Use every 705 mark in [12.02,16), including outsiders. Require exactly
one lag within 160 frames of pooled 384 marks. Remove the true seed
for each represented query and rerun. No use of late track labels for
scoring. Reproduce #2327 channel 2 waveform winner and margin with
the same filter, 160-frame cut, ±160-frame search, 1600-frame context.
Compare timing gap and negative winner residual. Keep floor(half)
natural timing calls per file, ties by earlier query then input order.
Apply the original lowest retained key unchanged to masked calls.
Report unsupported one-seed margins and gaps separately. Refuse all
if quota is zero.

Give raw and retained hits, wrong represented, outsiders and masks,
losses and date omissions. Require waveform winner above both timing
rules on hits and below both on outsider calls through all omissions.
Check the #1631 numerical targets (90% precision, 30% represented
recall, at most 5% outsiders) and separately the 5% masked ceiling.
Report ceiling ties. No extrapolation to physical sources or identities.
