# T-451 · Does the tag wearer move its next click away from another whale's click?

**Inconclusive (exploratory). Avoidance was not supported, and the data
leaned the other way.** When another whale's next click was due within
25 ms of the tag wearer's own next click, the wearer did not move its
click away from it. The fitted shift pointed *toward* the other click in
all 14 date folds. The planned avoidance test gave p = 0.968. The
frozen verdict is **inconclusive**, not refuted, because the data could
detect a planted 5 ms avoidance shift in only 5% of 20 trials.

@Takexito · [#451](https://github.com/DenisSergeevitch/whales2human/pull/451) ·
[Frozen plan](../../experiments/click-avoid-plan.md) ·
[Scorer](../../experiments/click_avoid.py) ·
[Independent checker](../../experiments/click_avoid_check.py) ·
[Replay](../../experiments/README.md#click-avoidance) ·
Independent check of [#22](https://github.com/DenisSergeevitch/whales2human/pull/22)
using a different method and more dates.

## The idea in plain words

A sperm whale coda is a short pattern of clicks. Each click is a burst
of pulses lasting about 10 to 25 ms. When two whales call at once, their
clicks can land on top of each other. Echolocating animals are known to
shift calls to avoid that kind of overlap. If whales do it with codas,
the tag wearer should place its next click a little *earlier* when the
other whale's next click is due just after its own, and a little *later*
when it is due just before.

A general slowdown during overlap would move clicks later whichever side
the other click falls on. So the test looks only at the **side**. The
unsigned "near collision" effect sits in the baseline.

## What was predicted

- **Prediction time** `t0`: each click `k` of a wearer coda that has
  one click before it and one after it. Only clicks at or before `t0` on
  the wearer's own tag are used. On the wearer's own tag, another whale's
  click is recorded within a few milliseconds of when it reaches the
  wearer.
- **Wearer forecast** `F_w`: repeat the wearer's last gap. **Outcome**
  `y`: actual next click minus `F_w`, in ms, clipped to ±40 ms.
- **Other voice projection** `F_o`: an annotated non-wearer coda's last
  click at or before `t0` plus its last gap. It must not yet be due at
  `t0`. If several qualify, the nearest is used. `Δ = F_o − F_w`.
- **Cue** `x = −sign(Δ) · max(0, 1 − |Δ| / 25 ms)`. Avoidance predicts
  a **positive** coefficient on `x`.
- **Baseline M0:** the wearer's last gap, its last change of gap, first
  click, position, any qualifying other voice and the unsigned nearness.
  **M1** adds `x`. Ridge regression (λ = 1), leave-one-date-out
  mean squared error.
- **Gates** (all needed for "supported"): G1 positive coefficient
  overall and in every fold. G2 held-out gain, with half of the dates
  that have at least 10 near opportunities improving. G3 one-sided
  coda-level sign-flip p ≤ 0.05. G4 still positive after removing the
  dominant tag's date from training and testing.

## Data and counts

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero,
Paradise and Diamant 2026, DSWP recordings) supplies the click times and
the wearer flags. Each tag's date comes from the `Date` column of
[S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`
(Sharma et al. 2024), joined on `codaNUM2018`. These are 21 tags with
retained opportunities on 14 dates from 2014 to 2016. They are the same
recordings as S01 and earlier S19A studies, not new encounters.

| Step | Count |
| --- | --- |
| Candidate wearer clicks (`k = 1 … n − 2` on `Focal` = 1 rows) | 5,275 |
| Wearer row with unknown clicks (over 40 clicks or a zero gap) | 58 |
| Duplicate in target (cross-view rule) | 889 |
| Duplicate in history (any flagged row in the 10 s history) | 126 |
| Echo-like row in history | 0 |
| Second wearer row running at `t0` | 36 |
| Other voice's clicks up to `t0` unknown | 50 |
| **Retained** | **4,116** in 1,090 wearer codas |
| With another voice's projection (`other = 1`) | 1,056 |
| Near collisions (`|Δ| < 25 ms`) | **123** (77 with `x > 0`, 46 with `x < 0`) from 96 wearer codas |

The rows reconcile (5,275 = 58 + 889 + 126 + 0 + 36 + 50 + 4,116). The
cross-view duplicate rule flagged 457 rows. These rows have the same
click count and every gap within 2 ms of a wearer row on another tag the
same day, and both sides are flagged. **The rule removed 1,015
opportunities, 34 of them near collisions.** sw133b has no `Focal`
labels and gives no candidates. `other = 0` means that no annotated
other-voice click was projected. It never means silence.

**Dominant tag: sw061b (2 March 2015)** supplies 1,692 of the 4,116
opportunities and 62 of the 123 near collisions. These are cases
(clicks), not animals.

## Result

| Measure | Result |
| --- | --- |
| Mean `y` when `x > 0` (avoidance predicts later) | −11.04 ms (n 77) |
| Mean `y` when `x < 0` (avoidance predicts earlier) | −2.96 ms (n 46) |
| Mean `y` with no near collision | −9.34 ms (n 3,993) |
| `x` coefficient (standardised), all dates | −0.504, **negative in 14 of 14 folds** (G1 fail) |
| Held-out MSE, M0 vs M1 | 346.3394 vs 346.1100 ms², gain +0.229 (positive only because the fitted sign is the opposite one) |
| Dates with ≥ 10 near collisions improved | 3 of 4 (G2 pass) |
| Coda sign-flip null, avoidance tail (10,000 draws) | p = 0.968 (G3 fail) |
| Drop 2015-03-02 (sw061b), refit | gain +0.036, coefficient −0.473 (G4 fail) |
| Power: avoidance of up to 5 ms planted | supported in 5% of 20 |
| Reverse (attraction) planted | supported in 0 of 20 |
| **Verdict (frozen rule)** | **inconclusive** (power below 80%) |

Mean `y` by side, by date and tag (ms; n in brackets):

| Date | Tag | `x > 0` | `x < 0` | no near collision |
| --- | --- | --- | --- | --- |
| 2014-04-16 | sw106a | +20.41 (1) | — | −3.58 (169) |
| 2014-04-16 | sw106b | — | −5.88 (2) | −5.83 (97) |
| 2014-04-24 | sw114a | — | — | +40.00 (2) |
| 2014-04-24 | sw114b | −40.00 (1) | +39.33 (1) | −16.00 (84) |
| 2014-04-29 | sw119a | −8.52 (1) | +10.87 (1) | −9.70 (22) |
| 2015-03-02 | sw061b | −11.63 (40) | −4.84 (22) | −9.53 (1,630) |
| 2015-03-19 | sw078a | +23.92 (1) | +7.60 (2) | −10.31 (241) |
| 2015-03-19 | sw078b | — | — | +8.00 (29) |
| 2015-03-19 | sw078c | — | — | −7.73 (64) |
| 2015-03-26 | sw085a | −16.40 (9) | −4.81 (7) | −11.91 (662) |
| 2015-03-31 | sw090a | −14.84 (1) | — | −11.47 (199) |
| 2015-03-31 | sw090b | — | — | −18.32 (45) |
| 2015-04-01 | sw091a | −5.77 (9) | −4.91 (6) | −3.79 (116) |
| 2015-04-01 | sw091b | −20.60 (1) | — | −0.45 (20) |
| 2015-04-07 | sw097a | — | — | −6.29 (50) |
| 2015-04-10 | sw100a | — | — | −20.74 (69) |
| 2015-04-10 | sw100b | −17.26 (6) | −4.45 (4) | −8.96 (196) |
| 2016-04-12 | sw103a | +4.69 (3) | −2.50 (1) | +1.94 (165) |
| 2016-04-24 | sw115b | — | — | −40.00 (7) |
| 2016-05-12 | sw133a | −5.43 (3) | — | −10.05 (64) |
| 2016-05-13 | sw134a | −40.00 (1) | — | −13.55 (62) |

On the four tags with at least ten near collisions (sw061b, sw085a,
sw091a, sw100b), the mean on the `x > 0` side was below the mean on
the `x < 0` side. That is the opposite of avoidance. The per-date gains
and fold coefficients are printed by the scorer.

**Counterexamples to avoidance.** In the closest projections, the other
click was due 0.02–0.63 ms *before* the wearer's forecast, so avoidance
predicts a later click. Instead the wearer clicked 40 ms early (clipped)
on sw091a CSV line 2647 click 2, sw085a 1930 click 2 and sw061b 595
click 3. It clicked 11.0 ms early on sw100b 2998 click 3. The scorer's
`--posthoc` output lists all 12 nearest cases.

## Planned sensitivity analyses

| Variant | Near collisions | Mean `y`, `x > 0` / `x < 0` | Coefficient (folds > 0) |
| --- | --- | --- | --- |
| W = 15 ms | 74 | −12.87 / −1.84 | −0.482 (0 of 14) |
| W = 40 ms | 209 | −8.80 / +0.77 | −0.525 (0 of 14) |
| Steady rhythm only (`k ≥ 2`, last gaps within 20%) | 54 | −18.42 / −5.72 | −0.681 (0 of 13) |
| Outcomes within 5 ms of an annotated other click removed | 109 | −11.46 / −1.32 | −0.591 (0 of 14) |

## Post hoc checks (after scoring, not in the plan)

- **The opposite tail.** Under the same sign-flip null, the attraction
  tail has p = 0.032. On the raw scale the coefficient is −5.0 ms per
  unit of `x`. This direction was not predicted, so it is a lead for a
  new test, not a finding.
- **Shared clicks.** Seven near collisions had `|Δ| < 1 ms`. That is far
  closer than two independent whales would plausibly line up. In 13 of the
  123, the other-voice row shares two or more earlier clicks (within 1 ms)
  with the wearer row: ten on sw091a, two on sw085a and one on sw100b.
  These look like the same clicks annotated under two roles. The
  plan's echo screen caught only rows with identical click counts and
  found none. Without the 13: 110 near collisions, coefficient −0.481,
  negative in 14 of 14 folds, avoidance p = 0.955. After also dropping
  2015-03-02, the gain is −0.083 and the coefficient −0.367.
- **That last gain is unstable: one wearer coda flips its sign.** (Added
  at review, post hoc, after a leverage check by
  [@vezmenov](https://github.com/vezmenov) on #451; recomputed here by
  both the scorer and the checker.) The sw091a wearer coda on S19A CSV
  line 2605 (header = line 1) has a stored second gap of 1.4 µs. Its
  clicks 1 and 2 both lie within 0.08 ms of the same click of the cue
  row on line 2604. The P3 screen counts matched *cue* clicks, so it
  counts one and keeps the row. Starting from the 2,411 cases left after
  the 13 shared-click cases and 2015-03-02 are removed (48 near
  collisions, gain −0.083, the earlier version above):

  | Further cases removed (post hoc) | Cases | Near | MSE M0 → M1 (ms²) | Gain | `x` coefficient (folds > 0) |
  | --- | --- | --- | --- | --- | --- |
  | none (earlier version) | 2,411 | 48 | 350.4017 → 350.4844 | −0.083 | −0.367 (0 of 13) |
  | the 3 near cases of line 2605 (`k` = 1, 5, 10) | 2,408 | 45 | 349.3175 → 349.1006 | **+0.217** | −0.519 (0 of 13) |
  | the whole wearer coda on line 2605 | 2,398 | 45 | 349.6138 → 349.3950 | +0.219 | −0.520 (0 of 13) |
  | every case whose wearer row or selected cue row has any stored gap ≤ 1 ms | 2,365 | 45 | 331.2359 → 330.7267 | +0.509 | −0.767 (0 of 13) |

  The same ≤ 1 ms screen on all 4,116 retained cases (shared-click cases
  and all dates kept) leaves 4,066 cases and 120 near collisions, gain
  +0.211, coefficient −0.623 (0 of 14 folds). The sign of the *gain* in
  the P3 + dominant-date check therefore depends on three cases. It
  should not be read as evidence either way. The fitted `x` coefficient
  stays negative (toward the other click) in every variant and every
  fold, and the frozen gates and verdict do not change. These are
  leverage checks chosen after seeing the data, not tests.

- **Rule 5 recomputed from the observed prefix (added at review,
  post hoc).** An automated review of #451 found that the exclusion
  "second wearer row running" reads the other wearer row's *last* click,
  so clicks after `t0` could decide whether a case is kept. The frozen
  plan is internally inconsistent here. Its prediction-time clause says
  every eligibility check uses only clicks at or before `t0`, except the
  target click and the duplicate and echo flags. Its eligibility rule 5
  spells out the whole-row test ("an unknown end or a last click at or
  after `t0`"), and the scorer implements that rule as written. The
  plan revision is unchanged. Rule 5 as written stays the primary rule,
  and a prefix-only version is reported as a post hoc sensitivity
  analysis. This choice was made before the alternative was run. In the
  prefix-only rule, another wearer row that started in the 10 s history
  counts as running when its clicks up to `t0` are not all known (as in
  rule 6), when only one of its clicks is at or before `t0`, or when
  repeating its last observed gap puts its next click after `t0`. A
  synthetic self-test shows that the frozen rule treats two rows with the
  same prefix differently at `t0` = 10.4 s (clicks 10.1, 10.3 vs 10.1,
  10.3, 10.5) and the prefix-only rule does not. **On the data nothing
  changes.** All 36 exclusions come from two sw061b wearer rows (CSV
  lines 182 and 396) whose stored clicks stop before `t0` because of a
  non-positive gap or more than 40 clicks. No complete wearer row ended
  at or after `t0`, so the future-click clause never fired. The
  prefix-only rule excludes the same 36 cases and retains the same 4,116
  cases, identical in every feature and outcome. The gates, p = 0.9681,
  power 5%, the G4 refit and all four planned sensitivity lines are
  identical, and so is the verdict (inconclusive). The checker
  reproduces the counts, MSEs, coefficient, S and G4 refit with its own
  code.

## What this does and does not show

- It does **not** support click-level avoidance. It agrees with
  [#22](https://github.com/DenisSergeevitch/whales2human/pull/22), where
  a fixed 5 ms push away from the other voice increased error. The two
  analyses share the seven S01 development dates, so this is a
  calculation on mostly the same recordings plus seven more dates, not
  a biological replication.
- The lean toward the other click is **consistent with** several
  explanations, and none of them is identified. (1) Whales may pull their
  clicks toward each other's rhythm. (2) Clicks close together may be
  attributed to the wrong voice, as the 13 shared-click cases and the
  microsecond-gap wearer coda on line 2605 suggest.
  (3) Annotators may place close clicks consistently.
- **Strongest limitation: power.** Only 123 near collisions remained,
  half from one tag, and the residual spread is about 18.6 ms. A real
  5 ms avoidance would be missed 19 times in 20.
- Three exclusion checks look at whole rows rather than only marks up
  to `t0`: the cross-view duplicate flag, the echo flag and "second
  wearer row running". They only remove opportunities. They never set a
  feature value. Removing opportunities this way still selects the cohort
  with information from after `t0`. For "second wearer row running"
  the post hoc prefix-only rule above removes exactly the same 36
  cases. The duplicate and echo flags are exempt in the plan and were
  not changed.
- Missing annotation is not silence. Unmarked voices could have clicked
  anywhere. Depth, posture and travel time are not modelled. Nothing
  here shows that the wearer heard the other whale.

## Next test

Use recordings where each whale's clicks can be assigned independently
of their timing, for example by arrival direction on a multi-hydrophone
tag or by pulse structure measured from audio. Gather at least 500 near
collisions from five or more wearers, with no tag supplying more than a
third. Freeze the attraction direction as the prediction, keep the same
baseline and null, and screen shared clicks (any two clicks within
1 ms) before scoring. Screen within rows too, not only between them, as
[@vezmenov](https://github.com/vezmenov) suggested on #451: before
scoring, exclude any case whose wearer row or cue row has two observed
clicks up to `t0` within 1 ms of each other. This check uses only the
observed prefix, so it never screens on future outcomes, and it keeps
microsecond gaps out of the log-gap predictors. It would not remove
case `k` = 1 of line 2605, where the 1.4 µs gap is the outcome itself.
Such a case stays in and is clipped, because screening on the outcome
is not allowed.

## May 2018 transfer of the attraction lead

@vezmenov's [#452](https://github.com/DenisSergeevitch/whales2human/pull/452),
published as [T-451 / #452](approach-click.md), had already frozen the same
post-hoc attraction direction and strict S19A fit (4,053 opportunities, raw
`x` coefficient −6.6118 ms per unit) and scored May 2018. Its strict M0/M1
squared errors were **388.290/388.536** on 819 clicks, so a May outcome from
this model was already public. [T-1792](../../experiments/click-attraction-results.md)
excludes sw140a, leaving **678 opportunities**, and adds **equal-date scoring
and exact sign-flip enumeration by coda**. The frozen plan's contrary novelty
statement is preserved but corrected here. Only **14 near opportunities**
qualified: 11 on 20 May and 3 on 23 May, below the planned 30 total and 10 per
date.

The lead did not transfer. The overall sign contrast was **−1.644 ms**
(attraction requires positive); fixed M0/M1 squared errors were
**394.420/394.915**, and the exact coda-level attraction tail was **p = .641**.
The sign was positive on 20 May but negative on 23 May. All four transfer
gates failed; with the frozen coverage shortfall the verdict is
**inconclusive**, not a powered refutation and not partial confirmation.
A post-hoc scale-matched check clips the common local-pace shift to ±40 ms,
like the outcome: M0/M1 are **439.899/440.418**, so the cue still loses. The
original unbounded shifts (153 of 383 beyond ±40 ms, down to −284 ms) explain
the otherwise huge frozen-control errors 4994.635/4995.021. The simpler T-22
toward result and #452's May result were already known, so this remains
exploratory reuse, not blind biological replication.

## Commands

```sh
python3 -I experiments/click_avoid.py "$D" --test --cases scorer.tsv
python3 -I experiments/click_avoid.py "$D" --posthoc
python3 -I experiments/click_avoid_check.py "$D" --cases check.tsv --posthoc
cmp scorer.tsv check.tsv
```

The checker was written separately from the plan alone, with its own
parser, selection loop and Cholesky solver for the same ridge objective,
standardisation and features. Its 4,116-row case table is byte-identical
to the scorer's. Every exclusion count, both MSEs (to 10 decimals), every
coefficient, S and the G4 refit agree. The largest difference in any
per-date gain or coefficient is below 1e-9. It checks the calculation on
the same data, not the biology. **Order of work:** the checker happened
to finish before the scorer was first run on data. The scorer had
already been written and self-tested against synthetic cases. It was
committed unchanged before its first data run. The post hoc section was
added in a later commit, and the frozen output did not change. The
P5–P6 leverage checks (line 2605 and the ≤ 1 ms screen) were added at
review. The checker's `--posthoc` option recomputes them with its own
shared-click count and solver, and its numbers match to six decimals.
`--posthoc` changes neither the case table nor the frozen output.
The P7 prefix-only rerun of rule 5 was added after the automated review.
The scorer prints it as P7 under `--posthoc`, and the checker prints it
as three `prefix rule 5` lines.

The [paired interruption audit](paired-interruption.md) uses two views
to check whether an apparent missing click could be an annotation gap.
Its 64 paired prefixes on five spent dates include no qualifying
near-beat entry, so it leaves this result unchanged.
