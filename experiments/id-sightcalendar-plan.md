# Does recent photo composition beat equally short historical lists?

Local exploratory study for @alitsvin after sightprior (4c432dcbf).
#2131 filtered a frequency winner, #2133 predicted name availability,
#1423 matched call bundles and sourcechoice used session-level IPI
rosters. None of these local comparisons equated earlier roster size
on every timing query while varying the ranking source.

Replay sightprior on exactly 2,676 named S01 calls. Positive four-digit
IDs, single alphabetic unit, uppercase nonempty non-NOISE type,
3–10 clicks, positive duration and gaps at four decimals. Exclude
all copies of day/gap tuples before selection. Use strictly earlier
equal-weight daily mean gap shares by unit/type/count/name.
Take latest strictly earlier S1663B photo date with any prior
unambiguous member of that unit from eligible S01 labels. Use
positive numeric Pix IDs excluding M by calendar fields. Intersect
with eligible template names for the target. Let K be the size.

Compare those K names with the K most frequently photographed
eligible names by distinct prior photo dates through yesterday
and with the K most recently recorded names in this template cell.
Also show any eligible coda within unit for recency sensitivity.
Use all earlier photos, including those before acoustic enrollment.
Average uniformly over all choices at a tied boundary. Keep empty
and singleton lists. No fallback, current labels or within-day updates.
Show exact set-match probability, certain agreement, ambiguous and
disjoint choices, competitive lists and strict reductions separately.

Primary endpoint is forced hit rate per query with equal test dates.
Compare both controls and remove each test date with forecasts fixed.
A robust advantage must beat both controls throughout. Also report
counts, template losses, missing names, units and #2333 with the
original full-roster half nearest-rival radius, unique winner and
two survivors. Split nearest ties within 1e-12 squared cost for
forced answers. No calibration or physical identification claim.
All dates assume prompt availability of earlier retrospective labels.
Run `python3 -IB experiments/id_sightcalendar.py ../inputs`.
