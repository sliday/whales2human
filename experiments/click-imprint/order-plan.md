# Does the tag carry the order of gaps, or just a steady beat?

2026-12-24 · @gulldan · [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648) · second decision, **after** the paired results. The [first plan](plan.md) stands. Both five-date checks lack early calibration for 078b. On four complete dates the other list made forecasts worse in all eight directions, but within-mount calibration picked the listing tag in 67.72% against 50.79% shifted. Only 3/7 shared names agreed. A train of regular turns or a sensor oscillation near the click rate might identify the tag without carrying the individual times.

Closest is [#2470](../../theories/failed/click-motion.md) and our paired diagnostic above, with **no shared dates in this extension**. If the accelerometer carries the actual mark times, the original should beat the very same gaps in reverse order on the same sensor with the same endpoints. A common tempo predicts a tie. A beat tracking head or tail motion [as in #1793](../../theories/current/click-stroke.md) could still follow fine changes. This is a retrospective check of the measurement that could be mistaken for a listener movement. It cannot verify an emitter.

## Other dates in the same archive

No scores of this contrast inspected. Use all remaining Dominica dates with both S06 and S429C. Their stroke results and uses in prior PRs are known. No independent population or new observation claimed. The dates of 2015-04-07 onward are spent. No tuning. All other tags, S01/S19A and any other views stay with their date. No partial dates. Use the input versions, pins and sample origin in the first plan, retaining S1821W even when it cuts a record short. Tag names without sw and year below. Each list on its own native clock, no offset or depth. Read A and M with the recorded fs. The two sensors on one tag are controls, never extra trials.

| Date | Tags and wear seconds (inclusive) |
| --- | --- |
| 2014-04-16 | 106a 9925–30598, 106b 0–32117 |
| 2014-04-24 | 114a 3050–27988, 114b 0–23339 |
| 2015-03-26 | 085a 0–34153 |
| 2015-04-07 | 097a 0–23060 |
| 2015-04-10 | 100a 0–20510, 100b 0–33917 |
| 2016-04-12 | 103a 0–22118 |
| 2016-04-24 | 115b 0–2908 |
| 2016-05-12 | 133a 0–22222 |
| 2016-05-13 | 134a 0–13194 (S429C sw16_134ad, **never** sw16_134a, S06 prh13 at 12.5 Hz) |

Other files prh10 at 10 Hz. No 115a or 133b click list. See [clock and name audit](../../theories/current/click-stroke.md#new-records). Attachment, individual independence and sensor latency remain uncertain. A constant axis reversal on 106b or 114b cancels in training and scoring. Bind May 12–13 when checking sensitivity to adjacent days.

## One comparison

1. Same sorted unique marks and 48-mark blocks as in [the paired diagnostic](plan.md#diagnostic-on-the-same-mechanism-after-the-train). Start at the first mark, split wherever a gap is outside [0.25,1.5] s, discard run remainders. This is one list, no pair screen. Require the entire block in [on+48,off−48]. Split at the midpoint of the tag's untrimmed wear time. Only blocks ending strictly more than 60 s before it calibrate. Only blocks starting strictly more than 60 s after it score. Count all losses. Require ≥20 calibration and ≥20 test blocks per tag. Abstain on other tags. Abort for bad hashes, missing or nonfinite samples or singular calibration.
2. For each sensor separately use the same 15-coordinate vectors, interpolation (fs × seconds), ±17 s subtraction in fitting, regularized covariance and normalization as in the first plan. Each test block has two possible sets of times. Keep both endpoints, and replace interior time j by first + last − time at index 47−j (indices 0…47). Apply the same fixed template to both sets. One hit if the original dot product is larger, half for a tie. Report a block index per losing tag as a check, numbered from 1 in its test set. No coda or other behavioral target. Score the same comparison with both sets moved by −17 and +17 s, and separately on the magnetometer. Each time the physical movement record is identical for both alternatives.
3. Average block credit within tag, then tags equally within date, then dates equally. Require ≥6 dates or inconclusive. Seek ≥55% and ≥5 points over mean shifted accuracy, both with and without each single date, and strictly positive margins over the shift mean on at least three quarters of dates. For a signal specific to acceleration also require ≥5 points over M overall. Report the exact fraction of all date sign flips of original minus shift mean with mean at least the observed one (sensitivity under exchangeability, no claim of randomization), pooled counts, the May grouping and the range on omission. A failure leaves average pace or low sensitivity open. No rescue by a change in block length.

Run `python -I experiments/click-imprint/order.py "$D/S429C/clall.txt" "$D/S06"` in the same environment. Check independently. This secondary measurement test cannot turn a failed or unscorable listener prediction into a success.

## 2026-12-24 · After scoring, field-strength diagnostic

The nine dates gave 65.26% against 49.85% shifted. M reached 63.51%, including 99/111 for 134a. This defeats the five-point specificity condition. Keep both scores. Before inspecting the decomposition, record one diagnostic on exactly the same blocks. A perfect rotation in a constant field preserves the length of a three-axis vector. How much order information remains if all measured direction is discarded? Compute the Euclidean length of M at each **native sample before differencing**, or separately divide M by that length at every sample to keep direction alone. Abort on zero length. Repeat the identical early calibration and late reversal comparison, including both shifts for each variant and raw M. For the scalar take five coordinates, replacing 15 by 5 in both covariance dimensions and the trace divisor. Report all dates and the same summaries. No selection or new pass criterion. Residual calibration, filtering before sampling, local fields and electrical or mechanical pickup can all make measured strength vary. These are probes of a surprising control on used data, never independent confirmation.

## 2026-12-24 · Back to the paired dates, descriptive only

Direction alone retained 61.60%, strength alone 50.67%. To connect the same-sensor order check back to the paired question, apply the reversal above to **both** accelerometers of every already scored paired 48-mark block. Do this after the initial results, reusing exactly the first plan's retrospective eligibility, opposite-half templates, paired clock and equal-direction then equal-date weights. Use all four complete dates and show 078's one calculable subset separately. Compare original against reversed gaps on the listing tag and on its companion for the same marks, each also moved together by ±17 s. No refit on reversals. No propagation correction, no selection on the first vote and no behavioral claim. This check can detect a shared imprint of the same shape as each tag's own, not a general response or an unknown delay. The nine other dates supply no paired evidence.

## 2026-12-24 · Local tempo as a rival, post hoc

Reversing a long sequence can undo a gradual change in speed. As a last sensitivity check, keep the nine dates, 2,445 late blocks, shifts, A and M templates, denominators and summaries. Instead of reversing the block, exchange each disjoint pair of successive gaps starting with gaps 1 and 2. In zero-based mark indices replace j=1,3,…,45 by t[j−1] + t[j+1] − t[j]. Leave every even mark and mark 47 fixed. This preserves the elapsed time for each pair. Score all 48 as before, with exact endpoints copied. Report the median absolute displacement over the 23 moved positions per block, then its median over blocks per tag. This is descriptive on the same records. No new prediction or threshold.
