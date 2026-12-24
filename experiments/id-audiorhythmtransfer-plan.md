# Does the frozen historical interval guard transfer beyond its 43 queries?

Exploratory for @alitsvin after audiorhythmguard 120984b4a recovered
seven complete sets versus four on selected recognition queries.
Audiopriorspan changed search width. Here test peak recovery without
requiring an earlier name match or later recognition gallery.

Inventory the 362 mono 2005 S07 clips. Stereo files fail the #1011
link audit. Use the same #1395 timing eligibility before requiring a
known name. Require agreement with the unique mapped S01 row under
duration plus 1 s within 1.00001 samples, at least five clicks, ≥90%
anchored hits and a lead of ≥2 hits, ≤10 of 40 other-day same-count
decoys reaching 80% (Random(1600+clip)). Use #1011 detector, scales
.99,1,1.01, half-second offsets ±5 ms every .25 ms and 2 ms tolerance,
highest hit count then largest scale and offset. Verify all labelled
#2144 links. Require five 1+1+3 marks with consecutive spacing ≥486
samples. Report labelled and unlabelled support separately.

Remove both sides of any same-date equal-count ≥2 pair among all
8,719 S01 rows whose every gap differs by strictly less than 2 ms
before rounding, regardless of label. Apply to history and tests.
Exclude all 43 original queries and every connected clip by pcmshort
99ebd0950 exact variable PCM links ≥64 samples through all 362 clips.
Require positive earlier history as in the [frozen rule](id-audiorhythmtransfer-original.md).
Compare resulting limits to the unscreened historical ranges for
audit only. Never include the evaluation date in its training.
Report temporal support outside the five query dates, outside both
query and reference dates and strictly beyond the final query date.
Count overlap with original earlier references. Keep reused dates
explicitly separate from transfer claims.

Use only the original height, duration and four-interval selectors,
same full-file 15 peaks, mark and usability criteria. Report paired
counts by test date, equal-date means and equal PCM-component means.
No downstream identity score. Require at least two distinct query-free
dates for a transfer comparison. Below that floor report descriptive
coverage and paired recovery only, never relax the timing or PCM
screen. Require better recovery of marks and complete sets than
both controls on each new date for consistent transfer. No inference
of physical source or performance on continuous recordings.
