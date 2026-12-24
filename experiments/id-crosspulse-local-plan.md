# Post hoc proximity and relative level check

After seeing 66.67% on the paired comparison and 55.39% under
+500 ms, keep the original transfer and screen splits separate.
This is a diagnostic on reused peaks, never a confirmation sample.

Freeze the original early lag and all channel 2 settings. Replace
±500 ms by ±50 and ±100 ms in separate displacements. Only late
matching changes, using the same A times and the original 5 ms
tolerance. No candidate can be its own original B match after
displacement. A different A peak may reuse that B peak.

In each eligible block compare the 12-band Euclidean distance of the
timing partner to the closest-in-time *other* matched B peak (earlier
tie). Repeat choosing the closest-in-time other B peak from those
strictly closer in relative level to A than its timing partner.
Omit queries with no such competitor and report losses of support.
Also restrict the ordinary nearest comparison to queries where that
very nearest competitor wins on level, without searching further.

Report win fractions (half ties), median temporal separation,
counts by date, original block/file/day weighting, and results
restricted to common blocks across all five predictions per rule.
Also report these common comparisons omitting each date. Require at
least four dates and 20 common blocks for interpretation per rule.
Only call the pattern consistent against both controls if the
level-restricted nearest result exceeds 0.5 and all four displacements
on the common transfer blocks after every date omission. Never infer
an independent spectral cause. Relative level conditions candidate
selection and can be coupled to spectrum. A time shift may capture
other repeats and does not produce identical candidate sets.
