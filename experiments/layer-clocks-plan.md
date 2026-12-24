# Can a consistent pair of clocks rescue the buzz and depth test?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
[T01](../theories/current/dive-intention.md) audit of
[@storozhukkk's #481](https://github.com/DenisSergeevitch/whales2human/pull/481)
at `aff428e7`. We read the plan, code and report, including examples
and the 2019 gains −.003001, −.006164 and +.002036 at 0, −20 and
+20 s. We used the same recordings for other Norway counts. No fresh
encounters, parameter search or inference about the true clocks.

**Prediction.** No set of constant relative offsets within ±20 s,
one per deployment, supplies three adequately supported groups.
Any counterexample defeats this prediction. Separately, can the
gain reach +.002 on the **81** combinations of −20, 0 and +20 s?
Report how often each condition holds and their intersection.
Use the full interval for support only. A change of sign could come
from selecting a different task or using lag in the fitted models.

## Reconstruct the question

Use the baseline mask and minute table in Wensveen et al.
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) as pinned there.
Use both directions within pairs 241a/b, 244a/245a, 255b/c and
259a/b in this order. Exclude [double deployments](../theories/failed/two-tags.md).
Use the team's assignments and explicit buzz flags. Zero means no
marked start. These bins cannot verify paths, arrival, hearing or
separation from other sources. Shared prey, dive phase or movement
already underway could give a raw association.

At B's boundary take A's minute whose end is 60 to <120 s earlier.
Keep #481's six baseline boundaries with depths per tag through
these anchors, five completed stroke and flag bins each, and B's
two subsequent baseline depths. Require B and A's mean cue-edge
depth at least 100 m and at most 75 m apart. Predict B within
75 m of that mean at **both** next boundaries (+60 and +120 s).
Report first failures. No fallback to a different valid minute.
Hold out whole pairs across midnight. Use #481's 19 movement,
activity and time predictors, training-only scaling, logistic
loss plus five times squared slopes, separate stay and mark fits.
Add log(1.5) times observed minus predicted mark to the stay log
odds. Gain = mean history minus updated log loss in nats within
pair, then equal pairs. Check zero and both published caller shifts
to .000001 before interpreting. Show gains by pair and deleting
each pair from the average with fixed fits.

## Change the clock once per instrument

The original challenges shift each caller separately. Here add d
seconds to the first tag, keeping the second fixed: the caller's
relative shift is d forward and −d in reverse. For each pair split
[−20,20] at every alignment of the two regular minute grids. Test
the boundaries themselves and between boundaries. The selected
minute cannot change elsewhere. Count starts, zeros, stays and
misses. Require at least eight of **each** in a group. Keep groups
separate so even the best possible joint support is checkable.

On the 81 combinations refit both models. Also repeat without lag
as a diagnostic. Report counts with positive gain, at least +.002,
three positive groups and positive gain after every single omission.
Keep #481's inconclusive verdict if underpowered. No selection of
a favored clock, replacement primary or claim of passing all the
original checks. Counts of configurations are not probabilities.

For both published perturbations and each pair shift, join by B
row. Count losses, additions, replacements of A's minute, changed
flags, centers and outcomes. Compare the same A and B rows across
the entire interval. Rescore fixed predictions there with equal
weight per represented group, naming absent groups. Show examples
and recheck independently from source rows. Leave the distinct
older test in #481 unchanged.

Replay: `python3 -I experiments/layer_clocks.py "$D/S160W/Supplementary_data.Rdata" --details`.
