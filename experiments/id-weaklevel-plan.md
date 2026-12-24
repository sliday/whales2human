# Does local peak strength explain agreement on the other channels?

Post hoc sensitivity on weakassign. Known primary contrast +0.221
on 83 transfer targets. #1622 used the ungrouped channel 2 level
for classification. Weakassign required a peak on both sides
but did not match peak count or strength. No new lag or waveform
choices are allowed.

Freeze all ungrouped weakassign targets with eligible controls.
Each center already has at least one #1622 peak and no automatic
SW mark within ±160 frames on B. Require equal peak count (one
or two given 192-frame spacing) and an absolute difference at
most 3 dB between maximum channel 2 peak levels within those
gates. Use #1622 x[:,0], the envelope height in dB relative to
the median envelope of its two-second block. Three dB approximates
a factor of two in relative power. Keep every qualifying original
shift, weight equally within target. Exclude a target if none
qualify. Count eligible targets, dates and control losses before
reading the correlation trace. Stop with a local support audit
below 15 transfer targets or three dates, as in weakassign.

On the exact surviving targets compare all original control
shifts against only the matched controls. Primary outcome is
mean absolute correlation on channels 1,3,4 at the fixed
channel 2 alignment. Also show channel 2 and the fraction within
1 ms of an ungrouped peak. Average within target then equally
by block, file and date. Show query-weighted results, each date
and omissions, [11.02,13) guard, and clock screen separately.
Require positive excess after matching and on each date omission
for descriptive robustness. Reused observations cannot establish
a caller, independent validation or control of all channel effects.
