# Packet 10 (state before joining) - choices written before any count

Looked at so far: column names, ranges, missing values, number formats of the coda table; layout, sample rate, length, first and last depth and tag motion of the sensor files (to place attachment times); checksums (all listed ones match). No interval, event or score computed yet.

## Missing input

A. **(!) On/off times of the tags.** Plan: "Require [t-60,t] within [on+30,off-30] seconds from @yesetsissenov's #1632 estimates (deployments.csv SHA256 a0b4...)". That table is not in the packet, not in `tables/`, not in the source folders, and no linked text prints the numbers. The rule cannot be followed literally. Readings: (a) stop; (b) use the whole file; (c) estimate on and off from the pressure trace. Taken: (c), as a stated substitute: on = first sample at or after 5 s with raw p > 2 m, off = last sample with raw p > 2 m. Why: in 106a, 119a, 078b, 091b, 061b and 114a the record starts while the tag lies still in the boat (flat depth, almost no change in acceleration), then handling, then the first immersion. The first 5 s are skipped because sample 0 is often a spurious depth. (b) is printed as a control. Expected to move the primary counts by a few events on 106a and 091b (first codas within about a minute of the first immersion) and on tags whose codas begin soon after the file starts (097a, 100b, 115b, 134a, 085a).
B. The programs of #737, #1336 and #1797 are not available. The parent comparison is rebuilt from this plan's text only.

## Parent comparison

1. **Tag dates.** Most common S01 `Date` (day-first) among the tag's codaNUM2018. S19A's own `Date` is not used. sw133b (all roles unknown) counts for duplicates and clusters only.
2. **Reach.** TsTo + gaps up to the first gap <= 0 or min(nClicks-1, 40). Complete if all nClicks-1 gaps are positive and nClicks <= 40. Exact decimals.
3. **Clusters.** All rows of the tag, also unknown role and incomplete, in order TsTo then line. A row joins if start <= running largest reach + 30 s (inclusive).
4. **"cluster end".** Readings: (a) largest reach in the cluster; (b) that plus 30 s. Taken (a), the last known click. **(!)**
5. **Duplicate flag.** Wearer row (Focal 1) against any row of any role on another tag of the same date, same nClicks, each of the first min(nClicks-1, 40) stored gaps within 2 ms inclusive. Both rows flagged. Clock offsets not checked. Zero gaps are compared as stored.
6. **Block.** Only incomplete A rows (Focal 0), [reach, reach+7 s). Incomplete unknown rows do not block. Incomplete B rows do not block and give no origin, but count as "next B". **(!)**
7. **Reject an origin** if a flagged row on the tag has start <= E and reach >= E-60 (so a flagged B rejects itself), if the next B on the tag starts at or before E, or if E lies in a block.
8. **Limit.** min(E+60, cluster end, first block start > E, first flagged start > E). "next block or flag start": the starts of the next block and of the next flagged row. Follow-up must be > 0.
9. **Event.** Next B in the same cluster with start <= min(E+60, cluster end, next block start) and strictly before the next flagged start. The interval then ends there. A next B exactly at the limit counts.
10. **Risk set.** All intervals of the same tag (all recordings of it) with length >= wait - 1 ns, own one and singletons included.
11. **H columns.** (i) |due - t| <= 0.5 with due = last B start + last B spacing, spacing 1.5-8 s inclusive, both in one cluster; 0 if missing. (ii) due missing. (iii) log1p B starts in [t-60,t). (iv) log1p A starts in [t-60,t-1). (v) any projected A beat within 0.5 s of t. All known-role starts before t on the tag, also flagged, incomplete and from earlier clusters. Counts exact, due and beats in floating point.
12. **A beats.** Consecutive starts of one `Whale` label among Focal 0 rows of the tag, spacing d in 1.5-8 s, second start < t. Beats at second start + d and + 2d, kept if the beat is at most 12 s after the second start. Other reading: t at most 12 s after the second start. A later start of the same whale does not cancel earlier beats. **(!)** small.
13. **Gain of the gate.** "mean held-date log probability gain ... per return": mean over all events pooled, each scored by the fit that left its date out. The equal-date mean is printed too. **(!)**
14. **Fit.** Sum of log softmax terms minus half the squared slope norm, no scaling, Newton to convergence. Hold out whole dates.
15. **If the gate is missed.** The plan says "Gate on 1,002 intervals, 959 events and ... .05017" but not what follows. I report the mismatch, change nothing, and go on.

## Primary set

16. **Tags.** Those with intervals, without 078c, 091a, 133a. 12 May 2016 therefore drops out.
17. **Screen per member and event**, since t differs: t-60 >= on+30 and t <= off-30, and finite M columns for all four lags. Then drop the event if its own member is out or no rival is left.
18. **Last sample strictly before x** (first sample at time 0): index ceil(x*fs)-1, exact.
19. **O.** log1p B starts [t-12,t); E minus last B start; min(|due-t|, 4), 4 if missing.
20. **M, nine columns.** log1p max(p,0); p<1; p>10; (p0-p20)/2; (p0-p100)/10; pitch0; pitch0-pitch20 (no wrapping, pitch lies in +-pi/2); log(1e-10 + mean step of A) over k=0..10 (10 steps) and k=10..20 (10 steps). Raw p, no offset correction. File pitch is in radians (range +-1.57).
21. **G(level)** = pooled mean per event of log p with C minus without C, both refitted. Same for displaced C [t-9,t-8) on top of H+O+M. State gain = H+O+M minus H, without C.
22. **Largest date** = most primary events, earliest on ties; removed from training and scoring, then refitted. "Range deleting one scored date" leaves the fits alone.
23. **Same-REC repeat.** Members limited to the REC of the event's origin row, event needs a rival.
24. **C varying.** At least two different C values in the event's primary risk set.

## Disagreement check

25. Parent intervals grouped by tag and REC of the origin row, ordered by origin, paired 1-2, 3-4; an odd last one is left. Shorter length must end in an event, be > 0 and be more than 1 ns below the other length. Both members must be in the primary set of that event. **(!)**
26. Scores are the linear predictors of the held-date fits. A disagreement needs strict and opposite signs. "C alone" is a fit with only C.
27. "state wins most disagreements": H+O+M right in more than half.

## Verdict order, fixed now

28. Fewer than 100 primary events with C varying, or fewer than five such dates: the gain test is inconclusive. Otherwise the state explanation holds if G(H)>0, state gain >0, G(H+O+M) <= G(H)/2 overall and after removing the largest date, and state wins most disagreements. If a gain condition fails: "retire this quantitative prediction". If only the disagreement check is short of 20 (or five dates): inconclusive.
29. "Residual timing advantage": G(H+O+M) > 0 and above the displaced gain, positive on more than half of the dates, without the largest date, and at all four lags.
30. Prefix invariance and the independent recount are side checks; skipped.

## After the first count

- The parent gate came out as printed at the first run: 1,002 intervals, 959 events, pooled gain 0.050174 (equal-date mean 0.056685). No reading was changed.
- After the first run I removed two leftover lines from `calc.py` and added one descriptive count (pairs in which the first member was shorter). All earlier numbers are identical.
- That count was added after seeing that the state score was right in only 152 of 419 pairs. Cause: in a pair of neighboring waits, the first wait sets the "due" time of the second. When the first is the shorter one, the second looks exactly due at that moment, so the scores favor the wrong member (42 of 227 right). When the second is shorter it is 110 of 192. The disagreement check as written therefore leans against any model that uses "due". It does not affect the verdict, which already follows from the gains.
- Point A stays open: with whole-file bounds instead of my substitute there are 886 instead of 861 primary events, G(H) .045528, G(H+O+M) .044006. The verdict is the same.

## Second run, with the table

Written after the first run's results were known and before anything was computed with the table. `tables/deployments-1632.csv` was missing from the packet at first and was added later by the coordinator. SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee, the one in the plan. It replaces substitute (c) of point A. No other reading changes.

- **On** = `on_whale_s`, **off** = `off_whale_s`, both read as seconds on the tag's own clock (the sensor file starts at 0, no shift). Rows are matched by tag name (`sw14_106a` = `sw106a`).
- **Rule** as in point 17: t-60 >= on+30 and t <= off-30, both inclusive, for each member at its own t.
- **Not used:** `off_from` (posture, by eye, end of record), `floating_by_s` and `note`. The plan says "Use only those bounds". The plan's own exclusions (078c, 091a, 133a) stay, and no tag is dropped because of a note.
- **on = 0** is taken literally, so t >= 90 s there. I do not skip the first seconds of the file.
- **Gaps.** Only `floating_by_s` and `note` have empty cells. Every tag with parent intervals has a row with both bounds, so no rule for gaps is needed. If a tag had no bounds, its members would count as missing.
- `calc.py` gets an option `--table FILE`. Without it the program still gives the first run.

### After the second count

- No coding error found and no reading changed. `calc.py` without `--table` still prints exactly the first run.
- Against the first run, 16 April 2014 falls from 65 to 46 primary events (the table's off on 106a is 30,598 s, my substitute had 31,504 s), 2 March 2015 rises from 361 to 378 (on is 0 instead of 109.6 s) and 24 April 2016 from 1 to 2. All other dates keep their number of events.
