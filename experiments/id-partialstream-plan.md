# Does either supplied track stop contributing marks?

Exploratory follow-up to [#2162](https://github.com/DenisSergeevitch/whales2human/pull/2162)
which supplied exactly two later marks per track. [#1470](id-remote.md)
predicted one supplied next mark. [#1561](id-stitch.md) joined six
marks into two triples. Here give two grouped prefixes but no count
of remaining marks per track. At each subsequent supplied timestamp
plus 8 ms assign its worksheet row using the frozen prefixes.
Evaluate a fixed 600 ms horizon, including interrupted, unequal,
empty and third-row cases. No detection, source or silence prediction.

## Timing support before waveform scores

Use the [#1472](id-bootstrap.md) 33 S62R Remote and 27 S04 files,
channel one at native rate. First worksheet, all numeric times in
Remote, S04 after header and first four columns. Round to samples.
Keep first copy of identical full timing rows per file as in #1470.
This is retrospective data cleaning. No continuation membership,
future count, row endpoint or future waveform quality in selection.

Sort all marks by sample, row and position. Take four consecutive
marks ABAB or ABBA from distinct A and B rows, span <=600 ms,
each gap >10 ms, first mark >=32 ms and recording extending at least
608 ms past mark four. Greedy chronological order. Never reuse either
prefix row as another prefix. Require a later prefix's first mark at
least 640 ms beyond the last accepted fourth mark. Thus observation
contexts cannot overlap. Include every remaining subsequent mark
through mark four +600 ms, never skip close or clipped targets.
Timing audit yields 172 Remote trials including 42 with exactly one
row continuing and 80 with both unequal. S04 gives 128, 44 and 68.
These natural imbalances suffice without artificial deletions.

Check exact decoded full channel and four-cut prefix duplicates,
keeping lexical first. Count within- and cross-trial repeated target
windows, and show sensitivity removing trials touching any repeated
window, any signal cut with absolute amplitude >=.999, or any two
selected marks within 10 ms inclusive. Preserve all trials primarily.

## Fixed scores

As in #2162, each 10 ms cut starts 2 ms before its mark. Demean,
Hann, FFT magnitudes 3–20 kHz inclusive, unit L2 norm (zero stays
zero). Assign each new mark to the closer arithmetic mean of the
two frozen prefix vectors in Euclidean distance. Never update.
Compare scalar log RMS of demeaned samples (floor RMS at 1e-12),
spectrum 30 ms earlier, repeating the early four-mark order, and
timing by absolute log ratio of elapsed time since the track's last
prefix mark to its prefix gap. Also compare timing by nearest positive
integer multiple of that gap, absolute residual divided by gap.
Ties abstain. A third-row target or abstention always breaks exact
recovery. An empty horizon is recorded and excluded from success
denominators. Missing means no further assigned worksheet mark in
this horizon, without claims about absence of sound.

Remote primary, S04 separate. Average exact nonempty trial success
within #1472 recording groups then equally over groups. S04 uses May
days. Count individual mark hits, false continuation of either
noncontributing row on any target, and exact on one-active,
both-positive unequal and equal, actual 2+2, and reversals where
B contributes the first future mark and both return. Show groups,
group deletions, first trial per file and strict subset. Require
>=20 one-active trials in >=3 groups and >=20 both-unequal in >=3,
>=70% exact overall, >=5 percentage point gains over each control
and positive margins after each group deletion, >=60% equal-group
exact on both-unequal, and <=10% pooled one-active false continuation.
The same recordings have been studied repeatedly.
