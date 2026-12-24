# Choices for packet 01 (written before any count)

Seen so far: column names, value ranges, rows per tag, click-count spread, sensor lengths, and that A, M and p have no
nonfinite rows and no zero magnetic norm on the six tags. No link, case, class or score has been computed.

**(!)** marks a point that I expect to move a count or a score.

1. **"Keep the #2033 split and cue."** #2033 is not available to me. The plan itself states the cue ("Class slow if gap
   two on A exceeds gap one, otherwise regular") and says "No training, reservation or independent test", so I read
   "split" as the grouping by date. Nothing else is taken from #2033.
2. **Direction of the pairs.** "A has Focal 1 and Whale 1, B Focal 0" with "second minus first tag offsets" and
   "Show ... directions". Readings: only first tag to second, or both. I take both: every tag of a pair can supply the
   wearer A, the other tag is B. The linked paired-swing plan says the same ("forward direction ... and reverse otherwise"). **(!)**
3. **"Copy #436 linkage."** Taken from `linked/experiments__paired-swing-plan.md`. Order used: valid series on both tags
   (3–41 clicks, all of the first n−1 gaps positive) of all roles; edge if equal count, every gap within .002000000001 s,
   start difference and end difference (second minus first) both within .5 s of the offset; both nodes degree one;
   then roles; then the double-wearer rejection; then five clicks. The clock window is applied before the degree check, as
   the linked text says. **(!)** (a degree check without the window would discard many repeated rhythms)
4. **"Both endpoint differences within .5 s of offset"**: endpoints are first click (TsTo) and last click. Inclusive.
5. **"Reject A matching any opposite wearer by count and gaps even outside the clock window."** Opposite wearer = a valid
   row on the other tag with Focal 1 (every Focal 1 row there has Whale 1 anyway). Same count and all gaps within
   .002000000001 s, any time in the record. **(!)**
6. **"Both tags need an A credit somewhere"**: each tag of the pair has at least one Focal 1 / Whale 1 row. No time limit.
7. **"Keep five clicks"**: nClicks equal to 5. The other reading (keep the first five clicks of longer calls) is less
   natural because the end is defined on all clicks.
8. **Slow**: strict ICI2 > ICI1 on A's own row, no tolerance. B's copy of the gaps is not used. **(!)** (gaps nearly equal can
   differ between the two copies)
9. **"Floor A's local last click and B's local last click plus one second (issue) to ticks s,t."** Readings: plus one second on
   B only, or on both. I take B only: s = floor(10·endA), t = floor(10·(endB+1)). The linked plan agrees that A's sensors stop at
   A's last click. **(!)** for scores.
10. **Arithmetic at tick edges.** End times are sums of decimal text. I use exact decimals from the CSV text, so
    a sum that lands on a tick is not moved by binary rounding. I will report if binary arithmetic changes any tick.
11. **Stop rules.** "stopping before 35570 s for 078a, 32455 s for 090b": ticks k < 355700 and k < 324550. The cut applies to
    every window and to depth runs on that tag, whether it is A or B.
12. **Windows.** Ending at k uses 51 samples k−50..k, 50 steps, five successive groups of ten steps. A window is valid if k−50 ≥ 0,
    k is inside the coverage, all values finite, no zero magnetic norm, and both totals > 0.
13. **Overlap.** O(j) = Σ_i min(acc_i, mag_{(i−j) mod 5}). C = O(0) − mean O. Control C1 = O(1) − mean O, for a, b, the outcome and the
    earlier windows alike.
14. **Eligibility and spacing.** Eligible = valid windows at s−50, s, t−50, t. "keep earliest eligible per B, then require ≥50 ticks since
    its last kept issue": I read "per B" as per B tag (greedy in time order), not one case per tag. Ties in t by CSV line of B.
    A kept issue counts for spacing also if its outcome turns out missing. The outcome is not part of eligibility. **(!)**
15. **Missing outcomes** are counted and left out of scores, "never replace".
16. **Depth runs.** "≥100 ticks through issue": number of ticks from the run start to t, both included, ≥ 100. The other
    reading is t − start ≥ 100. The tick before the start must exist in coverage, be finite and be below 20 m. A run is named by B tag and
    start tick. Unassigned cases stay in the main analysis.
17. **Forecasts.** Baseline m = (a+3b)/4. Cue min(m+.02, .8) on slow calls, m on regular calls. Always adding min(m+.02, .8) on all.
    Pure b is b without the addition.
18. **Gain** = |y−m| − |y−cue|, mean inside date (both directions pooled), then the mean over dates that have a scored case.
19. **Rhythm rotation.** "moving slow flags cyclically forward one kept event per B before missing exclusions": in time order
    inside each B tag, kept event i takes the flag of event i−1, and the first takes the last one's. The other direction
    is possible. Control only.
20. **Earlier window.** Forecast from C at s−50 and t−50 with the same formula and the same slow flag, target b, on scored cases only.
21. **Pre-call C.** Index = largest tick strictly before B's first mark: ceil(10·TsTo_B) − 1. Reported only.
22. **Stress runs.** ±5 ticks are added to s, t (and so to every window and the outcome) and to the pre-call index, with links unchanged and
    eligibility and spacing redone. Tight run: both residuals ≤ .1 s before the degree check. The double-wearer rejection is unchanged there.
23. **"≥5 per class on each of ≥2 dates"**: at least two dates that each have ≥5 slow and ≥5 regular scored cases. **(!)** for
    the verdict: the other reading (each class has ≥5 on two dates, perhaps different dates) is weaker.
24. **"slow calls in ≥2 assigned runs"**: scored slow cases in at least two different assigned runs.
25. **Omissions.** Dates one by one, then the assigned run with most scored cases (ties earliest day, tag, start) on the full scored set.
26. **Verdict order.** Insufficient if support fails; then retire if gain ≤ 0 or cue error is not below the always-adding error (a tie is a
    failure); then candidate if every listed condition holds; otherwise inconclusive.
27. **Checksums.** The `.sha256` lists are not in the packet. I can only check the three hashes printed in `sources.md`
    (S19A, 091a, 091b).
28. **Known clock skips on 078c and 091a** (`sources.md`): the plan does not ask for a repair. TsTo is said to fit the S06 movement. No repair.

## After the first count

No reading and no code was changed after the first run. Exact decimals and binary arithmetic give the same ticks for all linked
cases (point 10). All links that pass .5 s also pass .1 s. The three checksums that I could check agree.
