# Choices for packet 17 (T02, motion and a complete second annotation)

Written after reading the plan, `sources.md`, the column values of `retag.csv` and the shapes, sample rates, gaps and record ends of the eight sensor files, and before computing any count or score the plan asks for. `linked/` is empty, so every rule the plan hands to #1112, #1063 or #655 is unavailable.

Points marked **(!)** are those I expect to move a count or a score.

## Not possible

1. **"S82R allcodas via #1063's workbook join. Audit the 51 anchors first. Count actual URN by side."** S82R is not in the data folder and the join is not described. The audit and the whole secondary ship-noise analysis are not done. The primary contrast does not use them.

## Denominator

2. **"Prechoose alphabetically first tag A, second B per date"** gives 119a→119b, 078b→078c, 090a→090b, 091a→091b. The reverse is run separately.
3. **"every complete S19A A mark with 5 to 40 clicks, positive gaps"**. Complete = the first nClicks−1 gaps are all present and above zero. Later columns are ignored (sw119b line 3608 carries extra gaps after its last click). Rows of B are held to the same standard when they serve as partners or hits.
4. **(!) "external role"**. Taken as `Focal` = 0, so all non-wearer voices together. The alternative is one role per `Whale` label (2, 3, 4 ...). Since "Restrict to wearer calls, then permit all A roles, always preserving A role strata" speaks of wearer against the rest, role has two values: wearer, external. Splitting by `Whale` would thin the strata.
5. **(!) "nearest complete 5–40-click rows on A 1 to 60 s on either side, all roles, with no search for more favorable anchors"**. Distance is onset to onset. Readings: (a) the nearest row among those 1 to 60 s away; (b) the nearest row overall, and fail if it is under 1 s away. I take (a), and rows closer than 1 s are passed over. Bounds inclusive. If the nearest row fails a later test, the target fails and no other row is tried. Equal onsets: lower CSV line.
6. **"Require all three A REC equal"** and **"both B partners in one REC"**: exact text of `REC`.
7. **"Each anchor must have exactly one full partner over B (equal count, gaps within 2 ms)"**. The search covers all complete 5–40-click rows of B, any role, any time. Each gap differs by at most 0.002 s, inclusive, with 1e-9 s for rounding. Two or more partners fail the anchor.
8. **"correct order and B−A offsets within 100 ms"**. Previous partner starts before next partner, and |offset difference| <= 0.1 s inclusive. The projection is target time + mean of the two offsets.
9. **"Both B anchors must be outside the projected ±100 ms scoring window"**: |B anchor onset − projected time| > 0.1 s.

## Motion

10. **"RMS length of successive three-axis tag-frame A increments over [-2.2,-0.2) s, 20 samples and 19 differences, first index ceil(10*t)-22"**. Sensor variable `A` (tag frame), not `Aw`. Sample i is time i/10, counted from zero, on the same clock as `TsTo`. Metric = square root of the mean squared length of the 19 difference vectors. 10*t is rounded to 6 decimals before the ceiling, so 123.4 does not become 1235 by rounding noise.
11. **(!) "#1112 stop and break rules"** are not available. The words suggest an end of valid tag data and a break in the record.
    - Break: I use the two skips named in `sources.md`, 091a at 6,432 s and 078c at 16,346 s. Both show as a single-sample depth jump at 6,432.3 and 16,346.3 s. Runs of missing samples (078b near 3,525 s) are treated the same way.
    - Stop: no release time is given. I use the last sample deeper than 5 m as a stand-in, or the end of the record if that comes first. All annotated calls on these eight tags end well before it. The table of packet 14 marks calls as `release` only on 106a, which I looked at to see whether this gap could matter. It gives no value used here.
12. **(!) "finite coverage with a 30 s safety buffer"**. Readings: (a) from 30 s before the earliest sample needed to 30 s after the latest one, the record exists, is finite, has no break and is before the stop; (b) only the needed samples must be finite, and the buffer applies to the stop alone. I take (a).
13. **"all motion checks including shifts ±0.1 s and prior baseline [-7.2,-5.2)"**. The samples needed run from index ceil(10t)−73 to ceil(10t)−2: the main window, the baseline and both shifted by one sample either way. All must pass point 12.
14. **(!) Motion is required on both tags**, B at the projected time and A at the actual time, also for the primary contrast that only compares B. The plan lists both under one rule ("At projected B time and actual A time"), and the control on A should use the same queries.

## Hit and contrast

15. **"A full hit requires a mark in the anchor B REC within ±100 ms (inclusive) with all gaps matched."** Equal count and each gap within 2 ms, any role on B. "Any start" = any B row of that REC, complete or not, within ±100 ms.
16. **(!) Strata**: date, REC on A, REC on B, A role, exact click count.
17. **"every pair separated by >=2 s on A and >=2 s on B"**: onset to onset on A, projected time to projected time on B. Pairs may share queries.
18. **"higher B movement metric at least 1.5 times the lower, no ties"**: inclusive ratio. A zero metric does not occur in practice.
19. **Score** = hit of the quieter-moving query − hit of the higher-motion query, averaged over pairs in a stratum, strata equal within a date, dates equal. Only strata with at least one valid pair count.
20. **"contributing queries"** = distinct queries that appear in at least one valid pair.
21. **(!) Verdict order.** Support first: at least three dates with >=5 contributing queries each and >=30 in total, otherwise "insufficient support". With support, all of these are needed: mean >= +0.10, every leave-one-date-out mean >= +0.10, at least three dates positive. Any miss "retires the stated contrast". Dates with fewer than 5 contributing queries still enter the mean, because the plan sets the number only as a support condition.

## Reported besides the primary

The reverse direction, wearer calls, all roles, any start, an external full hit, full hits at ±5 s and the comparison by A movement, as cheap extras with the same code. Not done: B movement 5 s earlier, clock shifts of ±0.1 s, the greedy nearest pairs and interval fidelity. None can change the verdict ("No sensitivity can rescue the primary").

## After the first count

No reading was changed and no error was found after the first run. The first run is the reported run. The motion checks of points 11 to 14 removed no query in either direction, so the missing #1112 rules matter only if the real ones are stricter than mine.
