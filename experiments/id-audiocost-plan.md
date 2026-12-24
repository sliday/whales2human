# Does episode coverage survive equal audio-duration caps?

Exploratory local addendum to #2202. Unique-peak budgets retained a
Remote advantage (52 episodes versus 47 local, 48 global) and a March
tie after one omission. Duration also charges gaps and allows reuse
of intermediate audio. It does not measure work time, attention or
the cost of interpreting a relationship.

## Interval definition

Recover the original filtered peak positions for every #2199 Remote
alert and #2201 March forward alert on the 96 kHz analysis clocks.
Keep merged S07 segments separate. Never merge across files or gaps.
Check ordered alert keys, patterns, scores, exact hits and original
selection flags against the earlier tables. Save the four positions
and interval bounds for each alert.

Charge every sample from the first through the fourth peak inclusive
plus 3 ms (288 samples) on both sides. This is the symmetric margin
used to fingerprint four-peak cuts in #1472 and #1480. All accepted
windows have this context. Use no padding as the sole sensitivity
analysis. An interval is half-open in integer samples. Count the
union of intervals in each file or merged segment, then sum files.

## Review and tests

Report union duration for every original alert-count selection.
For each prefix k of the original disjoint list, set a cap equal to
its actual duration. Apply that allowance globally or separately
per file in the same score order as #2202, skipping alerts that do
not fit and continuing to later ones. Charge only new samples.
Credit all original alerts whose complete interval lies in reviewed
audio, including fully covered alternatives with no extra cost.
Report actual use, alerts, hits and gap-three episodes across all
prefixes. Local caps inherit the disjoint list's file allocation.

Use the same directional screen as #2202 on padded intervals. Require
strictly more episodes at the final cap and on average across prefix
caps than both controls, and positive endpoint gains after excluding
each recording group at the surviving disjoint duration. Recompute
global selection after each omission. Assess Remote and March forward
separately. No new caller labels, model changes or threshold fitting.
