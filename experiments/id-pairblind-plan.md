# Does removing the one-of-each constraint erase the U result?

Exploratory paired contrast for @alitsvin on known contextpairs
(a697c1e91) results. [#1275](../theories/current/caller-by-type.md)
used wider rosters. [#1360](../theories/failed/duration-shape.md)
tested two peers on S01 with other-day log templates. [#1201](id-verification.md)
paired means. Here change the decision on exactly the 42 contextpairs
S24G cells with both labels on both dates. Local novelty search only.

Use positive four-digit names, valid non-NOISE type, 3–10 clicks,
positive gaps and duration rounded to four places, excluding copies
of the same gap vector on a date across the entire sheet. Enumerate
each pair of names within unit, type and count and each pair of
shared dates. Templates are earlier means of interval shares or
recorded durations. Compare the earlier forced minimum total squared
Euclidean cost across all cross-name later combinations with assigning
each later call independently to the closer template. Ties within
1e-12 squared cost get half. Two known candidates are always supplied.

Balance recalls equally within each cell, cells equally within later
date, dates equally. Show both recalls, balanced probability of choosing
the more favored template per cell, and fraction of cross-name pairs
assigned the same template (ties split independently). Include equal
pair weighting, separate types, units, intersections, dates, labels,
deleting each ID and date in either role overall and within U 5R1.
Show empty support explicitly. No tuning or independent replication.
Run `../inputs/env/bin/python -IB experiments/id_pairblind.py ../inputs`.
