# Does an earlier unit photo date retain the retrospective benefit?

Local audit for @alitsvin after sightfilter (298a08034). #2131 used
a 2010 frequency roster with fallback and the last labelled training
date. Sourcephotos substituted the latest prior photo day across units
for IPI sessions. Sourcetime documented tag clock discrepancies.
Here S01 has dates but no onset clock. S1663B lacks ID-release times.
No reliable within-day ordering exists for the whole panel. Use only
strictly previous calendar dates for the historical filter and label
same-day results retrospective.

Replay sightfilter's 2,676 named S01 calls, positive four-digit names,
one alphabetic supplied unit, uppercase nonempty non-NOISE type,
3–10 clicks, positive duration and gaps at four decimals, removing
all day/gap copies before selection. Average daily mean shares per
name on earlier dates within unit/type/count. Associate names to
units using only earlier eligible S01 labels across all types. Exclude
conflicting associations. For a test unit take the latest strictly
prior S1663B Pix date containing any such name (positive integer IDN,
Class other than M, calendar fields). Intersect that day's list with
the roster. No fallback or search for a date with more candidates.
No query ID used to select a date. Repeat full and same-day rosters.

Compare forced nearest Euclidean (ties within 1e-12 squared cost)
and #2333 with two surviving names, unique nearest and original
full-gallery half nearest-rival radius. Track retained and missed
templates, open names lacking templates, zero/one/many candidates,
day, unit and date gaps (none, one, 2–7, 8–30, over 30 days),
year boundary as a field-season proxy, including gaps across
acoustic seasons separately. Report equal day rates and counts.
A prospective gain needs more forced hits than the full roster
by both weights, without losing more gated hits than errors removed.
This assumes prompt previous-day labels and cannot verify real-time
availability, annotation independence or caller identity.

Run `python3 -IB experiments/id_sightprior.py ../inputs`.
