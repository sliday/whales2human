# Can the earlier references be placed on a common recording clock?

Exploratory support audit for @alitsvin after #2539, audiolink
10b8baa60, audioscreen d85428cce and audioassignment. The latter
already tested matched levels, #2025 tried index gaps, pcmshort
99ebd0950 found shared audio, and audiopauses joined 2015 stereo
events. No clip number, row number, local file timestamp, duration
or unverified recording order supplies a 2005 clock. Prior results
are known. We test availability before considering a score. If
channel drift explains matching, accuracy could differ across
reference spacing within a verified session and similar levels.
No recipient behavior or true caller is established.

Use all 2,656 screened triples and the 485 strict assignment
quartets unchanged. Count distinct unordered earlier reference pairs,
including the subset within 3 dB mean click RMS using audiolink's
441 sample cut starting 88 samples before each #2144 mark, demeaned,
10 log10 mean square averaged equally over marks, first channel.
Check WAV chunk identifiers and format across all 362 clips, S01
and S24G clock fields and whether S01 timed dialogue REC identifiers
or S19A coda numbers link these dates. Accept only documented time
and recording IDs or an exact shared PCM path across all 362 clips.
Check every pcmshort nonconstant run ≥64 samples for sample equality
and path consistency. Carry offsets transitively even through excluded
clips. As a positive control count all connected same-date different
label pairs among the 229 retained clips, and how many could replace
an earlier pair under all criteria except component separation
(using the identical query, each reference previously qualifying
individually for that query and the same two labels, joint duration
ratio ≤1.10). Never score overlapping substitutes. Report support
by date, no raw annotations.

If no common clock, stop with this audit, without scoring profile.
If independent documented clocks exist, reserve a second plan before
any comparisons. PCM disconnection is not evidence of different
recorders, large separation or unchanged settings.
