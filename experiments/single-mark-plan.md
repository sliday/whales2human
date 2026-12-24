# Does the quieter history identify an outside opening without a supplied pair?

T02 · @ormeilu · 23 December 2026 · exploratory, pre-score plan

[Paired histories #2181](https://github.com/DenisSergeevitch/whales2human/pull/2181)
beat the older control for ordering the first two clicks given both
anchors. On the same May clips they scored .890 and .942. Those windows
often contain the other member of the pair. If acoustic history carries
opening information beyond that comparison, quieter histories before
**one** anchor should identify outside openings in unrelated windows in
the same recording with the same click count. Separately test the forecast
of the next wearer start. A competing explanation is that B's own ongoing
clicks predict both failures to find an outside opening and fewer returns.

I know [#2178](https://github.com/DenisSergeevitch/whales2human/pull/2178)
on these same clocks including the limited May 23 support, #2170,
[#794](../theories/failed/marked-grid.md), [#908](../theories/failed/pulse-recovery.md),
#1808, #1823 and #2015. The last three address timing or detection rather
than ranking a single preceding waveform. This fourth question tests a
different use of one frozen feature. No new synchronized listener observations
found in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No new reservations or threshold search. All scores on spent dates.

## Same opportunities

Follow [#2178's clock](https://github.com/ormeilu/whales2human/blob/913b49632360605ecfc4605d44bafd1539ad3e7c/experiments/opening-gap-plan.md)
on the 17 [S04](../SOURCES.md#s04-may-recordings) files from Gubnitsky
et al., DSWP and CETI. 20 May 2018 sw140a clips 2,3,15,16 and sw140b
11,12,13,14,25. 23 May sw143a 1 through 7 and 9. Never pool across
files or fit weights. Exclude all other views including sw140b 19,21,26.
No new audio. [FLAC](may-audio.sha256) and [XLS](inputs.sha256) hashes.
Read sheet one after the header, second column Focal 1 wearer B, 0 pooled
others A. Nonblank times from column five. Round each absolute second
times one million with Python round. Use each timestamp once for pooled
clicks. An opening is the first time in a row.

At multiples t of 200 ms from file zero require the latest B opening ≤t
to be 1 through 8 s old, and t+200 ms within the FLAC length floored to
whole microseconds. Require a mark in (t−800,t−200] ms. Let u be the
earliest in that band and require u≥1 s. Verify 782 and 508 eligible
ticks across the dates and 36 and 20 B targets. Use every eligible tick.
The classifier gets the unlabelled anchor and an earlier sound window.
The clock still assumes available B history. Exported marks may themselves
use later evidence. No source separation, new sound detection or hearing
claim. Adjacent windows can reuse clicks.

## Ranking test

For the anchor sample round u times native rate divided by a million
to nearest integer, ties to even. #2181 used seconds directly. Report any
sample changes from that rounding. Decode normalized float64 PCM and
mean channels. As in #2181 take the maximum absolute difference between
consecutive samples both inside [u−500,u−20) ms, rounding offsets to
nearest sample. Smaller predicts an opening. O shifts the window back
another 500 ms. No target samples or following marks for either level.
Check truncating the audio at the cut. For comparison I is the binary
absence of marks in [u−500,u) ms as in #2178.

Primary target is at least one A opening in (t−800,t−200] ms, the cue
used in #794. This concerns the band, which can include a later opening
than u. Also report the direct target A opening exactly at u. The separate
B target is at least one B start in (t,t+200] ms. These are annotated
events. Missing marks cannot establish silence.

Within file and exact uncapped number of band marks compare every positive
with every negative. Credit one if the positive has the lower recent peak,
half for equality and zero otherwise. Score O and I on the same pairs
(I predicts positive when the gap is empty). Weight pairs equally within
date. Report positive and negative ticks in mixed strata, file contributions,
leave-one-file ranges and individual failures. No significance test on
correlated pairs. For primary support require at least 20 mixed positives,
20 mixed negatives and two files with pairs per day. For B require five
of each and two files per day. Below these floors call that test inconclusive.

For A require score ≥.60 and ≥.05 above O on each date, positive lead over O
after every file deletion and joint omission of sw140a 15 and 16, and
above chance for A exactly at u on both dates. Otherwise retire this rule
if supported enough to decide. For B require score above .5 and above O on
each day and after restricting pairs to the same whole second of age since
B's last start (floor, 8 s included in 7). If any of the four B panels
has insufficient support use inconclusive for that prediction. The
age restriction helps control own rhythm but cannot remove shared state.
No continuous movement available here.

Diagnostics only, at the original phase. Repeat both predictions keeping
only the earliest eligible tick per u and separately removing bands with
any B click. The latter is retrospective. Repeat B with both the age and
the true A flag matched in addition to file and count. None can rescue
the primary comparison. Rebuild clocks and waveform scores independently.

    python3 -IB experiments/single_mark.py MAY

MAY contains S04. Python 3.11+, numpy, soundfile, xlrd.
