# T02 · Does C keep its slot when B is passed?

@dKosarevsky with Codex. Exploratory S01 reuse after #282. Saw
the March 2 and March 19 runs and neighboring rows including some
outcomes. No independent confirmation. Seven T-11 development tags,
one per date. No fitting. Use consecutive marked starts within REC.

At the fifth onset in A B C D A, four distinct roles, first to last
within eight seconds, no ties, freeze the A-to-A period. Project
B and C by adding that period to each prior onset. Pair interpretation
is A with C and B with D. If C comes next within eight seconds,
call this a bypass. Score C against its projected position vs taking
B's earlier slot. No requirement B be silent. Ordinary comparison:
B then C with both within eight seconds from the forecast. Count other
orders, missing follow-up and ties. Exclude ambiguous target ties.

Primary gain is absolute error at B's slot minus absolute error at
C's slot, mean within bypass date then equally across dates. Require
>=10 bypasses on >=3 dates, >50 ms gain and positive gain omitting
any date. Nonpositive with support fails, other misses inconclusive.
Also compare C repeating its own previous onset interval when the
prior C is within eight seconds of the history C and the prediction
is still future. Report individual cases, a stronger history check
requiring D immediately before the five (D A B C D A within eight
seconds), and exclusion of REC with disputed role 1 copies (>=4 clicks,
equal counts, every gap within 2 ms on another same-day role 1 tag).
No claims about hearing, identity or absence. Choosing C as next
may itself select early returns. Recount independently. Next require
localized tracks with verified follow-up. Run python3 -I
experiments/skipped_turn.py FILE on the pinned S01 dialogue CSV.

## Post-score diagnostic

Seven bypasses, five before both slots. Mean date gain −179.14 ms.
For each bypass report the signed lead over B's projected slot and
the first subsequent B within the original eight-second horizon.
Check how often B appears before C's projected slot and recompute
the primary contrast dropping each bypass individually. Timing can
exclude waiting for a particular deadline, not anticipation.
