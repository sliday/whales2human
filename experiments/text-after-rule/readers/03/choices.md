# Choices, packet 03 (clock recovery)

Written before any count or score. Looked at so far: column names, ranges, missing values, checksums, row and REC totals of the selected dates (3083 / 3051 rows, 143 / 143 REC labels, as the plan's metadata preflight says), duplicate starts. **(!)** = I expect it to move a count or a score.

1. **"four valid gaps as defined above" (donors) (!)**. Readings: (a) four present positive gaps; (b) four present gaps that also lie in [20,600] ms. Taken: (b). The only limits defined above are [20,600] ms and they are used for prefix and for y ("same limits").
2. **"REC[2:6] earlier ... later ..." and groups (!)**. "group 133b+134a together and 078a+085a together ... as a default". Taken: these are the groups in the primary, so 11 groups: 106a, 114b, 119a, 061b, 078a+085a, 090a (earlier), 091b, 097a, 100b, 115b, 133b+134a (later). The other reading (13 dates as groups, merge only as a sensitivity) contradicts "as a default".
3. **"Leave each group out of its own template search" (!)**. Donors for an issue are all selected rows of all other groups, earlier and later alike. Only the extra score uses earlier donors alone, for later issues.
4. **"later using earlier templates"**. New templates change D and so eligibility for pairing. Taken: rebuild the pairs of the later groups with the new D. The other reading (keep the primary pairs, only change predictions) would break the 5 / 15 ms rules.
5. **Interval ends**. "outside [20,600]" is closed: 20 and 600 are valid. "[A1,A4]" and "[A3,A4]" are closed. "any additional same-role onset in [A1,A4]": any other row of the same REC and the same Whale code, whatever its clicks, start ties included.
6. **Other-role starts (!)**. Counted over all rows of the same REC with another Whale code, also rows that are themselves unusable. Exactly one with B−A3 > 5 ms and A4−B > 5 ms = entry. One start within 5 ms (inclusive) of a boundary, or two or more starts = ambiguous. A start just before A3 (outside the closed interval) does not matter.
7. **REC as the unit (!)**. "Use every selected REC separately" and "Within REC": the full REC string. S19A has a cut label `sw061b00` that merges three REC of S01, and several other labels for sw100b. Taken as they stand. Start times do not overlap between labels of one tag.
8. **"missing A4"**. Fewer than three gaps after truncation at min(nClicks−1, first nonpositive or empty). Positive rounded value: the test for nonpositive is done after rounding to microseconds (no difference expected).
9. **Click times**. A1 = rounded TsTo, then cumulative sums of the separately rounded gaps. Integer microseconds, Decimal with half-even.
10. **21 nearest, ties by file row**. Sort by (L1 distance, row number), take the first 21. Row number = line in the CSV with header 1. Donor order across groups is just file order.
11. **History H**. Same donors, L1 distance on a,b,x with equal weights (no scaling stated).
12. **Clip**. Every predicted wait is clipped to [20,600] ms, including the pair prediction with shared adjustment. D and Y themselves are not clipped (they are inside the limits anyway).
13. **"Require ... on both" for D**. Same strict sign, |D| ≥ 5 ms, |D₁−D₂| ≤ 15 ms, |Δa|, |Δb|, |Δx| ≤ 30 ms, all inclusive.
14. **Greedy pairing across the file (!)**. Edges sorted by (sum of |Δa|+|Δb|+|Δx|+|ΔD|, |ΔA1|, entry line, comparison line), then taken without replacement. Pairs cannot cross REC or role, so global or per-stratum sorting gives the same result.
15. **Complete pairs (!)**. Both y present and inside [20,600] ms. Out-of-range y makes a pair incomplete. "missing" and "out-of-range" are counted separately by arm.
16. **"Average within group then equally across represented groups" (!)**. For each pair the gains |y−H| − |y−(H−D/2)| of both arms, mean over pairs per group, then plain mean over groups that hold a complete pair. The same weighting is used for every number in the verdict (entry gain, opposite, repeat x, shared contrast). Pooled values are reported next to them.
17. **"entry beats opposite and repeating x"**. On the entry members of the complete pairs: group-equal MAE of H−D/2 lower than that of H+D/2 and lower than that of x.
18. **"actual recovery more frequent after entry" (!)**. Group-equal rate of |D+y−Y| < |D| over entry members of complete pairs higher than over comparison members. Not stated whether pooled; both reported, verdict uses group-equal.
19. **Shared adjustment**. H−(D₁+D₂)/4 for both members; shared contrast = entry gain minus comparison gain with this prediction.
20. **"every primary omission positive"**. Leave one represented group out of the group mean, no new matching, no new templates; each value > 0.
21. **Two groups with a delayed pair**. Complete pairs with D>0 (both, since same sign).
22. **Contact screen**. Other-role click times of the same REC, from all valid (truncated) gaps, at t with A4−5 ms ≤ t ≤ A4, for the A4 of either member. "counting only clicks through A4" excludes clicks after A4. Pairs dropped, not rematched.
23. **All-issue scores**. All issues with a usable y, by arm; pooled and group-equal. "All-issue deployment": H−D/2 after entry, H otherwise, gain vs H over all scored issues (group-equal mean and pooled). Opposite control: H+D/2 after entry.
24. **"Report a miss by smallest CSV entry row with worse absolute error"**. Among complete primary pairs, smallest entry line where |y−(H−D/2)| > |y−H|.
25. **Verdict words**. "inconclusive" / "fail" / "exploratory candidate" (if all primary and all three secondary conditions hold). If the primary holds and a secondary does not: "not confirmed".
26. **Header line 1 and digests**: both SHA-256 agree with `tables/experiments__clock-recovery__inputs.tsv`.

## After the first count

No reading and no code changed after the first run. Notes on what the numbers show:

- The rule "additional same-role onset in [A1,A4]" removes no row in either table.
- Group-equal and pooled weighting (point 16) give different primaries (1.558956 against 0.537250 ms). The plan's words settle this: group-equal.
- The verdict does not hang on point 18: recovery after entry is lower both pooled (16 against 17 of 56) and group-equal.
