# Choices, packet 09 (both silent)

Written before any dive, stretch or silence was counted. Looked at so far: tag names, row totals, ranges, duplicate and missing values of `clall.txt` (read once, checksum agrees, needed tags cached in `cache.npz`). **(!)** = I expect it to move a count or a score.

1. **"Clocks, dives and the rule for shared clicks are those of T-1229 ... unchanged"**. The code is not here. Taken from `linked/experiments__companion-stop__plan.md`, "Exact definitions" and "Groups": sorted unique times; a usual click has no neighbour within 0.2 s; a dive is a run of usual clicks with every gap under 480 s; it hunts if last minus first ≥ 600 s and the median depth of its usual clicks is ≥ 200 m; clock offsets of eight dates.
2. **Clock of sw19_241a/b**. T-1229 has none (Norway left out there). Taken from `linked/theories__failed__coda-1147.md`: b + 4,230.11 s.
3. **Nine dates, 14 pairs**. The plan does not list them. From `linked/theories__current__hunt-together.md` and T-1229's clock groups: 2002 a/b, a/c, b/c; 119a/b; 061b/c; 078 a/b, a/c, b/c, c/d; 090a/b; 091a/b; 140a/b; 241a/b; 215a/b. That makes 14. (sw15_061a, sw15_090c exist in the file, no clock given, not used.)
4. **Complete dives or all hunting dives (!)**. T-1229 scored only complete dives (both ends seen). This plan says "inside a dive of ten minutes or more at 200 m or deeper". Taken: all hunting dives, also the first and last of a record. Nothing here depends on a seen start or end.
5. **Two different dive rules read into "at 200 m or deeper" (!)**. Readings: median click depth of the dive ≥ 200 m (T-1229), or each second at ≥ 200 m. Taken: the median, since dives are "those of T-1229".
6. **"together for at least ten minutes"**. For each dive of one and each dive of the other: overlap on the common clock from the later first click to the earlier last click, ≥ 600 s. Each overlap is one stretch. Its length counts before shared clicks are left out.
7. **sw15_091a (!)**. "only times after 6,432 s are used". Taken: the overlap is cut to begin at 6,432 s of a's own time, then the ten minutes are tested. Dives themselves are built from the whole record.
8. **sw15_078c (!)**. Not mentioned in the plan. It is part of T-1229's clock rules: with a and b only dives of c that end by 16,316 s, with d only dives that start from 16,376 s. Applied.
9. **Air guns 2002 (!)**. T-1229 drops moments before 15:20 local time. The plan takes over only clocks, dives and shared clicks and does not mention air guns. Taken: not applied. Would cut stretches of 2002-09-11.
10. **Shared clicks: which dates (!)**. T-1229 uses the rule "only on the seven dates with clocks from shared clicks". Here "a click that both tags list ... 1 to 10% of a date", said of all dates. Taken: applied to all nine dates and all 14 pairs, each pair for itself.
11. **Shared clicks: the rule**. Five consecutive usual clicks of one tag whose four gaps equal four consecutive gaps of the other tag within 2 ms each, first clicks within 2.5 s on the common clock. All five clicks count as shared, on both lists. Left out: every second within 10 s of a shared click of either list (each on its own tag's time moved to the common clock).
12. **"the whale's own clicks" (!)**. Readings: all listed clicks, or only usual clicks. Taken: all listed (unique times), also buzz clicks. The plan says that on dates whose lists hold buzzes "a gap is a real silence", which is only true if buzz clicks count. Shared clicks stay in the list of both.
13. **"a second inside a gap"**. Seconds are one-second bins from the start of the stretch, whole ones only. A bin is silent if its middle lies in a gap ≥ 5 s. (Other reading: the whole bin inside the gap. That would shorten each silence by about one second in the seen and the expected.) A bin is left out if its middle is within 10 s of a shared click.
14. **Rolling and the seconds left out (!)**. Readings: (a) first drop the left-out seconds from the stretch, then roll what remains of the second whale's record; (b) keep the clock, roll the whole record and count only in the seconds that stay. Taken: (a), since the seconds are "left out" and rolling should "keep each whale's own silences", which only (a) does exactly.
15. **"rolled inside each stretch by 60 to 300 s either way"**. Circular shift by a whole number of seconds, uniform on 60…300 with a random sign, drawn anew for every stretch and draw. A stretch with fewer remaining seconds is rolled modulo its length.
16. **"the second whale"**. The later letter of the pair.
17. **Ratio (!)**. Per date: seconds are summed over all stretches and pairs of the date; ln((seen + 60) / (expected + 60)); plain mean over the nine dates; exp. "With 60 s added to both" is taken per date, not per stretch. Expected = mean of the 19,999 draws.
18. **p**. One-sided, (1 + draws at or beyond the seen value) / 20,000. Each draw is scored like the seen data against the same expectation.
19. **Limits**. Seen mean logarithm ± 1.96 standard deviations of the draws' mean logarithms, then exp.
20. **"below 1 on the three dates with buzzes" (!)**. Readings: the mean ratio over 2018, 2019 and 2021 is below 1, or each of the three is. "The reading needs these three to point the same way" could mean each. Taken for the verdict: the ratio of the three together; each is printed too.
21. **"below 1 without any one date"**. Nine omissions, each ratio < 1.
22. **Far pairs**. sw17_182a/b and sw17_186a/b ("recording origins from T-119") have no clock in any text given to me. The control cannot be computed. It does not decide.
23. **Gaps of 10 s or more apart**: only "if the ratio is low". Done only in that case.
24. The printed 86 stretches and 39 hours were read before the count. They will not be used to pick a reading.

## After the first count

No reading changed. The first run gave 100 stretches and 47.26 hours (45.36 after leaving out shared clicks) where the plan prints 86 and 39. Point 4 was kept as written before the count.

Afterwards a block `--variants` was added to `calc.py` to see which open point moves what. The main numbers are identical before and after that edit (files compared byte by byte). None of these decides:

| Reading | Stretches | Hours | Ratio (limits) | p high | Verdict |
| --- | ---: | ---: | --- | ---: | --- |
| as taken | 100 | 47.26 | 1.1046 (1.0176–1.1991) | .0058 | Silent together |
| only complete dives (point 4) | 86 | 40.59, 38.80 kept | 1.1178 (1.0275–1.2161) | .0026 | Silent together |
| 2002 only after 15:20 (point 9) | 84 | 40.21 | 1.0981 (1.0121–1.1913) | .0072 | Silent together |
| both of these | 73 | 34.44 | 1.1048 (1.0147–1.2029) | .0060 | Silent together |
| no shared-click rule on 2002 and 2019 (point 10) | 100 | 47.26 | 1.1097 (1.0225–1.2044) | .0041 | Silent together |
| rolled on the clock (point 14) | 100 | 47.26 | 1.1143 (1.0245–1.2120) | .0034 | Silent together |

So the printed 86 stretches fit "complete dives", a word the plan does not use. The text alone did not tell me.
