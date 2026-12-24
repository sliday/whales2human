# Does temporal adjacency preserve catalogue interleavings?

Exploratory follow-up to #2312 after inspecting the full-combination
ceilings. #1472 used marked sequences, #1480 filtered Remote peaks
and id-joint selected annotated overlapping S07 pairs. Here keep
all 173 mono components and the fixed whole-component 13 peaks.
There is one 44.1 kHz recording channel. Merged clips do not provide
independent views. No assignment or classifier.

Sort each frozen peak list by time. Retain all ten consecutive
four-peak windows before checking the clean unique ±88-sample
matches from nameoverlap. Require exactly two raw catalogue labels
in the component and two clean marks from one row per label.
Count ABAB and ABBA up to relabelling and their union. Primary
measure is components with at least one such window, compared
with any four among 13 from nameoverlap. Separately report
the #1472 timing restriction (span at most 600 ms, gaps above
6 ms). Disaggregate both earlier references, all components,
dates, pairs and date omissions.

For each component randomize peak contents including unmatched
positions uniformly across the same 13 slots. Preserve row counts
and acquisition times for the timing restriction. Compute exact
expectations for at least one alternating, nested or either window
using the joint ten-window scan, never ten independent chances.
Check expected window counts against a four-draw calculation.
Count one-row components, multiple rows of one label, and incomplete,
single-row and other unsupported windows. Also count apparently
alternating or nested different rows of the same label. The null
cannot create a true two-label event on a single row. Candidate
burden does not estimate a detector false-positive rate. No count
of physical sources or evidence of interactions follows.
