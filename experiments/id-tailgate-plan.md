# Can known nonmembers calibrate an unknown caller gate?

[Study #1754](https://github.com/DenisSergeevitch/whales2human/pull/1754)
gave 92.24% balanced forced ranking but accepted wrong candidates
14.81% of the time on its chronological comparison. Reuse its
S01/S07 231 clips and 13 later absences. Test a new calibration
mechanism after seeing those outcomes. A small score relative to
known nonmembers might separate a familiar ID from an absent one.
A recording-specific signature or a gap between the few enrolled
animals might make that calibration fail across days.

Freeze each of the six possible pairs from Jan 23, 2005. Use every
clip of those two labels on that date as the reference set. The
remaining two labels that same day supply calibration queries only.
No learned fit. At clip end compare each query against each reference
clip using the sum of #1754's three distances, natural log of one
plus absolute lag difference in samples and one minus centered
cosine for each 30-bin autocorrelation and cepstrum profile (zero
norm gives cosine zero). Take median cost per enrolled label.
Choose the uniquely smaller median. A tie means no name. Compare
with absolute distance to each label's median lag in samples alone.

Calibrate the best cost against the minimum of the two costs for
each calibration query, including tied minima. Accept only if
(1 + number of calibration minima <= query minimum)/(1 + calibration
count) <= .10. This is a lower-tail rank, not probability of identity.
Use the same rule for lag alone. Report the uncalibrated forced choice
and a 4.41 sample lag gate as controls. Also report operating points
.05 and .20 without choosing among them. Report empirical outsider
acceptance per pair at each level, with the actual calibration counts.

Use each later 2005 clip once per gallery. Report enrolled labels,
returning calibration labels and the genuinely unseen catalogue
label 5130 separately. Test the frozen rule on the thirteen 2007
absences per channel. Require at most 1/16 issues on 5130, at most
1/13 on each later channel, >=90% precision on named enrolled clips
and >=25% correct of all enrolled queries for every gallery. Report
each pair and the equal-pair mean, never pool repeated views as
independent encounters. Show stability on deleting either calibration
label alone and dropping both sides of exact overlaps among the 231
clips as flagged by #1754. Report unavailable galleries. No animal
is independently localized. No claim about recipient or behavior.
