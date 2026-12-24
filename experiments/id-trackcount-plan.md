# When does a spectral partition split a single worksheet row?

[#2163](https://github.com/DenisSergeevitch/whales2human/pull/2163)
always had two rows and eight selected marks. [#1561](id-stitch-plan.md)
stitched two four-mark predictions into six-mark partitions with a 3+3
target. Here allow 1+6, 2+5 and 3+4 splits or a single row. No track
templates, ordering, timing or labels in the fit.

## Size and sample before feature scoring

Timing audit on the 27 S04 and 33 Remote files of #1472. Use channel
one, first worksheets, round marks to native samples and keep first
identical timing sequence. Drop any mark <=10 ms from a different
mark in the file, including simultaneous ties. Slide over consecutive
surviving marks within <=2 s. Greedily take the earliest window using
no previously retained row in that file, regardless of class. Keep
higher-order mixtures in the audit. Before signal checks, eight
marks give only 3 one-row Remote windows in 2 files (8 sliding in 3).
Use seven throughout, the largest tested size with >=50 row-disjoint
singletons in >=10 files on both panels. Expect Remote 97 single,
281 double, 13 other and S04 92, 198, 8. Also report sliding counts.
This retrospective row exclusion affects class balance.

Reuse #2161's PCM checks, exclude duplicate channels, repeated
analysis cuts across retained windows, clipping at absolute .999
and incomplete windows. No replacement after exclusion. Use the
unclipped panel for training and testing. Report inclusive sensitivity
without recalibrating. Keep the two corpora separate.

## Rule

For each seven-mark window search all 63 unordered nonempty splits.
Compute one minus optimal two-centroid within sum of squares divided
by one-centroid total (zero if total zero). Use #2163 unit magnitude
spectra, log RMS alone and 30 ms earlier spectra separately. Call two
only if score strictly exceeds the higher 95th percentile of one-row
scores from the other corpus. Require >=20 calibration windows. Tied
splits share exact credit. Report false splits, double detections,
exact assignments by imbalance, and higher-order proposals as errors.
Report correct two-row partitions per all issued splits.

Match single and double windows without replacement inside each file
with a maximum duration ratio 1.2. Greedily take smallest absolute log
duration differences, break ties by start. This fixes date and device.
Report paired rank wins (half ties), matched errors and coverage.
Report leave-file-out and #2161 date/undated group omissions without
refitting. Require >=30 single and 30 double tests and >=15 matched
pairs in each corpus, <=10% false splits, >=25% exact double recovery,
>=80% correct per proposal, >=5 points exact advantage over level and
earlier spectra, and >50% paired rank wins. No tuning. No verification
of caller identity or physical source count.
