# Does grid agreement beat height for matching worksheet entries?

Exploratory by @alitsvin with Codex. [#2268](https://github.com/alitsvin/whales2human/blob/2b07cc19f9823d49460c777d65d3101ce2d84354/experiments/id-gridphase.md)
found nearly all twice-matched marks used identical native sample
positions. It selected marks inside seconds with 1–12 entries on both
grids. [#2266](https://github.com/DenisSergeevitch/whales2human/pull/2266)
checked annotation presence per second. Here start instead from **all
picks** in common coverage and predict whether they will match an
entry, including intervals with no worksheet marks or dense annotation.
High amplitude alone could explain stable picks. Real sounds may be
unannotated. No identity, caller or behavioral inference.

## Freeze without worksheets

All 33 Remote and 27 S04 audio files from #2262. Use channel one.
At each grid start (0 or 0.5 s plus any nonnegative integer second),
use the half-open second only if 20 ms of real context exists on both
sides. Retain the intersection of valid time coverage for the two
grids per file. No padding. Apply the rule to each full valid
second before restricting peak positions to the intersection.

Native 96 or 60 kHz, SciPy fourth-order Butterworth bandpass 3–20 kHz,
SOS forward/backward over the second and margins. Absolute local
maxima via find_peaks defaults inside the second. Greedy descending
height, earlier ties, strict >10 ms separation within that second,
first 13 survivors. At ranks 1–12 choose the earliest maximum log
ratio of height to next height, zero for missing or nonpositive
heights. Keep that many strongest peaks or all available if shorter.
Keep clipped audio. No cross-boundary suppression. Count short pools.

Use exact intersection of selected native peak samples within each
file. Match its volume separately with the largest absolute filtered
heights among each grid's selected peaks inside common coverage, using
that grid's own heights, earlier native sample on ties. Also show
each complete selection before agreement. No adjustment of quotas by
known annotation. Freeze sample choices in a local commit before
reading worksheet matches. This is a whole-file offline comparison.

## Evaluate

First worksheet numeric times, all columns Remote, skip header and
first four columns S04, nearest native sample ties to even. Collapse
identical rounded timing rows within each file. Preserve ties across
distinct rows. Use marks inside common coverage, no count filter.
Match each method independently over the whole common file interval,
one to one within 2 ms inclusive. Scan sorted marks and picks. Match
the earliest remaining pair in tolerance, else discard the earlier
one. This maximizes cardinality on a line and allows crossing grid
boundaries. Order tied marks by row and position. Report total and
excluded entries, matched fraction of picks and coverage of marks,
lost coverage versus each unfiltered grid, and counts by file, day,
equal file means and after dropping each date or filename group.
Check against an independent matching implementation.

Require strictly greater matched fraction at the same per-file volume
than both height selections in each panel and after omitting every
date group with remaining picks. Record ties and zero-volume files.
Shared samples and file reuse prevent independent replication.
