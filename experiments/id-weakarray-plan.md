# Does an early BLE lag localize waveform similarity without a later B track mark?

Local transfer of #2323's timing-guided search. #1600 counted track
coincidences, #2214 compared intervals on linked marks and #1615
searched ungrouped peaks. Here measure waveform agreement where
no automatic SW track on B supplies a close mark. Absence of such
a mark does not imply absence of an ungrouped detection or sound.

Replay #1600 at 16 kHz. Keep all 20 AMAR384/705 file pairs,
the first pair of each day as separate screen and 14 as transfer.
Subtract 51 seconds from the filename offset. Use ten 15-second
blocks on A. Freeze the original best_match for tracks with
at least five A marks in [2,7), using the 1 ms search grid
±2 s, 5 ms tolerance, four hits and 70% support. Keep repeated
links as originally. Evaluate only [8,13) with that lag, with
[11.02,13) shown separately since the lag search can inspect
early test times on B. Never adapt the lag to later marks.

Positive control is within 160 frames inclusive of the chosen B
track. Report its residuals. Exclude cases matching only another
track. Primary missing stratum requires no track within 160
frames across the whole B file. Compare ±250 and ±500 ms shifted
centers with the same absence rule, requiring one eligible shift.
For the positive control use all four shifts. Additionally separate
missing cases with no #1622 ungrouped channel 2 peak in that gate
and apply the same restriction to their shifts. Require at least
15 usable primary transfer misses on at least three dates with
positive controls on those dates before waveform comparisons.
Otherwise stop at the timing audit.

Use channel 2 of both arrays, fourth-order forward/backward
Butterworth 2–7.2 kHz on a 100 ms real excerpt centered on each
location. Compare A [-32,128) frames to B over ±160 candidate
starts by maximum absolute Pearson correlation. Same search at
each shifted location. Average paired contrasts within marked
query, then block, file and date, equally at each stage. Show
query-weighted contrasts and omit each date. Require a positive
control above shifts, then positive primary excess after each
date omission and in the stricter time guard. Report the no-peak
subset separately. Clustering already used both test channels
and later data. No independent species or identity inference.
