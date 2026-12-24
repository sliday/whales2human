# Which S01 types could support frozen transfer beyond 2010?

Local support audit for @alitsvin after pairdrift (7dbf79e9e).
[#1275](caller-by-type/plan.md) evaluated earlier names and five
selected late dates with extra near-copy exclusion. [#1360](duration-shape/plan.md)
examined early 5R1 and interval windows. Fourblind used 2007–10.
Here enumerate all native types and count strata in 2005–10 versus
2014–16, flag shared dates with #1275 and historical overlap
with #1360's 5R1 and longer-call families. These dates are reused.
Do not score predictions or inspect candidate separations.

Use S01 single alphabetic units, positive four-digit IDs, uppercase
nonempty supplied non-NOISE type, 3–10 clicks, positive duration
and used gaps rounded to four places. Exclude every identical
day/gap copy before label selection. Count losses in order, keep
2011–13 outside either panel. Tabulate by type/count and by unit,
including names with no returns and names missing in early history.
For each late eligible name require an earlier same unit/type/count
template, at least one other earlier name, at least two distinct
late dates for that returning name and at least two such returners
in the cell. Show distinct dates and overlap for every competing
returning pair. Require at least four distinct late dates assignable
two per ID without reusing a date as a separate strict screen.
Shared days are a separate matched-context diagnostic. Dates cannot
establish independent recording conditions.

Only a new non-5R1 panel meeting the strict screen could trigger
a separate plan for scores. No selection by effect. Reproduce with
`python3 -IB experiments/id_paircoverage.py ../inputs`.
