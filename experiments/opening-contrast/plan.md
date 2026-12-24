# Does the order of two gaps help distinguish endings within a recording?

Exploratory replay · @lwroo · 23 December 2026. **Both years and the answers were already known before this public branch.** This records the rules, not a preregistration. Earlier checks of relative timing and tempo components failed stability checks. Seeing different five-click calls on 23 January 2020 suggested the opening-order question.

[T-1922](../../theories/current/caribbean-orders.md) ranked recordings across patterns on these same survey dates. [T-1422](../../theories/failed/subdivision.md) tested a fixed finish on a partly overlapping set of fives. Here the rival is a difference in the mix of calls across recordings: a rule that helps on individual endings should reduce error on **deviations within recordings**, not just on recording means. [#1996](https://github.com/DenisSergeevitch/whales2human/pull/1996) instead classifies the archive of a completed four-click call.

## Which calls count

Use [S28V](../../SOURCES.md#s28v-caribbean-repertoires), [v1 workbook](https://ndownloader.figshare.com/files/35056751), SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`. Follow the [T-1922 screens](../caribbean-orders/plan.md):

1. Take every FULL row dated 2019 or 2020, including DSWP. Require unique coda# and a one-to-one match on that key to the csv sheet with the same recording and FVgrp (grpvar). Require one calendar date, FVUnit and FVgrp per REC. Flag recordings on this entire input, before removing any row. Use the first `([0-9]{8})_[0-9]+` match in REC as its time stem. Stop on missing metadata or stem.
2. Keep integer NumClicks from 3 through 10. Read the first NumClicks minus one ICI values in seconds. Require finite positive values; convert each binary float's shortest decimal to ticks of 0.1 microsecond, nearest with ties to even. Reject any zero. Drop all copies of a repeated tick vector on a date. Then remove REC whose stem date differs from YYYYMMDD, REC with multiple LocName values and REC sharing a stem with another REC, in that order.
3. Keep five-click rows in REC with at least five such rows. Require at least 20 eligible dates per year and disjoint REC. No pattern filter. Give dates equal weight, recordings equal weight within date, calls equal weight within recording. Use the recorded dates as given, even for partial days. Do not infer silence. `--dates` lists the test dates; the other year's list is the training set.

Reconstruct y = ln(g4 in seconds), the last gap, from gaps g1 and g2 available at click three. Eligibility uses the ending. There are no independent boundary, echo, caller or recipient checks, no forecast of a fifth click and no response horizon. REC is a file label, not a known encounter or whale. Overlap within and across dates is uncertain.

## Original comparison

Train on 2020 and test on 2019, then reverse. Compare ln((g1+g2)/2) in seconds and two tables. Bin the sum of the first two gaps into six groups and their larger/smaller ratio into four. These preserve the ranks of log sum and absolute log ratio. Cut at the first training value reaching each successive sixth or quarter of training weight, keeping ties below the cut. Use exact tick sums and rational ratios. Predict weighted training mean y in each cell. The second table splits each cell by sign(g2−g1). Empty cell: overall training mean; missing sign: unsplit mean. Both signs occur in every training cell; stop the binary bound on ties or missing support.

Gain = 100 × (base MSE − split MSE) / base MSE, with the unsplit table as base. Shuffle only signs in mixed REC × cell blocks, separately in training then test, refitting each time. Use NumPy default_rng(2005) restarted per direction, 199 draws, blocks sorted by REC then sum bin then ratio bin, workbook order within block. Compare with the 190th smallest gain. This is a diagnostic, not a calibrated significance test. The original screen for spending a new archive required at least 5% gain, above that percentile, positive after each test-date omission and positive in reverse. A secondary linear fit was not the decision rule.

## Follow-up after seeing the gains

We had already calculated the full fixed-model minima before asking whether **more than half** the gain survived even after dropping any one test date in either direction. Keep training fixed for this check. A separate donor comparison did not establish a recording-specific effect. The residual decomposition and joint worst case below arose during independent review, after the original analysis. They do not replace the failed screen.

For each table split mean squared residual into squared mean residual and mean squared centered residual within each REC, then within REC × cell as a separate partition. Keep original group weights. Positive base minus split means improvement. Center only to score. Report the sample SD of daily differences divided by the square root of the number of dates, conditional on training and assuming independent dates.

Within each REC × cell keep sign counts fixed. With plus fraction p, the expected fraction changing sign is 2p(1−p). For the largest test loss, assign the larger prediction to the smallest outcomes up to its count. Swapping two assignments shows this maximizes squared error because weights are constant in a block.

For the joint bound also reassign training signs. In a cell each fitted mean is affine in the weighted sum of training outcomes assigned plus: the sign weights are fixed. For any test assignment the loss is convex in that sum, so the maximum over assignments is convex too. Its worst value occurs at an endpoint. Give plus the lowest outcomes in every training block or the highest in every block. For each endpoint maximize test loss as above, then take the worse endpoint **per cell across all retained dates**. Recompute that choice after each test-date omission. These bounds use outcomes, not deployable forecasts. Retained fraction is worst gain divided by observed gain when the latter is positive.
