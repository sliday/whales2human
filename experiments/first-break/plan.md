# T02 · Which tag keeps the rhythm after five shared clicks?

22 December 2026 · @sliday with Codex · exploratory

We reuse the Norwegian dates behind [#1338](../../theories/current/click-maker.md), [#1628](../../theories/current/one-body.md) and [our clock check](https://github.com/sliday/whales2human/blob/6e1328a6260ae2cc36e81c59516f670b2fcaab7c/theories/current/short-clock.md).
The clock check used later matches and the rhythm at either end of a completed stretch.
Here we ask whether an order available at five shared marks beats prior rhythm at predicting which list keeps the pace in a fixed future window.
This distinguishes added information from a tag that already dominated before the shared marks.
We know the prior counts and the 40 of 45 agreements. We have not scored this prediction.

## Files and split

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt, SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Read all rows. Keep the first depth z per unique sss per tag. Sort ascending by sss.
Use [#507](../../theories/failed/shared-span.md#which-sounds-match) offsets and [S164F](../../SOURCES.md#s164f-double-deployments) field assignments.

| Start in 2019 | Tags A and B | Add to B | Use |
| --- | --- | ---: | --- |
| 29 August | sw19_241a/b | 4230 s | primary, two wearers |
| 5 September | sw19_248a/b | 6586 s | control, one wearer |

Keep each deployment intact across midnight. S160W views overlap. No held-out encounter or independent biological replication.
Never pool the dates. Use seconds on these nominal axes throughout, including both scoring windows.

## Issue a prediction

1. Match consecutive runs of five marks on each tag. Following [#1338](../click-maker/click_maker.py), start B in [A−3,A+3) seconds.
   Require all four A gaps above 0.2 s and every absolute gap difference below 0.002 s.
   For a regular search rhythm also require each gap on both tags above 0.2 and at most 2 s.
   Require all eight gaps within 25% of their pooled median M, including equality.
2. Issue at t, the later nominal time of the two fifth marks. Sort by t then first A and first B index.
   Keep the first candidate with 50 ≤ t ≤ 90000 s, then each first candidate at least 60 s after the last accepted one.
   Always advance this lockout, even on an abstention. Use no final stretch, future uniqueness or sixth gap.
3. At each accepted trigger take d = B fifth minus A fifth and z = absolute depth difference at those two marks.
   Require finite z or abort. For calibration use only accepted triggers whose fifth marks both precede the earlier first mark by at least 600 s.
   Thus use their t ≤ min(first A, first B) − 600. Never use the current trigger's depth in calibration.
   Ignore past labels and outcomes. Reset at each deployment.
4. Subtract o + p(t−42000) from d for a lag r. Take |o| ≤ 1 s and |p| ≤ 50 ppm, a fixed origin independent of outcomes.
   Require |r| × 1500 + 30 ≥ z at every calibration trigger. Assume direct sound from one wearer, 1500 m/s and 30 m allowance.
   The 42000 s pivot reflects the approximate midpoint of the longer deployment. These are scenarios. Clocks could be nonlinear.
5. Cover continuous drift with strips centered every 0.1 ppm including both ends and half-width h = 0.05 ppm.
   For each earlier row define a = d − p_center(t−42000).
   Exclude the open offset interval centered at a of radius (z−30)/1500 − h|t−42000| − 1 ns when positive.
   Keep the most extreme remaining offsets at each drift center. Bound the current possible r using both extremes and ±(h|t−42000| + 1 ns).
   Require a feasible witness at a drift center. Repeat the exclusion without padding and check any surviving point against all constraints to 1e−7 m.
   Empty calibration allows the entire rectangle. Without a witness abstain. A lag strictly above +20 ms throughout predicts A. Below −20 ms predicts B.
   Otherwise abstain. Under this model the tag near the source may retain more clicks. A third source, incomplete lists or unequal sensitivity can defeat that interpretation.

## Score and challenge

Count gaps on each tag with both endpoints in [t+6,t+36) and length in [0.75M,1.25M].
The six seconds exceed the possible clock correction at these times. This is a forecast of the lists in nominal time.
Count earlier gaps the same way in [u−30,u), where u is the earlier first mark. Keep that entire window separate from the seed.
Require both lists to span each window, first mark no later than its left endpoint and last mark at or beyond its right endpoint.
Record incomplete follow-up separately. Missing detections cannot establish silence.
The tag with more qualifying gaps wins. A tie gives no directional target. Report all ties, including zero on both.

Compare only the same complete, decisive targets where calibrated order speaks.
Predict more gaps on the tag with more earlier qualifying gaps. Score one for correct, zero for wrong and half for a tied prediction.
Also compare nominal sign of d and always A or always B. Report earlier-versus-order disagreements separately.
Use chronological blocks of accepted triggers separated by gaps strictly over 600 s. Score mean accuracy per block with eligible targets then average blocks equally.
Require at least 20 decisive scored triggers in ten scored blocks and at least five predictions for each tag. Otherwise abstain on support.
Require at least 10 percentage points over earlier rhythm and a win over both constant choices. Require positive advantage over rhythm after removing any one scored block.
Otherwise retire that advantage here. Report individual misses, coverage and deletion range. A win does not prove identity or a response.

Repeat with ±2 s and ±100 ppm for the clock, then with no prior depth constraints at the original limits.
Run the same tests on 248. Even a strong directional result there cannot imply two callers.
Shift B by ±600 and ±1200 s relative to nominal before matching and count accepted triggers as decoys.
Verify temporal truncation and the decisive calculations independently. Run Python 3.12 and NumPy 2.4.6 via `python3 -IB experiments/first-break/forecast.py /path/to/clall.txt`.

## Additional controls before the score

For [#1633](https://github.com/DenisSergeevitch/whales2human/pull/1633)'s concern about copies, repeat both counts after removing likely shared marks.
Within each earlier or future window, match all runs from step 1 with all ten marks inside that window. Apply no lockout to these runs.
Omit every gap touching one of these marks on its own list. Leave issue times, completeness and clocks fixed. Keep zero counts.
Report earlier versus later winners and the raw sign of d even for complete trials without clock decisions on either deployment.
Repeat the main rule with a 90 s lockout, including calibration, to separate the earlier and later windows across successive triggers.
For the doubled clock limits only, use [t+8,t+38) because 6 seconds need not cover that wider range. Keep the 60 s lockout.
Use the same calendar bounds for triggers in all runs. Check all cutoffs by truncating the lists through t.

## After the forecast, 22 December

We saw 45 of 52 correct versus 44.5 for history, or 87.08% versus 87.20% with equal block weights.
We saw 94 decisive targets, with history worth 76 points across these trials, and all primary and sensitivity results.
A synthetic case exactly at 1.02 s exposed binary rounding when subtracting the clock allowance before testing against 0.02.
Compare absolute lag directly to allowance plus 0.02 s. Report changes. Replay the prefix check in each control as well.

### Could a better clock rescue the rule?

This is a post hoc ceiling, not a new forecast. Like [#1573](https://github.com/DenisSergeevitch/whales2human/pull/1573), give the analyst hindsight.
Here the target is which list retains the rhythm, not depth. Use every decisive complete case including all abstentions.
Keep target and block definitions fixed. Compare to the same history rule on all these cases with equal block weights.
Run on the original outcome and the copy mask separately. Show 248 separately for context.
Treat the stored binary64 fifth times t and nominal lags d as exact rationals. Never refit the matches.
Ignore depths, prior offset limits and the 20 ms margin. Require a prediction everywhere.
An offset f(t) predicts A for d > f(t), B for d < f(t). An exact tie earns half.
For any finite sample, perturbing a common offset slightly up and down averages to the tied score. We can maximize over strict signs.

1. Allow one arbitrary affine clock f(t)=o+pt without limits on o or p.
   Sweep drift between every crossing of two values d−pt, including both unbounded outer intervals.
   Within each ordering try every cutoff between distinct levels, including both constant predictions.
   A strict sign pattern persists in an open neighborhood. Thus a crossing itself cannot improve the maximum.
2. Allow any offset trajectory with at most 50 ppm absolute drift, then 100 ppm. Ignore prior intercept limits.
   For an A win i and B win j, both can be right only if d_j−d_i < rate × |t_i−t_j|.
   Put an edge between incompatible wins. Find the smallest lost weight covering every edge.
   A feasible set of wins always has a clock. Take the maximum of the required lower bounds at B wins minus their drift cones.
   Raise this curve by less than the smallest positive cross-side slack. Use a constant if only one side remains.
   Check the optimum by independent code. Report the first incompatible pair and the minimum total loss.
3. For each family, a maximum below history plus ten percentage points rules out rescue by that family on this coverage.
   A higher maximum leaves the question open. Refit after omitting each scored block on 241.
   This does not bound selective abstention, new detections, different outcome windows, or another encounter.

### After the unrestricted ceilings

We saw 81.47% for history, 87.82% for the best straight clock, 94.87% at 50 ppm with changing drift and 95.30% at 100 ppm on 241.
Changing drift reached 100% in hindsight even on 248. We will check if the gain requires ignoring geometry or using tiny margins.

Use all accepted triggers including ties and missing outcomes as physical constraints, except when explicitly deleting a block.
Assign each trigger a sign, including unscored triggers. A requires f(t) ≤ d − R. B requires f(t) ≥ d + R.
Use the same exact binary values of t, d and absolute depth difference z. Compute R in exact rational seconds.
Require |f(42000)| ≤ 1 s. Use a drift limit of 50 ppm, then 100 ppm. These clocks may change rate at every trigger.
For each rate use three radii on the same fixed windows.

- Depth alone: R = max(0, (z−30)/1500). Count an exact zero tie in the analyst's favor.
- Margin alone: R = 0.020 seconds for every trigger.
- Joint: the larger of those two radii. Include equality, favoring a forecast over abstention.
  A failure to fit all signs means incompatible conditions, not a bad accuracy score.

Find the maximum accuracy with equal block weights on all complete decisive outcomes.
Use a directed graph. Choosing A at i requires A at j if (d_j + R_j) − (d_i − R_i) exceeds the allowed drift between them.
Apply the analogous limits from the anchor. Minimize the weight of incorrect outcomes subject to these implications.
Check a witness path against all time, margin, depth and anchor constraints of its scenario.
Repeat for masked outcomes. Repeat the joint test on 241 after dropping each scored block, including its physical constraints.
For 248 additionally test whether every assignment can fit without an anchor or either radius.
Compare the largest absolute slope between adjacent nominal lags with each drift limit. Strict slack permits arbitrary small perturbations.
The ten-point threshold stays fixed. All these fits use future information. Their value is to exclude explanations, not to predict behavior.

### Final audit after scoring

On 241 the 50 ppm joint maximum gained 9.55 points, the 100 ppm maximum 11.48.
We found two scoring issues to disclose. We leave all thresholds fixed.

- The earlier implementation used the exact prior when no depths constrained the clock. The written strip algorithm adds half a strip and 1 ns at either end.
  Use the written padding on the empty case too. This affects control 248, lockout 90 s, trial 233. Preserve both counts.
- We saw only six opposed votes and one prior tie on 241. We then calculated the most any outcomes could favor order on the selected cases.
  Hold decisions, scored cases, block weights and votes fixed. Give one point for opposite votes, half for a prior tie and zero for agreement.
  We saw 31/420 as the limit. Add this diagnostic to all runs. An unreachable threshold is an inadequate test of an advantage.
  Keep this limit separate from what changing the clock and forcing a prediction on all decisive cases could buy.
