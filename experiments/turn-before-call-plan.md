# T01 · Does a turn by one whale predict the other whale's next call?

21 December 2026 · @sliday with Codex · exploratory

We expect the tag with the smaller recent turn to receive the next caller credit.
The other whale may have started a turn before this call.
The caller may also steady itself before a call. These explanations predict the same label.
We cannot infer an announcement, identity, hearing or intent from a credit.

We know the [137 shared openings and prior turn study](https://github.com/sliday/whales2human/blob/860d9bed9483b7be64a54c9bed0bbb02d47a4602/theories/failed/coordinated-turns.md).
We saw earlier movement for rows 1350/1501, coverage, label counts, one-second gaps and four disputed caller rows.
We have not scored this reverse forecast.
[#79](https://github.com/DenisSergeevitch/whales2human/pull/79) tested whether a single wearer's turn preceded a coda.
We compare both wearers at the same time and condition on a shared opening.

## Fix the target before using movement

Use the [previous selection](https://github.com/sliday/whales2human/blob/860d9bed9483b7be64a54c9bed0bbb02d47a4602/experiments/paired-motion-plan.md#one-observation-per-shared-opening).
Keep tag order fixed. Predict L (first tag) versus R (second tag).

| Date | L | R | R minus L in seconds | Group |
|---|---|---|---:|---|
| 29 Apr 2014 | sw119a | sw119b | −1870.1604 | TBB |
| 19 Mar 2015 | sw078a | sw078c | −2466.8383 | FORK |
| 31 Mar 2015 | sw090a | sw090b | −1449.7543 | FORK |
| 1 Apr 2015 | sw091a | sw091b | −2000.2020 | TBB |

- Match [S01](../SOURCES.md#s01-dominica-dialogues) and [S19A](../SOURCES.md#s19a-retagged-deployment) separately.
  Require unique links both ways, four positive gaps within 2 ms each and starts within 0.5 s after alignment.
  Require exactly one wearer credit and the same direction in both tables.
  Each S01 row needs one corresponding S19A row in the same REC within 5 ms, with the same gap tolerance.
  Exclude competing starts from onset through click five on either tag in either table.
  Keep the prior sensor and release requirements. Check [S06](../SOURCES.md#s06-depth-and-posture) hashes at 10 Hz.
- Exclude a wearer credit if a different tag that day credits its own wearer for an equal-length series matching every gap within 2 ms.
  Check both tables and include sw078b in that screen. Keep the four partial matches unless another exclusion applies.
- Set a common decision on a half-second grid on L. Round the earlier aligned S01 onset minus 0.25 s down to the grid.
  The earlier onset must follow by at least 0.25 and less than 0.75 seconds.
  Require the target to be the first annotated start after the decision on each tag in both tables. Abstain on ties.
  Count each pair once. Do not treat other slots as silent. The outcome concerns who received credit given a shared call.
  This selection uses later annotations. It cannot provide a live alert.

## A forecast from both histories

Use only measurements strictly before the decision on each clock. Use the last prior sample as zero.
Require finite pressure, pitch, roll, heading and acceleration from −10 through zero.
For each tag use these inputs.

1. Count S01 wearer starts in the last 5 and 30 seconds. Include the left endpoint.
   Use seconds since the latest such start up to 30 s, or 30 when none appears.
   Include local wearer marks without matching them across tables. Do not use any target fields as predictors.
2. Use depth and pitch at zero and their changes over two seconds. Use a five-sample trailing median for depth and raw pitch in radians.
3. Use mean absolute turn over five one-second steps from −6 to −1 s.
   For a turn ending at sample i, average cos(pitch) times (cos(heading), sin(heading)) over samples i−4 through i.
   Compare with the corresponding average ten samples earlier. Take 100 times the absolute determinant.

Train on the other group so a named wearer never appears in both groups. Use L minus R for each input.
Divide by the training root mean square, or one for zero spread.
Fit ridge regression without an intercept to the L credit minus 0.5. Use summed squared errors plus five times the squared slopes.
Add 0.5 to predictions and clip to [0.05, 0.95] for the movement and activity baseline p.
Also compare 0.5, the L share of 30-second wearer starts with one added to each count, and the most recent wearer.
For that last rule use 0.5 for ties or no starts and otherwise 1 or 0.

Compute each tag's turn T over the final second. Set q = T/(10+T) and d = qR − qL.
Predict p + 0.5 p(1−p)d. This moves the probability toward the partner of the stronger turn.
Compare the opposite direction and the same update with the turn ending five seconds earlier.
Score squared error in L probability (Brier score). Average within dates, then give dates equal weight.
Report the best possible saving for any common nonnegative weight from 0 to 1 replacing 0.5.
Minimize the quadratic on these scores as an optimistic bound. Do not select a new weight.

## Decision and controls

- Require at least 80 calls and both credits on at least three dates. Retire this update for no gain against p with that support.
  Require at least 5% lower error than p, lower error than all alternatives and positive gains on three dates and both groups.
  Otherwise keep the result inconclusive.
- Rotate d within each date in decision order. Draw 999 joint trials using NumPy default_rng(0) and dates in table order.
  Include zero offsets. Require a corrected fraction below 0.05 for gains at least as large as observed.
  Keep overlapping windows and test six-second spacing separately, taking the first eligible decision each time.
- Refit with full matches only, with the six-second spacing and without rows 1350/1501.
  Refit after dropping each date. Require positive savings in each check.
  Also refit with different date holdouts, one date at a time, to check repeated wearers.
- Remove calls if any prior S01 mark on either tag ends less than 0.3 s before the decision or extends beyond it.
  Use the annotated duration. Repeat with each tag at absolute pitch below 60° throughout the final turn, including both trailing windows.
  Report exclusions, overlaps, largest improvements and losses. Check that swapping tags complements the probabilities.
  A candidate needs positive savings in these controls too.

Compare against an independent calculation. These four dates saw prior analyses. A candidate needs independent observations before a claim of transfer.

## Can turn size improve the stronger baseline?

We set the first comparison in `e005a750`. We saw the 104 forecasts, all primary checks, extremes and the March example.
The movement baseline scored 0.23210 and the partner update 0.23141. The 30-second share scored 0.17550.
We keep the first decision. We now use the share as p in a sensitivity analysis on these same examples.

1. Repeat the fixed partner, self, earlier and best common weight comparisons with this p.
   Count which direction received credit when the partner update changed the more likely tag.
   Separate decisions with p equal to 0.5. Report both named groups and all four dates.
2. Bound the largest possible improvement from any nondecreasing response to the absolute contrast.
   Use p + sign(d) p(1−p) f(|d|), where f ranges from 0 to 1. This includes the original f(x) = x/2.
   Require one common curve across tags and dates. A tie gives no adjustment.
   Pool tied contrasts and adjacent violations in order of increasing |d|.
   Minimize date-balanced squared error using all outcomes, then report this optimistic ceiling.
   Compare with the 5% target. Also train this curve on the other group alone.
   For unseen contrasts use the value at the largest training contrast no greater than the new contrast, or zero below the first.
3. Use the same controls on full matches, the six-second subset and after excluding rows 1350/1501.
   We know nine decisions with potentially disputed credits in the preceding 30 seconds.
   Repeat without those decisions using the S01 full-day screen for prior wearer starts.
   This check uses later annotations. Also repeat after removing each date.

Report both the direct scores and the limit of this family of updates.
Do not tune a response to this sample or promote the earlier turn to an announcement.

## Can turn size break a tie in recent activity?

We set the share check in `f74cb047`. We saw 15 correct credits among 18 ties.
The fixed adjustment never changed a strict majority. The flexible fit reduced error by 5.61% on these same examples.
On the other group it raised error by 10.21%. We know all aggregate controls and the participant counts.
The tie check is post hoc. We do not change the original verdict.

For each exact tie in 30-second wearer counts, choose the tag with smaller T. Give half credit for equal turns.
Show the S01 rows, date, actual side, counts, both turns and correctness. Split zero histories from equal positive counts.
Compare smaller turns five seconds earlier, smaller mean turns in the earlier five seconds and the more recent wearer.
Report each date, group, full matches, clear intervals, lower pitch, clean histories and first eligible tie per run.
Define a new run at a gap over 60 seconds between consecutive eligible decisions, not just ties.

Count the best constant side for each date with hindsight.
Rotate the smaller-turn predictions over the tied calls in chronological order within each date.
Enumerate the product of offsets, including identity. Count rotations matching or beating the observed total.
Also check the same rule with the final turn ending 1, 2, 3, 4 and 5 seconds earlier.
Keep the targets and ties fixed. If a delayed measurement matches the score or one group fails to beat half, timing lacks support.
Do not treat a clock-specific win on this subset as replication.
Stop after this challenge. A new test requires new observations.
