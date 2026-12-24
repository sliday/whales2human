# When the second worksheet has no row

Exploratory follow-up after the dual-view and dense shifts. We saw that a15
lines 9 (five marks) and 16 (nine) have no corresponding b19 worksheet row.
For line 16 the joint three-mark score beat all 200 coarse shifts but the
one-mark check faced 1,237 of 9,902 equally good placements. This does not
settle B1. Test a different object, the full train. [#1087](../../theories/current/paired-snr.md)
found candidate copies a15.8 and b19.11; [#749](../../theories/current/two-tag-labels.md)
tracked sounds without resolving caller identity. This is a search for candidate
annotation omissions only. Never turn a full-row match into detection before onset.

Use the a15/b19 and a16/b21 supplementary channels and each direction of transfer.
The a16/b21 pair has not entered our raw time-shift audit and is the local transfer
check. For each direction:

1. Find unique equal-count matches with ≥3 marks, all intervals within 2 ms and
   absolute start offset within .1 s of 1.190 or 18.280 s per #749. Require at
   least three anchors. Use the median signed lag as the clock prior. A candidate
   row has ≥5 marks, no target worksheet start within .05 s of its shifted start
   and room for the entire mark pattern, ±5 s shifts, ±10 ms offset search and
   .11 s rank neighbourhood on target. Treat listed matches as a detector positive
   control with the same length and coverage thresholds. The two known pairs and
   all other rows remain in the record even when the test is unavailable.
2. Use the 1 ms local upper rank from the preceding check in both bands. At any
   frame weight the worse of the two ranks. On unlisted candidates mask every
   target frame within 10 ms inclusive of any target annotation (rank = 1). Score
   all marked positions at the same offset within ±10 ms of the nominal clock,
   1 ms steps, with a ±1 frame tolerance per mark. Sum negative log ranks after
   removing the single largest term. Take the maximum over the 21 offsets,
   resolving ties closest to zero, then earlier. Count hits at rank ≤.10.
   For a second test, fit each offset without the tested pulse, using the sum of
   all remaining terms. Require at least four hits and at least two thirds of
   marks to survive that leave-one-out test. Use all 9,902 shifted copies from
   the dense check with no re-selection of eligible source rows.
3. Propose a candidate for a blind listening queue only if its observed trimmed
   score strictly beats at least 99% of the shifts, it passes the leave-one-out
   count, and the positive controls in that direction have at least 50% passing
   *both* criteria (at least three controls). Compare number passing to a common
   shift per overlap and separately to the most extreme shifted row score per
   family. Report overlaps with shifts, untestable controls, trimming, cases
   without a match and any repeated independent evidence. Rank fractions are
   descriptive, neither p-values nor probabilities of identity. Check the
   two named templates also with no mask. Keep ambiguous single marks unresolved.
4. For the frozen forward task, decompose the E model's Brier gain into exposure
   and complement, preserve the predictions on unexposed rows as a sensitivity,
   and compute the best convex step between the two fixed columns by day and
   pooled. Use a weight selected on S19A out-of-fold forecasts only for a
   secondary May transfer. Do not fit on May to rescue the primary failure.
## Exact gap-order and clock sensitivity audit after the queue

The initial search returned a15 rows 8, 9 and 16, with 5/7, 5/5 and 9/9 held marks
in the top 10%. No eligible unlisted template remained under the 5 s edge rule in
a16/b21. #1647's independent dual-channel screen included row 8, along with 15,
a16.7 and b21.3. Its b19 candidate list had no click within 5 ms of the nominal
mapped marks of a15.9 or a15.16. Keep both well-localized examples exploratory.

* Without moving the start or the last mark, permute all interval positions of
  a15 rows 8, 9 and 16 (including identity and duplicate values). Use integer
  nanosecond representations of the relative times. Use the same overlap clock,
  10 ms mask, two bands and maximum trimmed score. Count ties against. Short
  patterns have few permutations. Recompute excluding both endpoint scores and
  compare to a reversed ordering. A comparison over permutations is a specificity
  test; the intervals need not be exchangeable.
* For candidate rows 9 and 16, rerun the primary leave-one-out hits with frame
  origins 0, .25, .50 and .75 ms. Alter the search radius to 5 and 15 ms separately.
  Repeat with a second acoustic statistic: square root mean band power in 1 ms,
  ranked against 200 ms, require both bands as before. Report every failure.
* Count passes of the original #1647 peak rule for the same rows, and the number
  of recovered pulses in each copy with no listed time within 10 ms. Retain
  omitted or saturated pulses as such. Never claim first-click identity from
  knowing later clicks. Prepare a blinded inspection queue locally with pilot and
  control windows but no audio copied into the repository.

**Numerical note after the sweep.** The full worksheet median is
1.1904500000000269 s. Rounding the shift to 1.19045 s puts pulse 5 of a15 row 16
on the other side of a half-millisecond bin boundary. The full precision count
is 9/9 and the rounded-clock one 8/9. Report the latter conservatively. For
leave-one-out summation omit each term directly, instead of subtracting it
from the total. Resolve log-score ties at 1e-12 in the specified order.
Repeat all checks. This does not change the top-10% or count thresholds.
