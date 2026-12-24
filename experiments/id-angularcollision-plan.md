# How often does a distant bearing share the focal pulse spacing?

#1857 reports agreement across nearby receivers and other same-day
trains. #2226 tested retrieval among second-recorder trains within
a file. Here use single-recorder trains overlapping in time and
compare near and far angular competitors of the same focal row.
A track's median direction does not identify a source. Overlapping
spans do not guarantee simultaneous active clicking. A spacing
collision is no evidence for or against common identity.

Use #1857's train, spacing and file tables, one consensus spacing
per file/train, echo=no and echo_minutes=0. Exclude second-recorder
repeats with blank train. Intersect each train span with its spacing
measurement span. Define angles from spherical azimuth/elevation
unit vectors within a recording only. Count all unordered pairs
overlapping at least 30 s at ≤15°, (15°,30°), and ≥30°. Report the
proportion at absolute spacing difference ≤0.15 ms inclusive.

Primary comparison requires a common 30 s intersection of focal,
near (≤15°, the source proximity threshold) and far (≥30°, twice
that threshold) trains. Select one triple per focal row before
looking at spacing differences, smallest near angle then greatest
far angle then smallest competitor train numbers. Metadata support
is 67 focal rows in 30 files on 10 dates and six encounters. 36
come from one encounter and 65 have tilt_uncertain. The common
unknown rigid rotation cancels from relative angles but this
does not ensure constant geometry or stable paths.

Use the same encounter rule as #1857: all dates from files.csv
per site, successive gaps ≤2 days in one group. Average equally over
focal rows per file, files per site-date, dates per encounter and
encounters. Report raw counts and all dates and encounters. Primary
statistic is near minus far collision fraction. Also report paired
outcomes and first-order rates after every encounter omission.
Randomly permute the eligible spacing vector within each file
9,999 times (NumPy seed 1857), preserving the full vector, exclusions
and all overlapping selections together. No exchange across files.

Require at least four encounters and 20 files, a near advantage
≥10 percentage points, above the 95th permutation percentile and
positive after every encounter omission and after excluding all
encounters with fewer than five focal rows to describe separation.
Report support after removing uncertain-tilt rows even if inadequate.
Treat shared rows, noisy directions, selective measurement and
possible undetected echoes as limitations. No direction-based labels.
