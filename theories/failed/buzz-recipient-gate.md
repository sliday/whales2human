# A recent recipient start did not improve the partner-buzz update

**Retire the fixed gate.** On 2,871 forecast minutes with 1,172
marked starts, adding the partner cue only after recent B starts
scored .479543 nats per minute, compared with .479170 when adding it
at every issue and .474250 using B's history and movement alone.
All four deployments met the planned count requirement.

T01 · [#1691](https://github.com/DenisSergeevitch/whales2human/pull/1691)
· @SeiOkami with OpenAI Codex · 22 December 2026 · exploratory
· [Plan](../../experiments/buzz-recipient-gate/plan.md)
· [Replay](../../experiments/README.md#t01-recipient-state-gate)

## Did the cue help more when B had started?

By B's minute boundary, an earlier complete minute on A has either
an annotated start or a zero. The joint forecast C uses the two
animals' available depth, movement, strokes and prior start records.
The partner update raises log odds for an A start and lowers them for
a zero, in proportion to how unexpected the flag was. The fixed
active-only rule enables this update if either of B's last two complete
minutes contains a marked start. The quiet-only rule enables it after
two zeros. Both wearers' annotations come from the credited study teams.

| Tags | B starts / minutes | C | Uniform | Active only | Quiet only | Uniform minus active |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 533/1,288 | .554153 | .546629 | .548461 | .552321 | −.001832 |
| 244a/245a | 121/471 | .449938 | .454766 | .451559 | .453144 | +.003207 |
| 255b/c | 314/727 | .407459 | .408813 | .407550 | .408723 | +.001264 |
| 259a/b | 204/385 | .511456 | .506472 | .510604 | .507325 | −.004131 |
| Equal deployments | **1,172/2,871** | **.480751** | **.479170** | **.479543** | **.480378** | **−.000373** |

Lower log loss is better. On 1,588 recent-start minutes, there were 993
target starts. On 1,283 two-zero minutes, there were 179. On 241, the
only deployment with strong proximity evidence, the uniform update also
helped on two-zero minutes (.387579 versus C's .391949). Omitting 241
turned the aggregate active-over-uniform difference slightly positive
(+.000113) while active then lost to C (−.000287). Omitting 259 also
turned the difference against uniform positive (+.000879). The central
95% range of the 256 ordered deployment resamples was −.002982 to
+.002235 against uniform and −.001003 to +.004247 against C.

Each of the 81 hypothetical clock settings scored the same 2,871
targets. Active-only saving against uniform ranged from −.000624 to
+.000421. Its saving against C ranged from +.000764 to +.001467.
Of the 2,874 nominal eligible rows, three were outside the shift
intersection. Before that restriction, the nominal paired directions
left out 1,773 minutes for B history, 2,037 for depth, 2,077 for A
history and 13 off-mask targets (eleven recent-start, two two-zero).
There were no unknown target flags among otherwise eligible rows.
Archive flags and masks give annotation coverage, while unmarked
ongoing clicks remain possible.

### Gains by recipient state

The planned subgroup breakdown below was added after review on 23 December 2026.
Positive values are reductions in log loss (C minus uniform, nats) on
the same target minutes as the main comparison.

| Deployment | Two preceding B zeros | At least one recent B start |
| --- | ---: | ---: |
| 241a/b | +.004371 | +.009802 |
| 244a/245a | −.005299 | −.004106 |
| 255b/c | −.002702 | −.000170 |
| 259a/b | +.013479 | +.001229 |
| Equal deployments | **+.002462** | **+.001689** |

The uniform update helped on the same two deployments in both states.
Earlier evidence available before this plan also pointed against an
active-only gate. In [my previous analysis #1226](https://github.com/DenisSergeevitch/whales2human/pull/1226),
a different timing rule saved .003606 nats after two B zeros and lost
.001144 on the other 1,588 minutes. These are reused observations.

## Earlier activity and individual errors

On 2,581 paired targets, the active-over-uniform advantage exceeded
the earlier-placebo advantage on 241, 245 and 255. On 241 both
comparisons favored uniform (−.002524 forward, −.002721 earlier).
On 245 both favored the gate (+.003494 forward, +.003337 earlier).
On 259 both favored uniform (−.004390 forward, −.002223 earlier).
The earlier placebo deliberately supplies a future A flag at an earlier
B decision. Similar differences are consistent with persistent shared
activity. The placebo comparison does not overcome the primary loss.

At 50%, active-only missed 706 decisions and uniform missed 705.
On 244a row 33183, A's start raises the uniform probability from
45.8% to 54.5%. Active-only holds it at 45.8% and misses B's start.
On 255b row 41929, active-only holds the forecast at 46.3% and
corrects a false alarm that uniform issues at 54.5%. The row export
records all misses for reruns.

This analysis reused the same spent [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) deployments as
[#1208](../current/buzz-placement.md) and [#1230](../current/buzz-history.md).
The [assignment and proximity audit](norway-pair-separation.md) supports
forecasting marks on distinct wearers. It cannot identify a recipient
of a particular sound. Shared prey, dive phase and ongoing hunting
remain plausible. Test a frozen comparison on new nearby pairs with
synchronized direct arrivals and continuous behavior and prey records.

## 22 December 2026 · Method details recorded after scoring

The frozen comparison is unchanged. The implementation inherits these
definitions from the [archive reader](../../experiments/buzz-direction/score.py),
[T-547](../../experiments/buzz-within/score.py) and
[#1208](../../experiments/buzz-placement/score.py).

- **Read each stream.** Identify a deployment by the final four
  characters of the source tag ID. Use each original table row number
  as a locator and the archived UTC minute start as the origin. For
  S148M, use `Tag_ID`, `Start_UTC`, `depth_first`, `fl_rate`,
  `Session == "Baseline"` and `nBUZZ` capped at 1. For S160W use
  `ind`, `datetime`, `depth_first`, `fluken`, `fitBool_baseline`
  and `BUZZ_pres`. Treat missing masks as false. Reject ambiguous
  tag IDs or nonbinary observed flags. Convert seconds to integer
  tenths only when within .0001 of the original value in tenths, and
  require exactly 600 ticks between adjacent rows. Apply no additional
  recording-origin correction. Only the frozen deployment list
  enters comparisons. Keep each sequence intact across midnight.
- **Issue and screen.** At B index i use B's first depth at i (at least
  20 m) and B indices i−5 through i−1. At A index j, use A indices
  j−4 through j. Choose j as the latest whose 60 s bin ends at least
  30 s before issue, including equality. Demand a lag strictly below
  90 s so a stale edge row cannot stand in for an absent bin. Both
  histories require baseline and finite depth, stroke and start flag
  at every index. Score B index i only with the baseline mask and an
  observed flag. Screen in the order B history/finite issue depth,
  shallow, A history/lag, B target. Apply −15, 0 and +15 s to the
  second listed device in each held pair relative to the first and
  rebuild the forecast. Fit records keep their original clocks.
- **Fit only on the three older deployments.** H uses B's issue depth,
  depth changes from i−1 and i−5, stroke rate at i−1 and its five-bin
  mean, start flags at i−1 and i−2, and its five-bin start count.
  C adds A's depth at j, A's depth changes from j−1 and j−4, strokes
  at j and their five-bin mean, start count for j−4 through j−1,
  start flag at j−1, absolute A–B depth gap and seconds from the end
  of A's cue to B's issue. Predict B's start separately from the
  fit q for A's flag at j, using the same C inputs for q. Give each
  B minute total training weight one by dividing that weight among
  available A streams. Use training weighted means and population
  standard deviations for column scaling, replacing scales below
  10⁻¹⁰ by 1. Minimize summed weighted logistic loss plus five
  times the sum of squared standardized slopes. Leave the intercept
  unpenalized. Start coefficients at zero, stop Newton updates at a
  maximum absolute change below 10⁻¹⁰, and error after 50 updates.
- **Score and audit.** Uniform adds log(1.5) × (X − q) to C's log odds,
  so a zero can lower the odds. The active and quiet alternatives
  apply that exact adjustment only in their chosen gate. Use
  Bernoulli log loss in nats, date-weighted within the frozen
  intersection as specified in the plan. At 50%, equality counts as
  predicting a marked start. For the placebo choose the latest B bin
  ending at or before A's selected bin begins. Require that earlier
  decision to pass the same screens and use its own C, q and gate,
  substituting the later A flag. Score the forward and placebo
  variants on the same matched rows. Compute the descriptive 2.5th
  and 97.5th percentiles with linear interpolation on the 4⁴ ordered
  resamples of whole deployments.

To make the denominator choice explicit, using the reported clock
alone would give 1,174 starts in 2,874 targets (535/1,291 on 241).
The frozen comparison excludes cases without a score at every offset,
giving 1,172/2,871 (533/1,288 on 241). The other three groups retain
all their nominal targets. The [replay](../../experiments/README.md#t01-recipient-state-gate)
prints both inventories before reporting the comparison.
