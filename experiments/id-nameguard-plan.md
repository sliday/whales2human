# Does a disjoint-tolerance exclusion radius recover suppressed anchors?

Post hoc engineering check after namespacing. #2175 increased the
exclusion radius to 50 ms on a seven-pick task, #1508 compared
directional suppression, and #2288 traced stereo losses. Here change
only the symmetric greedy exclusion radius of #2296's 257 mono
seconds, 441 frames to 176. With separation strictly greater than
twice the 88-frame matching tolerance, two picks cannot credit one
anchor. No other radius. Known baseline and blocker results.

Rebuild the same first-channel 3–20 kHz Butterworth SOS envelope
(absolute forward/backward filtered samples), 882-frame reflected
context and local maxima, sorted by decreasing height then earlier
sample. Retain the first 13 after suppression in each second
independently. No change to the original marks, global window
uniqueness or isolation >441 frames against all anchors. Nearest
same-second clean hit within 88 frames with no tied nearest mark.
Compare gains and losses on all 1116 clean full-second anchors,
the original 80, other anchors in their components, and the 960
outside all 18 selected components. Keep all clipping flags.

A secondary pick is a weaker admission within 441 frames of an
earlier admission on that same run. Count such picks and unmatched
ones at four and thirteen, without assuming echoes. Count all
unmatched picks and unsupported first fours (anything other than
exactly two original labels with two clean matched peaks each).
For each of 20 supplied quartets require all four original anchors
among the thirteen and report gained, lost and retained sets.
Also count seconds with any supported quartet at depth 13.

Report per day, omitting each day and by component panel. Require
net clean gains overall and outside the supplied components, more
complete supplied quartets and no additional unsupported first
fours for a favorable result. Interpret the test as a selection
diagnostic only. No fitted model, tuning or source inference.
