# T02 · Can discarded clicks recover arrival order?

22 December 2026 · @sliday with Codex · exploratory · Norway, one reused pair

We share sw19_241a/b on 29 August 2019 with [#1338](../../theories/current/click-maker.md) and [the clock audit](https://github.com/abarsegov/whales2human/blob/6c39fee63e892bba776b8ea2b920fa7096e38db5/experiments/maker-range.md).
They used the long matches themselves. If the short matches alone constrain clocks that agree on the longer ones, fitting to the same arrivals cannot explain that agreement.
We know the published 45/45 best fit, 41–45 with joint constraints and 18–45 under looser constraints.
We know [#507](../../theories/failed/shared-span.md) and [#1349](../../theories/failed/range-and-step.md). We have not scored this split.

## Input and matches

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt, SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Keep all rows of these two tags from file start. Sort unique sss per tag and keep the first z at ties.
Use tag A seconds. Add 4230 seconds to tag B from #505. Keep all views together as one spent encounter including S160W. No reserved data.
Follow [the published code](../click-maker/click_maker.py) at 87a5b4d13. Its SHA-256 is 1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c.

- Match every five consecutive clicks on A to every consecutive five on B whose first time lies in [A−3, A+3) seconds.
  Require each A gap above 0.2 s and every corresponding gap difference strictly below 0.002 s in magnitude.
  Keep all five (A time, B minus A) pairs per match. Sort unique pairs lexicographically.
- Attach each pair to the most recently created compatible stretch, or start a new one.
  Compare to its last pair. Require elapsed A time at most 60 s and absolute delay change strictly below 0.020 s.
- Test on stretches with at least 12 pairs. Calibrate only on stretches with 5–11 pairs.
  Drop any short stretch sharing any matched click on either tag with any long stretch. Recover the nearest B index from time plus delay.
  For each stretch use the separate medians of A times and delays. Use the median absolute depth difference at the matched marks, ignoring NaNs.
  Abort on a missing summary. Do not treat unlisted clicks as silence.
- Rebuild everything with B shifted an extra ±600, ±1200, ±1800 and ±2400 s. Compare the count of eligible short stretches to each decoy.
  These shifts preserve within-train pace. They cannot exclude a third whale.

## Clock and speaker

Take the midpoint of the earliest and latest long median times, including unnamed stretches. Keep it fixed.
At time t seconds relative to that midpoint, let r = median delay − o − p t / 1,000,000.
Try offsets o = −1 to +1 s every 0.010 s and drifts p = −50 to +50 ppm by 1, inclusive.
Use the full product as reference. No outcome enters the clock screens.

Take sound speed c = 1500 m/s. Assume a direct path from one wearer and a range within e = 30 m of c|r|.
This is the 20 ms scenario of #1349. Assume range changes by at most v = 10 m/s as in the clock audit.
These are conditional assumptions, not measured limits. At each short stretch i require range in [L_i, U_i],
where L_i = max(depth difference, c|r_i| − e) and U_i = c|r_i| + e.
Require L_i ≤ U_j + v|t_i−t_j| for every ordered pair, including i = j. Allow 1e-7 m for rounding.
This is sufficient for a scalar range path. Take the maximum of all lower limits extended down at rate v.
Compare depth alone (i = j), speed alone (zero depths), and the loose joint screen at e = 100 m and v = 20 m/s.

On long stretches recover the #1338 cue. On each tag compare the gap just before the first matched click to the median of the next three gaps.
At the last click compare the following gap to the previous three. Use absolute natural log ratios.
An edge votes for the tag below 0.1 if the other exceeds 0.2. Skip incomplete edges.
Keep a label only with at least one vote and no conflict. A positive r predicts A first. A negative r predicts B first.
For each named stretch require the same sign on every surviving clock with c|r| strictly above e, else abstain.
Count correct, wrong and unresolved. Also report the minimum and maximum simultaneous sign agreements over individual clocks without this margin. Count ties as misses.

## Decision and challenges

Group all long stretches in time order, starting a new block after a gap strictly over 600 s.
For each block remove short medians within the closed interval from 600 s before its first median to 600 s after its last.
Refit from scratch and predict that block only. This is the primary score. Also report the unbuffered fit and the full reference grid.
Require at least 23 of the 45 labels resolved correctly, no errors and more resolutions than the full grid.
Require more short stretches than in any shifted comparison. An empty fit defeats the assumed model. Count its predictions as unknown.
Otherwise retire this calibration as insufficient if it fails these requirements. Report each block. Check stability with the loose assumptions.
Report how many training blocks (same 600 s rule on short medians) matter by dropping each from the unbuffered fit.
Do not declare a caller, a listener reaction or an independent replication. This tests clock information, not a live forecast.
Reconstruct matches and scores independently. Run Python 3.12 with NumPy 2.4.6 via `python3 -IB experiments/reciprocal/order.py /path/to/clall.txt`.

## Pre-score challenges, 22 December

For the unbuffered fit decompose the screen into single and two-stretch constraints to localize any contradiction.
Number short stretches by median time, breaking ties in creation order, from one. Do likewise for long stretches.
If no clock fits, show the smallest set of short stretches to remove at any clock.
Use an exact cover of violated pairs, including each single failure as mandatory. Report any one optimal witness and keep the original verdict.
Check the joint screen again using every matched click and its own depth in each eligible short stretch.
Keep the same split by stretch medians, pivot and long scoring summaries. This tests whether separate medians distort range.

## After the grid result, 22 December

We saw 42 agreements and three abstentions with buffers, six agreements with speed alone and 36 with the looser limits.
The nine shifts including zero gave 55 short matches at zero and at most two elsewhere.
We used original matched indices, equivalent to nearest B at this precision. We now check the continuous clock rectangle and bad matches.

1. For each buffered fit keep all offsets in [−1,1] and cover [−50,50] ppm with strips centered every 0.1 ppm, half-width h = 0.05 ppm.
   At drift center p use a_i = delay_i − p t_i, with drift in seconds per second.
   Each depth forbids the open interval centered at a_i of radius (depth_i − e)/c − h|t_i| − 1 ns if positive.
   Keep the smallest and largest offsets covered by at most k forbidden intervals. Check k = 0, 1, 2 and 3.
   This permits any k short stretches to be wrong. Ignore speed here for a conservative bound.
2. With zero bad matches also enforce necessary speed constraints. Set w = (v|t_i−t_j| + 2e)/c + 1 ns.
   Where |a_i−a_j| exceeds w + h|t_i−t_j|, require |a_i+a_j−2o| ≤ w + h|t_i+t_j|.
   This follows from taking the smaller of the absolute sum and absolute difference as the difference of absolute magnitudes.
   Repeat with a wider prior, offsets ±2 s and drift ±100 ppm, on the same matched sample.
3. Enclose test delays with both offset extremes and ±(h|t| + 1 ns) per drift strip.
   Count only signs beyond e on this outer set. Require an actual feasible grid witness for each fit.
   Also repeat the original buffered grid with all 55 short matches available except those in the buffer or touching an outside edge click of any long stretch.
   These are exploratory checks. Retain the grid result regardless.

## Witness checks after the continuous bounds

We certified 40 with the original limits and 16 with a wider clock range. With one bad short match the depth-only guarantee fell to ten.
We do not know if the other signs actually change. Look for witness clocks under the joint assumptions.

Sweep the same 0.1 ppm drift centers. At each center solve for continuous offsets exactly under each training subset.
Intersect all speed strips. Exclude an open interval per short stretch with depth floor propagated from every other observation.
Move feasible offset extremes 1 ns inward where possible and check them against the original constraints.
For each named test find the smallest signed margin in the direction of the edge label. Report any conflicting witnesses as clock parameters.
Repeat with one short stretch removed at a time and with both prior limits doubled. Union the alternatives over removals per test.
Count adverse signs below −20 ms separately from ambiguous margins at or below +20 ms.
The most adverse clock and removal may differ between targets. Also look for one common adverse clock on the unbuffered sample.
Repeat the buffered grid without five-click matches, then without five- or six-click matches, because all shifted matches had at most six clicks.

## Final audit of witness clocks

We found admissible alternatives for five long orders and eight if one short match could be wrong.
Apply the continuous joint bound separately after removing each possible short stretch from each buffered fit. Take the union before scoring.
For an independent check use the two interior clocks found by a separate vertex calculation, (o, p in ppm) = (−0.3363, −26.70) and (−0.3672, −7.79).
Check every ordered constraint on all 55 short stretches and print the signed range equivalents for long numbers 41 and 43 respectively.
