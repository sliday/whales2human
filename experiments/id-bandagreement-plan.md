# Does a split survive separate low and high band searches?

Exploratory reuse of the unclipped seven-mark windows of #2167
(Remote 391, S04 146) and #2172 (S07 mono 67). Known outcomes.
#2167 used agreement with log RMS in the fitted confidence score.
#2169 compared two channels on eight marks. Here ask whether disjoint
bins within one channel validate the original grouping beyond the
frozen confidence ranking. No refit or cutoff search.

Use every eligible window, since only one or two false single-row splits
survived each S07 threshold. Take the original unique full-spectrum
minimum over 63 unordered two-way partitions. For each original Hann
magnitude spectrum (10 ms, time mean removed), use 3.0–11.4 and
11.6–20.0 kHz separately (85 bins each, omit midpoint). Within each
mark and band subtract the band's own mean magnitude and normalize
to unit Euclidean norm. Minimize within-group sum of squares as before.
Issue the original partition only if all three optima are unique
(absolute tolerance 1e-10) and identical up to swapping group labels.
Abstain for a zero centered norm. No label or timestamp feature.
Check the full-spectrum replay against stored decisions.

Compare to the top frozen confidence scores at that same total,
breaking boundary ties fractionally. Repeat within file and date group
(#2167 block, including proxy groups, S07 by date with one window
per component), plus matching counts separately within the original
level-agreement indicator and within-file level-agreement strata
(date instead of file on S07). Also rank by log RMS explained
fraction while retaining the original spectral answers. Report both
S07 models separately on the same windows. For a secondary veto
comparison restrict to original threshold proposals and recount.
All equal-count comparisons are retrospective.

For each panel report retained proposals, single-row false splits,
two-row misses (abstention vs wrong partition), exact two-row recovery,
3+ issues, per-file and date-group counts and rematched global comparisons
after dropping each file or date group. Require >=20 primary proposals
in >=3 date groups per panel, fewer false singles and more exact doubles
than confidence globally and after matching within level-agreement
strata on all panels and both S07 rankings, with positive global gains
on both counts after each group omission. Otherwise no general advantage.
The bands share audio, sensor, noise and broadband changes. Neither an
independent validation nor a test of animal identity.
