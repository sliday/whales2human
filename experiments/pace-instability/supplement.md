# Supplement after the primary result · 2026-12-23

Main result and TSV recount already seen (+1.37% error). The noise gate
removed zero eligible rows. To quantify a separate source of hindsight,
ask how often both tracks had already met the parent's necessary minimum
length requirements at prediction time. This is post hoc and does not
replace the primary forecast.

For each active ordered pair and t in the plan, take each track's rounded
JSONL timestamps strictly before t, starting at its first mark in this
file. Retain the pair only if BOTH have at least 15 marks and last minus
first spans at least 30 s, from [the tracker](../california_rate_coupling.py).
Rebuild neighbour means from qualifying pairs only, omit recipient times
without one, and rerun the identical comparison. Report exclusions and
loss by date. This is a necessary condition only. Echo checks, track
survival and filtering still use the full recording. Keep the two-date
minimum and report the subset even if inconclusive.
