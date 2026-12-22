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
