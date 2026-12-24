# Does stereo proximity improve a held-out pulse profile?

Follow [#1814](https://github.com/DenisSergeevitch/whales2human/pull/1814)
on different data. Its named 2005 clips are mono and #1535 found the
later channels nearly identical. #914 estimated relative delays on
sw061b, #1453 and #1468 assigned clicks within trains. Reuse those
same 218 S07/S19A crops offline. No animal identity or role as truth.

Use the first two annotated clicks to estimate mean interchannel lag
(#914 M1), mean log peak and mean unit-length autocorrelation profile
on channel one (10 ms from 2 ms before peak, 2–5 ms lags, maxima in
30 bins, centered then normalized per click). Score squared Euclidean
error against the last two clicks' mean profile. Require complete
codas with at least four clicks, isolated peaks (no other annotated
click within 12 ms), no clipping and M1 correlation ≥.7 off the edge.
Use only these four positions. No full-crop loudness selection.
Use local windows to prevent future waveform leakage.

Require two or more eligible previous codas in the same REC ending
20 ms to 10 s before query onset. Use their opening measurements
only for pooling. Average query opening and nearest lag opening equally.
Compare query alone, most recent, nearest level and nearest profile,
breaking ties by recency then row. Report uniform random prior in
expectation. Also test a 2 microsecond lag cap falling back to single,
and reverse audio channels. Eligibility uses annotations and ending
quality, so this is offline reconstruction. No tuning.

Require ≥30 targets in ≥3 activity clusters (#914 30 s rule), ≥5%
relative reduction in equal-cluster mean error versus single and
improvement over each baseline, retaining positive gain over single
on every cluster omission. Report cluster counts and losses, single
versus lag wins, role agreement as diagnostic and breakdown for cases
where lag and level disagree. Channel and shared location could explain
similarity. No independent dates. A failure limits this pooling rule.
