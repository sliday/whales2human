# Choices, packet 05 (written before any count the plan asks for)

Looked at so far: column names, value ranges, missing values, checksums (both match the plan), the form of `REC`, `Tag`, `Date`, and that rows are in time order inside each REC (S01) and each Tag (S19A).

**(!)** marks a point that I expect to move a count or a score.

1. **(!) What a "copy" is compared with.** Plan: "Drop within-`REC` copies (`<= 2 ms` max ICI diff for same `(REC, nClicks)`)", "keeping the first occurrence".
   Readings: (a) go down the file, drop a row that matches a row *already kept*; (b) drop a row that matches *any earlier row*, kept or not (chains); (c) keep one row per connected cluster.
   Taken: (a), the usual meaning of "keep one copy, the first". The same for the cross-tag pass.
2. **(!) No time condition on a copy.** The plan gives only click count and gaps. Two different calls of one whale in one REC (or in one whole tag for S19A) with nearly the same rhythm count as copies. The linked T-1560 plan has a 0.5 s condition, but this plan does not refer to it for the rule. Taken: literally, no time condition.
3. **(!) Caller ignored in the copy rule.** Two callers in one REC with gaps equal within 2 ms: one of the two rows goes. This removes the closest tempo pairs. Taken literally: the key is `(REC, nClicks)` / `(Tag, nClicks)` / `(day, nClicks)`, without the caller.
4. **Two passes in sequence.** Cross-tag pass runs on the rows that survived the within pass, again in file order, against rows already kept in that pass and on another tag of the day. Reading (b), comparison with all survivors of pass 1 on another tag (also those dropped), is possible. Taken: against kept rows. "Keeping one copy" needs that the match is kept.
5. **`<= 2 ms` at the edge.** The gaps are decimal numbers; a difference of exactly 0.002 can come out as 0.0020000000000000018. Taken: `max|diff| <= 0.002 + 1e-9`. S19A holds the gaps with float noise in the 16th digit, so this makes both tables behave alike.
6. **Order of the steps.** Eligibility filter first (finite TsTo, Whale, nClicks >= 3, gaps >= 0.015 s), then copies, then kind means over the kept rows ("across kept calls in each corpus"). Each kept call counts once in its kind mean, also calls that never enter a comparison. A kind with one call has z = 0 and stays in.
7. **Kind.** `tuple(g > 1.5 * median(gaps))`: median of the nClicks-1 gaps, mean of the middle two for an even number. Strict `>`.
8. **Missing gaps.** S19A has one call of 54 clicks with only 40 gap columns. "all finite" fails, so it goes. Zeros in the tables are padding or missing gaps; inside the first nClicks-1 they fail `>= 0.015`.
9. **Episode key S19A.** `Tag:Bout`. `Bout` is never empty, so the fallback is not needed. `Bout` is used as the text in the file.
10. **`Whale` for S19A.** Column `Whale` (local label), not `Name`/`IDN`. Values are 1 to 11, no `na`.
11. **Neighbors.** Neighbors are kept calls only, in the same episode, with another Whale label. The baseline `> 15 s` takes both directions, windows only the past. Calls at the same instant (dt = 0) are in no window. `dt` is taken as the plain float difference of TsTo; the borders 5, 10, 15 are closed above as written. I round dt to 1e-6 s (the precision of the table) so that a border case does not depend on float noise.
12. **(!) Eligible calls per window.** Each window has its own set of calls: at least one neighbor in it and one beyond 15 s. The baseline mean is over the same calls. No condition of a call on another day or episode (the linked T-1866 plan has one: "plus at least one call in another episode on the same day"; this plan lists only two conditions). Taken: only two.
13. **Equal-day weighting.** Per call the mean over neighbors, difference baseline minus window, mean over the calls of a day, mean over days. No minimum number of calls per day (the plan names none).
14. **(!) Matched calls.** `0-5`, `5-15` and `> 15` all present. For `step_imm_1_5` and `step_imm_postend` the plan does not say whether the call set is the one of `step_imm` or has its own condition. A call without a neighbor in `1-5 s` has no value, so at least that is needed. Taken: neighbor in the narrower window, in `5-15` and `> 15`. This is a subset of the matched calls. No effect on the verdict.
15. **Bootstrap.** Resample the days that have at least one call for the contrast, statistic = mean of the drawn day means. "2.5 and 97.5 percentile", linear interpolation. The plan gives a seed but no generator: `numpy.random.default_rng(20261223)`, started anew for each contrast. The exact limits will differ from another program in the third digit.
16. **Permutation.** z values shuffled among all kept calls of one `(episode, caller)` group (not only eligible calls), times and durations stay. All statistics from the same 999 shuffles. p = (1 + number at least as extreme) / (B + 1). The plan does not give the +1. Kind means are not computed again. A tolerance of 1e-12 for ties.
17. **(!) Which p decides.** The plan reports two p values and writes `p_perm < 0.05` in the rule. Taken: the centered one, as "two-sided p_perm" is defined by it first. "plus raw" is an addition.
18. **Verdict words.** "in both S01 and S19A" is applied to all four conditions of IMMEDIATE_5S_SPECIFIC. "fails the bar" = not all conditions hold in both. BROAD_15S_LOCAL needs four intervals above 0: `W_0_5` and `W_5_15` in both tables.
19. **Day key.** `sw\d+` without a year. Each prefix belongs to one date in these tables, so no two dates merge.

No rule was needed from a linked text. The plan states its own rules in full.

## After the first count

- No reading and no main number was changed after the first run.
- The first run gave INCONCLUSIVE only because the lower limit of the S19A `W_5_15` interval is -0.000945 with the generator of choice 15. Because that decides the verdict, I added a diagnostic: the same 1000-draw interval with 1000 other seeds (0 to 999). The lower limit is above 0 in 96.2% of them (mean +0.002575). With such a seed the plan's rule gives BROAD_15S_LOCAL. The plan names seed 20261223 but no generator and no order of draws, so **the text does not determine the verdict between INCONCLUSIVE and BROAD_15S_LOCAL**. I keep the verdict of the generator I fixed beforehand.
- IMMEDIATE_5S_SPECIFIC fails whatever the seed: `step_imm` is below +0.02 in both tables and its p values are above .3.
- The linked page T-1866 prints 346 cross-tag copies, 3,428 kept calls and 1,963 eligible calls for S01. My S01 numbers are the same. I had read that page before writing the choices and did not use it to pick a reading.
