# Packet 04 (Slot 91) - choices written before any count

Looked at so far: column names, value ranges, missing values, distinct values of single columns, date format patterns, SHA-256 (matches the plan). No eligibility count and no score yet.

1. **Dates.** Plan: "Parse dates day-first, accepting DD/MM/YYYY, DD-MM-YYYY, and ISO". The file has only the slash and the dash form. Clear. Taken literally: both day-first. If a dash date could not be parsed day-first the program stops.
2. **Years.** Plan calls the file "2005-2012", but dash dates of 2015 exist. Readings: (a) no year filter, the eligibility list names none; (b) drop later years. Taken: (a), since the sentence only describes the file. **(!)**
3. **"one-letter `Unit` other than `ZZZ`".** `ZZZ` is not one letter anyway. Taken: exactly one alphabetic character.
4. **NOISE.** "CodaType not containing NOISE (case-insensitive)", nonempty. Clear.
5. **"finite positive ICI1-ICI4".** Clear: parse as float, > 0. ICI5+ and `Duration` not checked.
6. **Repeated `codaNUM2018`.** "keep its first source row". Silent on whether duplicates are removed before or after the other filters. No value repeats in this file, so no effect; done after the filters.
7. **"The 45 pairs".** Readings: all pairs of eligible units, whatever their number. Taken: all pairs of units with at least one eligible row (no minimum rows per unit is stated; "at least 191 rows" reads as a finding, not a rule).
8. **Label sets.** Jaccard uses the set of `CodaType` over all eligible rows of a unit, all dates, not only the mixable dates. The text says "the two CodaType sets". Alternative: only the 9 mixable dates. Taken: all dates. **(!)**
9. **Log base.** Silent. Natural log; no effect after scaling.
10. **IQR.** Quantile method not stated. Taken: linear interpolation (numpy default), Q75 - Q25. Tiny effect on distances.
11. **Standardise then median, or median then standardise.** Same thing for an affine scaling. Taken: scale rows, then component-wise median per unit (mean of the middle two when even).
12. **Scaling inside the permutation.** Scaling is over all eligible rows and does not depend on the labels, so it is fixed.
13. **Spearman.** Pearson correlation of average ranks. Ties in Jaccard are exact fractions; computed from integers so equal fractions tie (division of equal ratios gives equal floats).
14. **Random stream.** "Python random.Random(91091)", "shuffle Unit labels ... separately within each normalized date". Silent on date order, row order, whether a redraw starts from the observed or from the last labels, and whether single-unit dates use up random numbers. Taken: mixable dates only, in calendar order; rows in source order; each draw is `rng.shuffle` of a fresh copy of the observed labels; redraw the date until the label list differs from the observed one. **(!)** for the exact p, not for the verdict unless p is near .05.
15. **"nonidentity".** Readings: (a) the row-to-unit label vector differs from the observed; (b) the shuffle index permutation is not the identity. Taken (a): "so the null truly changes row-to-unit assignments".
16. **"null rho >= observed rho".** Compared with a tolerance of 1e-12 so that equal rank orders count as ties. The denominator is 10,000 as printed.
17. **An undefined null rho** (all overlaps equal). Silent. Program would stop; not expected.
18. **Leave-one-unit-out.** "rho must stay positive after omitting each unit in turn". Readings: (a) delete that unit's pairs, scaling kept; (b) remove its rows and rescale. Taken (a); (b) also printed as a control. **(!)** only if some deletion lies near zero.
19. **"any unit deletion reverses its sign".** Taken: rho after deletion <= 0 counts as failure ("must stay positive").
20. **Order of verdicts.** Silent when both "fails" and "inconclusive" apply. Taken: the inconclusive gates (units < 8, pairs < 28, multi-unit dates < 8) are checked first.
21. **Name of a pass.** The plan names only "fails" and "inconclusive". If neither applies I write "does not fail (positive relationship that exceeds date-stratified reassignment)".
22. **"A separately implemented check".** Side check, not part of the primary numbers; skipped.

## After the first count

Nothing changed. The program ran once and gave the numbers in result.json. The rescaled leave-one-out control (point 18 b) is still negative for 8 of 10 deletions.
