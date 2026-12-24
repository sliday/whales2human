# Choices, packet 08 (written before any count the plan asks for)

Seen so far: columns, ranges and missing values. S19A has 3,933 rows on 23 tags, Focal is 1.0, 0.0 or empty (157 rows), Focal 1.0 always goes with
Whale 1, nClicks 3–54, 14 rows of the whole table have a zero among their first nClicks − 1 ICI fields, some dates use Hebrew month names.
All 21 listed S06 files read at 10 Hz with finite p (some negative values and drops outside the attached span). Checksum of the CSV equals the pinned one.
**(!)** = I expect it to move a count or a score.

1. **Tags.** "Include only these tags": the 21 listed ones. 133b and 134a (12.5 Hz) are not scored.
2. **Focal row.** "Focal 1.0 with Whale 1". Rows with empty Focal are neither role and are left out.
3. **"undisputed focal row"** **(!)** The word is not defined. I read it as: Focal 1.0 with Whale 1, and not hit by the cross-tag rule ("discard a coda if a focal coda
   on another tag that day ... matches every gap within 2 ms"). The rule is symmetric, so both copies go. No check against S01 roles, none is asked for.
4. **Screen partners.** "Use all focal rows of 4–41 clicks on other tags for this screen, regardless of their eligibility": Focal 1.0 rows on any tag in the table with the same day,
   also tags outside the panel, also rows outside the span, shallow, or with a zero gap. All first nClicks − 1 stored gaps are compared, |difference| ≤ 0.002 in binary64, no tolerance.
   The program of #58 is not available, the plan's sentence is complete enough.
5. **"that day"**: tag number without its letter (sw119), because the Date column mixes spellings. Same grouping either way.
6. **"Read 4–41 clicks and the first nClicks minus one positive ICI fields."** **(!)** Two readings: the first n − 1 fields, which must all be positive, or the first n − 1 fields among the
   positive ones, skipping a stored zero. I take the first: a row with a zero gap is dropped. At most 14 rows in the whole table are concerned.
7. **Marks.** t1 = TsTo, t2 = t1 + ICI1, t3 = t2 + ICI2, t4 = t3 + ICI3. "gaps one and three" are ICI1 and ICI3. Direct marks are t1 and t3.
8. **Clock.** "each tag's own unshifted clock" and "sample zero at zero and floor 10 times seconds": p[floor(10·t)] in binary64, no smoothing, no surface correction, no interpolation.
9. **Span.** [on_whale_s + 30, off_whale_s − 30), all four marks inside. The 30 s are taken off also where on_whale_s is 0, as written.
10. **Skips.** "Exclude windows touching 6432 ± 30 s on 091a and 16346 ± 30 s on 078c": the window is [t1, t4], dropped if it meets the closed interval.
11. **"both pressures ≥ 1 m"**: p at t1 and p at t3, for the call's own depths. The shifted depths come from eligible calls, so they satisfy it too.
12. **Band.** low = max(0, 2p − 2L − 4)/1550 − 0.002, high = (2p + 4)/1450 + 0.002, both edges closed. ICI1 uses p(t1), ICI3 uses p(t3).
    2 ms is added after the division by speed, as the sentence runs. A negative lower edge is left as it is, all gaps are positive.
13. **Control.** For call i: mean fit of its two gaps with the depth pair of every other eligible call on the same tag (all n − 1 nonzero circular shifts). Tags with one eligible call are dropped.
14. **Averages.** **(!)** "Average eligible units within date": all scored calls of a date pooled over its tags, each call one unit (not tag means first). Then 31 March with 1 April and
    7 with 10 April: plain mean of the date scores available. Then equal mean over groups. Gain = fit − own control mean, averaged the same way.
15. **Verdict.** "gain ≥ 0.02 in equal-group double-fit fraction with L = 15, positive after any one group is removed and positive overall at 5 m." Leave-one-group-out uses L = 15, strict > 0.
    "inconclusive under six groups or 100 openings": counted on scored calls after singleton tags are dropped, and checked first.
16. **First-gap fits alone** are reported with the same averages and are not part of the verdict.
17. **Independent check.** Solve for depth: ICI fits if 725·(d − 0.002) − 2 ≤ p ≤ L + 2 + 775·(d + 0.002). All call × depth decisions are compared.
18. **"Report a failing prefix and any apparent hit"**: I print the first scored call in panel order without a double fit and the list of calls with one.
19. **Attachment table**: `tables/experiments__behaviour-labels__deployments.csv` as given, the notes in it are not used as extra exclusions.

## After the first count

No reading and no code was changed after the first run. 24 April 2016 (115b) gives no eligible call, so 10 of the 11 possible groups are scored.
