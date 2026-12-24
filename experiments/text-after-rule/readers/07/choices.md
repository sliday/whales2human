# Choices, packet 07 (written before any count the plan asks for)

Seen so far: column names, ranges and missing values of `sperm-whale-dialogues.csv` (3,840 rows, 219 REC values,
no empty cell, no non-numeric cell, roles 1–11, nClicks 1–29, unused ICI cells are 0, rows ascend in time inside each REC).
Checksum equals the one in the plan. **(!)** = I expect it to move a count or a score.

## What is primary

1. **Two parts.** The plan has an accounting of the published contrast and a "separate" forecast. Only the forecast has a
   pass rule ("Retain the update only for ... Otherwise retire this specific rule"). I take the forecast as the primary result
   and its rule as the verdict. I also do the accounting, because the plan says to verify the parent contrasts first.

## Forecast

2. "Fix the tag with most raw rows per date ... these are 106a, 114b, ..." The tags are listed, so I use the list and only check it
   against raw row counts. Tag = `sw` + digits + letter at the start of REC.
3. "At each annotated first click of B". **(!)** Readings: every row of the chosen tag, or only rows that are usable codas (nClicks ≥ 2 or 3).
   I take every row, also with 1 or 2 clicks, because the plan says "original starts, without outcome-dependent kind, length ... filters".
4. "Tie". Readings: exactly equal TsTo in binary64, or equal within 2 ms. I take exact equality, any other row in the same REC. The 2 ms
   rule is written separately in step 3 for the seven history/target times.
5. "No other role starts in the previous 5 s (left edge included)". Window: 0 < t − s ≤ 5. The difference is computed in binary64 as t − s
   (alternative s ≥ t − 5, could differ only at an exact edge). Same for 15 s.
6. "Its role is A and its opening is N": N is the latest start by any role other than B in that window, A is its role.
7. "No earlier start of that A strictly before N within 15 s of the target": O is A's latest start before N with t − O ≤ 15. **(!)** 15 s runs from
   the target, not from N, as written.
8. P is B's latest earlier start with 0 < t − P ≤ 15. It may lie before, between or after O and N ("Intervening other starts are allowed").
9. Order inside step 2: O absent, O tied, P absent, P tied, as the sentences run.
10. Step 3: "observed second mark strictly before B": nClicks ≥ 2 and onset + ICI1 < t. For a row with one click the ICI1 cell is 0, that is a missing
    second mark. Order: second mark missing or not before t (N, O, P), then gap < 0.015, then the 2 ms rule. Never step back to an older opening.
11. "any two of the six history clicks and target onset differ by ≤0.002 s": all pairs among 7 times, literal binary64 comparison, no tolerance.
12. "missing outcomes ... Score only finite target first gaps in [0.015, 1] s": missing = nClicks 1. Gaps outside the range are counted apart. Edges included.
13. "arithmetic midpoint": mean of the two log predictions = 0.75 P + 0.125 N + 0.125 O.
14. "average scored dates equally": date error = mean over its scored targets, overall = plain mean over dates with at least one scored target.
    "lower overall error than both O-based and P forecasts" uses the same equal-date mean, strict. Pooled mean over targets is reported only.
15. "≥100 outcomes on ≥6 dates": scored targets on the primary tag set, dates with at least one scored target (no minimum per date in the text).
16. "gain ≥0.01 ... positive after every single date deletion": gain recomputed as the mean over the remaining dates, strict > 0.
17. Bootstrap: `random.Random(1866)`, for each draw `choices(sorted_days, k=number of scored days)`, mean of day gains, sorted, indices 249 and 9749.
    "sorted day keys": the key can be `sw106` (the plan calls sw+digits the day) or the calendar date, which sort differently. I take `sw106`.
    It moves only the limits, slightly, and they are descriptive.
18. "None can rescue failure" says that challenges cannot turn a fail into a pass. The text does not say if a failed challenge turns a pass into a fail.
    I read them as reports only, outside the pass rule.
19. Guard 0.25 s: t − (onset + ICI1) > 0.25 for N, O and P, applied as a further abstention after step 3, not as a new search.
20. "require P's second click before O starts": P + ICI1 < O, strict, as a subset of scored targets.
21. "removing every later mark": for each target I rebuild the REC with rows starting at or before t, keep only gaps whose closing click is strictly before t,
    strip the target row to its first click, and compare fate and predictions.
22. Omit 090 and 091: drop both days, no other change.

## Accounting

23. The parent program `score.py` is not available. The plan's text and the linked plan and page of T-1866 describe the rules, I follow the plan's words.
24. "Drop a call if all gaps differ by ≤0.002 s from a kept call of that length in that REC": no limit on the time between the calls. **(!)** for the accounting. Literal binary64.
25. Cross-tag screen: a call that survives within its REC joins the REC list even if the cross-tag screen then drops it. The cross-tag comparison runs against calls
    that survived both screens, same day, same n, another tag, in file order.
26. "Kind is n and the vector of flags gap >1.5 times its call median": usual median (mean of the two middle ones for an even number of gaps).
27. "require another REC that day and another day": another REC (day) with at least one retained call.
28. Near 0 < t_B − t_A ≤ 5, far |difference| > 15, both from the retained set, other role, same REC.
29. Pair weight = 1 / (near calls of B × eligible B on that date × dates). F is B's mean distance over all far calls of other roles, S over far calls of A's role.
30. "fewer than two, at least two but short of the last, and all": count of A's click times strictly below t_B. With the guard: t_B − click > 0.25.
31. "The extra screen is the main audit": the partition is reported on the cross-tag screened view.
32. "signed share of the original total": all-marks S−D contribution divided by the total contrast of the same view.

## After the first count

No reading and no code was changed after the first run. The rebuilt parent contrasts are 0.047811 and 0.052283, equal to the plan's
+0.04781 and +0.05228 at five decimals, so choices 24 to 28 agree with the parent.
