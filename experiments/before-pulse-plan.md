# Can the preceding sound tell the opening from the second click?

23 December 2026 · T02 · @ormeilu · exploratory measurement test

[#2178](https://github.com/DenisSergeevitch/whales2human/pull/2178)
on the same May clips failed to show a uniform advantage of an immediate
**annotation** gap over an older gap on tags. Its older panel used 2015–16
data, absent here. The present prediction concerns the waveform on an
additional collection. Without looking at either target pulse, the first
click in a row should have the quieter recent history. Slower variation in
background activity should also work half a second earlier. If the rule just
detects the preceding pulse, removing that pulse should weaken it.

I know the results from #2170 and #2178, including sensitivity to ongoing
wearer clicks, and [#1483](../theories/failed/coda-1483.md) on ordering
two clicks by level or reverberation on selected May pairs. [#62](../theories/current/paired-opening.md)
studied quick second clicks, [#1068](../theories/current/remote-join.md)
inferred local listeners, [#986](../theories/current/remote-peaks.md)
checked peak timing and [#2180](https://github.com/DenisSergeevitch/whales2human/pull/2180)
tests peak recovery. None supplies this paired history score. No new
synchronized tag coverage found in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All recordings spent in the project. No tuning or training. No score for
this rule seen yet. This is the third question in this series. It cannot
rescue either earlier prediction.

## Inputs and unit

Primary panel is all 33 matching [S62R](../SOURCES.md#s62r-remote-codas)
Remote WAV and XLS pairs from CETI, DSWP and Haifa, [checksums](paired-opening.sha256),
[IDs](remote-shortage-files.tsv). Order is fixed by the manifest, not used
to predict. Use first sheets, all rows and nonblank cells, seconds.
As in [#1056](remote-shortage-plan.md), merge letter suffixes and chain
recording numbers at most five apart in the same year, before exclusions.
Treat these as blocks for sensitivity, not verified dates. Report 2022
and 2023 separately too. No claim of independent days within a year.

Also apply unchanged to the two earlier dates used to motivate this work.
[Gubnitsky et al. S04](../SOURCES.md#s04-may-recordings), first worksheets,
skip the header and first four columns. Use May 20, 2018 sw140a clips
2, 3, 15, 16 and sw140b 11, 12, 13, 14, 25. May 23 sw143a 1 through 7
and 9. [XLS](inputs.sha256) and [FLAC](may-audio.sha256) hashes. Omit
all other views, including overlapping sw140b 19, 21 and 26. May file
omissions include jointly deleting 140a 15 and 16. No cross-file clocks.

One row is one pair. Use the first two listed marks in supplied order.
Drop rows with fewer than two marks, a nonpositive first interval or a mark
outside the audio, then rows without a full second before both marks.
No isolation, minimum gap, source, amplitude or label filter. Report
clipping separately. A row is an assigned series. It may combine different
sources or paths. No inference about who emitted or heard it. All data
remain outside Git.

## Frozen comparison

Round seconds times native sample rate to nearest sample (Python round,
ties to even), sample zero at file start. Decode normalized float64 PCM,
mean channels at each time. No filtering. For an anchor i take the maximum
absolute adjacent difference, with **both samples** inside the half-open
range [i−round(.500 fs), i−round(.020 fs)). The control moves both bounds
back round(.500 fs) samples. Only supply each local waveform prefix, no
positions within the file or between marks, labels, or future signal.
Check truncation invariance. Twenty ms avoids relying on the marked
peak and its immediate leading edge. It cannot guarantee that a label
is correctly timed.

Credit 1 if the smaller peak precedes the first click, 0 for the reverse,
half for exact equality. Compare the recent and earlier scores on the
same rows. Report counts and equal-block means over nonempty Remote blocks.
Primary support requires ≥100 valid Remote rows across ≥8 blocks, else
inconclusive. Require equal-block recent score ≥.60 and ≥.08 above
the earlier score, positive advantage in a strict majority of blocks,
and both above chance and ahead of the control after omitting any one
block. Otherwise retire this quantitative prediction. For the May check
report each day's pooled scores and ranges omitting a file. Require
recent above .5 and above control on both days to describe consistency
across collections. This cannot establish biological replication.

## Challenges

Record individual reversals. Count rows with any channel at absolute
level ≥.999 in any of the four windows. Repeat excluding those rows.
For the second anchor only, exclude all adjacent differences touching
[first−round(.010 fs), first+round(.020 fs)) in file samples. Recompute
recent scores on the remaining differences. As a location control remove
the same window centered on the midpoint of the two marks, rounded to the
nearest sample, instead. For these two deletions use only rows where both
cuts fit in the recent window with ≥2 remaining consecutive samples.
Compare pooled accuracy on this subset before and after each deletion.
Also score rows where the first mark is outside the second anchor's
recent window. Removing the known first mark uses the answer. It is an
explanation check, never a forecast. None of these diagnostics changes
the primary decision. No claim about statistical independence of calls.

Verify the primary pairs and scores with a second implementation. Use
Python 3.11+, numpy, soundfile, xlrd and scipy. REMOTE contains Remote/
and MAY contains S04/.

    python3 -IB experiments/before_pulse.py REMOTE MAY
