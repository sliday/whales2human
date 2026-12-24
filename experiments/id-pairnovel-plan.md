# Does a 5R1 roster reject names without earlier templates?

Local diagnostic by Codex for @alitsvin. #2333 screened early S01
newcomers across types. #2500 and calfunit (1ecbcd7b3) compared
routing on S24G. Pairthird (107966b45) used single-date rosters.
Paircross (828938fc9) established limited shared-date coverage.
Here examine unrestricted later S01 5R1 queries including 2011
onward with and without supplied unit. Keep S24G as overlapping
descriptive context. No tuning. Local prior-work search only.

Use all dates separately per archive. As in paircross keep supplied
5R1 with five clicks, positive duration and gaps at four decimals,
single alphabetic unit and positive four-digit ID. Remove day/gap
copies across the entire sheet. Keep every eligible query, including
first dates and empty rosters. Before each day average daily means
of gap shares per ID on strictly earlier eligible dates, first
within supplied unit and separately across all units. Force nearest
Euclidean choice whenever possible, splitting ties within 1e-12
squared distance. Separately require two templates, unique closest
and distance strictly below half the winner's nearest-rival distance
as in #2333. No updates within a date.

Show zero, one and competing templates, forced hits and errors, gated
hits, errors, cross-unit errors and abstentions. Separate absent and
present names, first raw four-digit dates across all types, units
without eligible history and first eligible unit dates after 2010.
Count distinct IDs and queries, new and returning separately even
when a name contributes to both. Report by era, day, unit, ID and
on common competitive support. Any gated absent-name offer refutes
complete rejection. No inferred truth for unassigned calls, no
physical identity, age or independent replication claims.

Run `python3 -IB experiments/id_pairnovel.py ../inputs`.
