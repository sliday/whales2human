# Influence of whole recordings

This is the English record of an exploratory supplement made locally after
the main study was complete. All of the results below had been seen before the
first public push. No fresh holdout was created.

## Before measuring deletions

We knew the May Brier signs, the limits over 16 candidate trains, the shrinkage
diagnostic and the older refit excluding 2 March 2015. For the 17 May files
we had not measured the joint effect of file removal and alternative labels.

* Keep both fits from 2014–16 fixed. Count signs by file. Compare weighting
  ticks equally to weighting recordings equally. Hold out each file in turn,
  including all its ticks and every candidate within it. Form the remaining
  signed sum and divide by the remaining tick count. Do this within each day.
* Repeat the remaining-file calculation over all assignments of the 16
  screened-in candidates and their three offsets as in [the earlier plan](omission-plan.md).
  Also propagate the outer bounds over continuous shifts. Check that with no
  deletions the ranges agree with the original calculation. If only the outer
  bound crosses zero, call it unresolved.
* On the original annotations check every nonempty proper subset within
  each day to find the fewest whole deletions that can reverse its sign.
  Record the largest contribution in the original direction and the net gain
  without the two largest. Never remove a partial file.
* For each older design group the dates as in [clock.py](clock.py). At fixed
  issued predictions omit each group and enumerate all sign reversals of
  group sums, counting ties in the upper tail. This is a sensitivity diagnostic
  without an assumption of independent, symmetric group scores.

## After seeing the deletion ranges

Only removal of sw143a_Coda_7 made a change of sign possible under reannotation.
At the recorded clocks one choice in clip 2 looked sufficient, first candidate
A, second B, third absent. Verify this jointly from the second reader and apply
the earlier loudness and overlap checks. Recompute all 2,401 discrete assignments
including the rejected fourth candidate and the 343 limited to the three accepted
candidates. Keep the result with all three compulsory. Compare the exposed
forecasts, frequencies and error contributions inside clip 7 and elsewhere.
This is an adversarial example. There is no acoustic justification for dropping
clip 7 from the analysis.
