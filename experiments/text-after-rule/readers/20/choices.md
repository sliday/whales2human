# Choices, packet 20 (written before any count the plan asks for)

Looked at so far: the click table read once (checksum matches the source text; nine tags kept in `clicks.npz`; no missing values, times strictly rising in each tag), the first and last click and depth range of each tag, the structure of the S160W file (checksum matches), and which clock position its minute rows have. No buzz, hunt, moment or score counted. The plan prints its number of buzzes per date (254, 186, 366, 17); I have seen them and do not use them to pick a reading.

**(!)** marks a point that I expect to move a count or a score.

## Lists, clocks, buzzes, hunts

1. **Common clock.** Tag time + the printed seconds. No drift.
2. **"after both lists have begun ... before the first one ends".** The list is the click list, so it begins at its first click and ends at its last. Another reading (a linked page, T-1445, says for *that* study that a record begins at second 0 of the tag) would move the start and the phase of the 5 s grid. The plan does not hand this over, so: first click. **(!)** small, it moves the grid by up to 5 s, and moments at the start of a list.
3. **Grid.** One grid per pair of tags: later first click + 70 s, then every 5 s, up to earlier last click - 130 s. The plan does not say where the 5 s steps are anchored; "every 5 s from ..." is read as anchored there. **(!)** small.
4. **Buzz.** Ten or more consecutive gaps, each < 0.1 s, form a run (at least 11 clicks). Then runs whose distance (last click to next first click) is < 1 s are joined. Other reading: join first, then ask for ten gaps. Taken: qualify first, "Runs" being the things just defined. Length = last click - first click of the joined run, including the slower clicks in between.
5. **Hunt.** Split where a gap between clicks is >= 480 s. All clicks count, buzz clicks too. "lasting": last - first click >= 600 s. Median depth over the clicks (not over time) >= 200 m. **(!)** small.
6. **Depth at a moment.** Linear between the last click at or before and the first click after; valid if at least one of the two is <= 10 s away; before the first or after the last click of the tag it is missing.

## Moments

7. **Sender condition** at m - 5 s: inside a hunt (between its first and last click) and depth >= 200 m.
8. **(!) Listener at 200 m or deeper.** "the listener is in one hunt at that moment and 60 s later, at least 60 s into it, and at 200 m or deeper". Two readings: the depth limit at m only, or at m and at m + 60 s. Taken: at m only. The forecast rule has the same limit at the moment of the forecast, and a limit on the outcome would drop whales that rise.
9. **30 m apart.** Sender's depth at m - 5 s (as heard) against listener's depth at m.
10. **(!) "every depth needed below exists".** Taken: the depths of the forecast and the score: sender at m - 5; listener at m, m - 60, m - 20, m + 60. Two other readings: also the depths of "the minute before" (back to about m - 125 s minus a buzz length), or also m + 120 s for the side report. The plan starts moments 70 s after the lists begin and 60 s into a hunt, which has no room for the minute before, so I take it that a moment does not need it. The upper margin of 130 s would leave room for m + 120, but that belongs to a side report.
11. **(!) Baseline minute.** Taken: the row of S160W (`mtab`) of that tag with `datetime` <= m < `datetime` + 60 has `fitBool_baseline` true. `datetime` is the start of the minute: `depth_first` equals the click depth at that second (median difference 0.2 m), and not 60 s earlier or later. The plan does not name the column. Moments outside all rows are not baseline. Both whales are checked at m, not at m - 5 and not at m + 60.
12. The outcome minute (m to m + 60) may leave the baseline minutes. The plan asks only for "at that moment".

## Cases

13. **Case.** Buzz end e. First counted moment with e + 5 <= m <= e + 10. The grid has one such moment (two only if it falls exactly on the border). If it is not counted, the buzz gives no case.
14. Two buzzes whose ends fall in the same 5 s give the same moment twice. "For each buzz": both count.
15. All cases weigh the same in the mean, so dates with many buzzes weigh more ("Mean over all cases").
16. A buzz is not asked to lie in a hunt itself; the sender condition at m - 5 does that nearly always.

## Forecast and score

17. **Forecast.** Least squares on 1, d60, d20, x, x^2, L, L^2 with d60 = z(m) - z(m-60), d20 = z(m) - z(m-20), x = z(m) - median, L = ln(minutes since the first click of the hunt). The median and the unit of L do not change the fitted values, because x with x^2 and L with L^2 are both in. Median taken over the fit moments.
18. **(!) Fit moments.** For each hunt: start + 60 s, then every 5 s, to end - 60 s, listener >= 200 m, depths at m, m +- 60, m - 20 exist. The phase is my choice. All hunts of the tag's whole record, also those without a partner tag and, off Norway, those outside baseline minutes: the plan says "all its hunts".
19. **Score of a moment.** s = sign(sender depth at m-5 - listener depth at m); score = s * (z(m+60) - z(m) - forecast). Overshoot past the sender's depth still counts as toward.
20. **(!) Chance.** For each sender-listener direction the counted moments form a ring (index 0..n-1, holes closed). All cases of the direction move by the same step k, uniform on 24..n-24 (two minutes = 24 moments, "going round" also from the other side). Directions move independently in each draw, 4,999 draws, seed 20261224 (the plan names none). p = (1 + draws with mean >= observed) / 5000. A direction with n < 49 cannot be moved by two minutes both ways; then k is uniform on 1..n-1 (if that happens I say so).
21. "Score above chance" = observed mean minus mean of the draws.

## The minute before

22. **Where it lies.** From b - 60 to b with b = m - 5 - L, L = median length of all buzzes of the sender's list. It uses m - 5 in place of the true end, so it is defined for every counted moment and can be shuffled.
23. **(!) Direction.** "The same score": the text does not say if "toward the sender's depth" uses the depth of the case or the depth one minute earlier, or the listener's side at m or at b - 60. Taken: direction s of the case. The question is whether the whale was already going to the place of the buzz.
24. **(!) Missing values.** The forecast at b - 60 needs the listener at b - 120, b - 80, b - 60 and b, with b - 60 after the start of the same hunt. Where one is missing the case has no minute before. The comparison (after minus before) uses the cases that have both, and in each draw the moments that have both.

## Decision

25. Condition 1 uses p of point 20. Condition 2: observed mean minus mean of the draws stays above 0 without each one of the four dates. Condition 3: one-sided p of the paired difference on the same draws.
26. p > .05 gives "not supported", whatever 2 and 3 say. "Only the first: inconclusive" - the first and one of the two others is not named; I would call it inconclusive too.
27. The far pair (needs S148M) is left out. It never decides. The side reports are skipped, as are the made-up worlds. For "what size it could have seen" the plan has its table.

**Linked texts.** The plan states buzz and hunt itself. It hands the clocks to T-1284, T-1229 and T-1328 but prints them. No rule was needed from a linked text. "Baseline minutes from S160W": that `fitBool_baseline` is the column is confirmed by `sources.md` and the linked plans on the same file.

## After the first count

- No reading and no number was changed after the first run.
- My cases by date: 254, 186, 367, 17 = 824. The plan prints 254, 186, 366, 17 = 823. One more case off Norway. I did not look for the rule behind it.
- A recount with plain loops that shares no code with `calc.py` (same readings) gives the same cases in all 12 directions and the same score, 2.485992 m. It did not repeat the shuffles.
- Every direction has far more than 49 counted moments, so the fallback in point 20 was not used.
- The mean of the draws is not zero (+1.12 m), so "the score" and "the score above chance" differ: +2.49 m and +1.36 m.
- The difference after minus before is large (+7.9 m) but large in the shuffles too. With the direction of the case (point 23) the minute before is taken from whales that end at least 30 m away from the sender's depth, which pulls it below zero anywhere. Another direction rule would change this number, not the verdict, which p of condition 1 decides.
