# Choices for packet 14 (T02, retention of coda pace across a pause)

Written after reading the plan, its linked texts, the source notes and the column values of `retag.csv`, the context table and S01, and before computing any count or score the plan asks for.

Points marked **(!)** are those I expect to move a count or a score.

## Panel

1. **"Start with all Whale=1 S19A rows sorted by TsTo then CSV line per Tag. Never bridge a rejected wearer row."**
   Readings: (a) build the sequence from all Whale=1 rows, mark each row eligible or not, and a target must be the very next row after an eligible one; (b) drop ineligible rows first. The words rule out (b). I take (a). All 23 tags are read. sw133b has no Whale=1 rows, so it drops out on its own.
2. **"dual_credit 0, motion ok, depth present"** come from `retag_context.csv`, joined on `row` = CSV line with the header as line 1. The join is exact on tag for all 3,933 rows. No rule text is needed from `caller-depth.md`; that page only names the table.
3. **"Eligible rows have ... a four-digit IDN except 0000/9999, one alphabetic Unit"**. Unit must be one letter, so `ZZZ` fails and `U` passes. IDN 9999 (all of sw103a) fails, so 2016-04-12 cannot contribute.
4. **"nClicks 3–41 and first n−1 ICI all positive"**. A zero inside the first n−1 gaps rejects the row even if a later column holds the missing gap. Gaps beyond n−1 are ignored.
5. **"Target immediately follows an eligible wearer series of same ID, named type and count"**. Not said whether the target must itself be eligible. It needs a pace, an ID, a type and a count, so I require it to be eligible too. "Named type" is `guy_coda_type`.
6. **Pause g** = target TsTo − (previous TsTo + sum of its first n−1 gaps), strictly positive. Double precision on values as stored.
7. **"registered development and spent S19A encounters"** maps each Tag to a date by the `views` column. Two tags on one date pool into that date. The `Date` column is not used.

## Prediction 1

8. **(!) "median m of at least two earlier eligible same ID/type/count x within tag ending strictly before the previous onset. Earlier references may span other types."**
   Readings: (a) any earlier eligible matching row in the tag, also from before a rejected wearer row or a record change; (b) only rows in the same unbroken run, because of "never bridge". I take (a): "within tag" states the window, and the bridging rule is about the consecutive pair. The previous series itself is not a reference, because its end is not before its own onset.
9. **(!) "First 10 eligible targets per tag per pause stratum for (1)"**. Not said whether the cap also applies to the rows used for choosing parameters. I apply it once, in time order, and use the capped rows both for choosing on the other dates and for scoring. "Sensitivities restrict these scored rows without tuning again" suggests one row set.
10. **"over other dates (omit adjacent dates too, tie first listed)"**. Adjacent means calendar dates one day apart: 2015-03-31 with 2015-04-01, and 2016-05-12 with 2016-05-13. A date counts as "other" only if it has scored rows. Ties take the smaller w or t, which is listed first. Exact ties are judged with a 1e-12 tolerance.
11. **"Require hard to reduce error >=5% against each smooth, mixture and p"**. Readings: (a) against the chosen member of each family; (b) against every one of the 11 smooth curves and 5 mixtures. I take (a), since "Choose each family's lowest" defines the family forecasts. Reduction = 1 − (equal-date mean error of hard) / (equal-date mean error of the comparator).
12. **(!) "at least four dates with observations on both sides of the chosen cut within day"**. The cut differs by excluded day. I use the cut chosen for that day, and count days whose own scored rows have at least one g < t and one g >= t.
13. **m alone (w = 0)** is listed among those compared, but not in the requirement. Reported only.
14. **"Check same restored record and depth band"**: reported as a restriction of the scored rows with the same forecasts. Restored label = `sw061b` + characters 7–9 of the S01 REC, only for the truncated `sw061b00`. Other labels are kept whole, so a suffixed and an unsuffixed label of the same recording count as different. It is not said if this check must pass for a lead. I report it and do not let it decide. Bands use previous and target depth.

## Prediction 2

15. **(!) "Require five uninterrupted eligible matching prior series each separated by positive pause, including to target."** The five rows directly before the target in the Whale=1 sequence are all eligible, all share ID, type and count with the target, and all five pauses are positive. I do not also require the two earlier references of prediction 1, since the plan does not ask for them here.
16. **"First 20 per tag"** in time order, same rows for choosing k and for scoring, as in point 9.
17. **"Require >=5% reduction vs last only by selected k"**. Last = k=1. The fixed decaying weights (1, .5, .25, .125, .0625 divided by their sum) are reported only.
18. **"Check same REC across all six"** uses the restored label. Reported only.

## Prediction 3

19. **(!) "Same eligible cases as (1) but require >=5 clicks"** with **"first 20 per tag for (2) and (3)"**. Readings: (a) take all cases that qualify for (1) before the stratum cap, keep those with >=5 clicks, then the first 20 per tag; (b) start from the capped rows of (1). I take (a), because the evaluation gives (3) its own cap and (3) must not use the target pause, on which the strata rest.
20. **Outcome** = |target x − p| >= ln 1.15, inclusive.
21. **(!) Ridge fit** uses the same capped rows of all other nonadjacent dates, each date weight one, split equally over its rows. Loss = weighted sum of squared errors + 0.5 × sum of squared slopes on standardized predictors. The intercept is not penalized. Prediction clipped to [0,1].
22. **"log(mean last two gaps / mean remaining gaps)"** is computed for the previous series. "Its absolute deviation from the median of that contrast in the same earlier series defining m" = |contrast of previous − median of the contrasts of the reference rows|. "Add" means both terms join the baseline predictors.
23. **Constant** = mean over training dates of the date prevalence. Reported only.

## Verdict

24. **"Require >=4 test dates, positive gain after every single test-day deletion using fixed predictions and upper fraction <=.025 for all date-wise gain sign flips"**. Gain per date = comparator's date mean loss − candidate's. Sign flips enumerate all 2^D patterns; fraction with mean >= observed, tolerance 1e-12. For (1) it must hold against all three comparators, for (2) against k = 1, for (3) against the baseline.
25. **(!) "No support means inconclusive."** Readings: (a) too few dates (fewer than four test dates, or for (1) fewer than four dates on both sides of the cut) is inconclusive, and enough dates with a missed threshold is simply no lead; (b) any miss is inconclusive. I take (a). `pace-bracket-plan.md` puts it the same way ("Less support is inconclusive, missed performance retires rule"), but I read it only as a hint, not as a rule handed over. The plan gives no words for a miss with enough dates. I write "no lead".
26. The plan gives no joint verdict for the three predictions. I report each, and call the whole a lead only where one of them is a lead.

## Not done

The independent check program, the printing of case keys and any side analysis beyond the restricted scores above.

## After the first count

No reading was changed and no error was found after the first run. The first run is the reported run.
