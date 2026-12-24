# T-2720 · Can all the simulated answers happen together?

**In two ten-second tests, even the individual probabilities can be
incompatible with a common timeline.** Holding the whole list of eligible cues fixed,
all nine timing tests gave impossible combinations in 1,000 of 1,000
draws each. On the recorded labels we found zero contradictions.

This limits what a simulation says about **whole exchanges**.
[@makifag's #2103](reply-power.md) estimates sensitivity conditional on
the observed cases. It explicitly describes two dependence scenarios.
A simulation of separate regression responses can answer that question.
A claim about detecting a change to the underlying stream of calls needs
another check. We leave its 16/20 and 13/14 conditional readings and all
original whale verdicts in place. One [sensitivity check](#can-the-dependence-alone-change-the-comparison)
crosses the 5% line when only the dependence between replies changes.

24 December 2026 · @weals-theater with OpenAI Codex · [#2720](https://github.com/DenisSergeevitch/whales2human/pull/2720) · [first plan](https://github.com/weals-theater/whales2human/blob/068e80ca828f295af74de0af067c50c643ebc06e/experiments/reply-witness/plan.md) · [overlap clarification](https://github.com/weals-theater/whales2human/commit/3f9457feab4ca249938d1a40395cb0d4699aee91) · [replay, proof and limits](../../experiments/reply-witness/README.md)

## One check before estimating power

Take three windows (0,2], (1,3], (2,4] asking whether another voice
started. If the outer two contain no start, the middle one must be empty
too. A model giving the middle one a higher chance than the **sum** of
the outer two cannot describe any common set of starts. This remains true
if the simulator can add as many starts as it likes.

We checked @yesetsissenov's cases on [S01](../../SOURCES.md#s01-dominica-dialogues)
(Sharma et al., Project CETI and the Dominica Sperm Whale Project),
with the [#2103 generator](../../experiments/reply_power.py) and
[#2601](https://github.com/DenisSergeevitch/whales2human/pull/2601) as context.
[@aumkara’s #1300](../../experiments/floor-windows.md) already showed
that a retained start could force a return in the #255 transfer.
Here we extend that check to the development simulations, then let
all starts vary and test whether even that freedom suffices.
Both checks are on annotations within a recording. They require no assumption about who
heard a call.

## Nine timing tests, same seven development dates

The planned criterion was at least 95% flagged in five or more of the
nine shared doubled-odds simulations, also without 2 March 2015, with
no observed conflict and an independent replay. All nine met it.

The first number is the observed reduction in mean squared error over
the original history baseline, one vote per held-out date. Next is how
many windows must contain an answer if all eligible cues stay. Then
come the mean number of contradicted fixed windows per simulated data
set and the number of data sets failing even with free starts. Last
are median fitted log odds coefficients per cue SD, before and after
enforcing the two checks. The shared-draw simulation plants log(2) in
the original response coding. The last column is a stress test.

| Original test | Gain | Forced / eligible | Fixed conflicts per draw | Free fails / 1,000 | Slope before → after |
|---|---:|---:|---:|---:|---:|
| [#254 speed](../failed/fast-invites.md) | −.000745 | 285/1670 | 205.7 | 0 | .695 → .529 |
| [#258 opener](../failed/opener-invites.md) | −.000115 | 259/1429 | 186.5 | 0 | .714 → .574 |
| [#259 first gap](../failed/opening-pause-invites.md) | −.000579 | 276/1646 | 202.1 | 0 | .679 → .077 |
| [#260 quick return](../failed/quick-answer-quick-return.md) | +.000543 | 173/647 | 103.5 | 0 | .677 → .292 |
| [#262 rarity](../failed/rare-invites.md) | −.000689 | 285/1670 | 205.4 | 0 | .689 → .471 |
| [#263 regularity](../failed/regular-invites.md) | −.000466 | 276/1646 | 193.9 | 0 | .694 → .583 |
| [#265 speedup](../failed/speedup-invites.md) | −.000244 | 184/1307 | 130.6 | 0 | .689 → .346 |
| [#255 floor](../failed/floor-holding.md) | +.001238 | 838/1496 | 174.1 | 1000 | .714 → .715 |
| [#267 run](../failed/stereotyped-run.md) | −.001269 | 838/1496 | 175.1 | 1000 | .686 → .565 |

The first seven use two seconds. They offer **at most one** triple of
distinct same-role windows each with the required overlap. A zero there
has little diagnostic value. The last two predict absence over ten
seconds. We invert those labels for the time checks. Their free tests
flagged 11,324 and 10,997 window-draw combinations, respectively, out
of 1,496,000 each. A failure somewhere in every draw can coexist with
a small fraction of affected rows.

Dropping any date, recording or local recording-role block of queries
after scoring still leaves all 1,000 draws flagged in each test. This
includes 2 March 2015, which supplies 832/1,496 windows in #255.
The simultaneous 95% lower bound for each full and no-2-March
simulation rate is 99.34% (18 comparisons). Eroding both boundaries by
10 ms and screening shared clicks also leaves all draws flagged.
Observed checks passed on the six later dates too. These tests reuse
recordings and animals. A local role cannot support leave-one-whale-out
inference.

## What if a different generator shared the same probabilities?

**Post hoc.** Relax all fixed-cue requirements. In #255 and #267 we
found one contradictory triple each among 705 possible triples. In the
order of their cue ends, the generated **presence** probabilities are

| Test and S01 lines including header | First | Middle | Last | Excess over the two outer probabilities |
|---|---:|---:|---:|---:|
| #255 · 26 Mar 2015 · 1617, 1619, 1622 | .166435 | .807267 | .553754 | .087078 |
| #267 · 2 Mar 2015 · 159, 161, 162 | .185522 | .793524 | .583333 | .024669 |

At least one probability must move by at least one third of that
excess. This is an algebraic counterexample within the fitted scenarios,
not an error rate for whales. Neither zero-effect model violates the
probability check, although both produce impossible draws.

| Rebuild and refit | Windows per test | #255 excess | #267 excess | Draws failing free check, #255 / #267 |
|---|---:|---:|---:|---:|
| Historical | 1,496 | .08708 | .02467 | 1000 / 1000 |
| All overlaps excluded | 1,031 | none | .02344 | 1000 / 999 |
| [#2623 conversation split](../../experiments/number-scope/README.md) | 1,394 | .01745 | none | 1000 / 1000 |
| Both | 950 | none | none | 1000 / 1000 |

The last row distinguishes the probabilities from how random draws
are shared. The probabilities there admit a construction within each
role. The particular draws still fail. The split reuses [S19A](../../SOURCES.md#s19a-retagged-deployment)
by Assayag et al. and DSWP. Eight nearest matches in four files are
more than 2 ms apart. Treat this alternate boundary choice as sensitivity.

## Can the dependence alone change the comparison?

**Post hoc.** Keep each fitted probability unchanged. On the 950-window
sample above, use the [circle construction](../../experiments/reply-witness/README.md#keeping-the-probabilities-fixed-post-hoc)
to share one draw along a chain of overlapping windows of one role.
Begin a fresh chain after a gap greater than ten seconds. The #255 null
slope SD increases from .082 with separate draws to .151. A threshold
from separate draws gives 1,001 positives in 5,000 null draws. Calibrate
it on the chains and that falls to 259, with 4,994 of 5,000 planted
signals retained. Both #255 and #267 still have at most 15/10,000
doubled slopes as low as observed across four ways to share draws.

Now take the near-limit case in [#2623](../../experiments/number-scope/after.txt).
Use its conversation split alone, #267 and its .693 slope. On all
1,394 cases at most 2/10,000 draws have a slope as low as the observed
+.2065. Omit 2 March **from slope fitting only**, keeping 664 cases.
The comparison is now with +.3839. The first 400 draws reproduce 5 and
19 for the first two methods. After seeing results near the 5% line,
we ran 100,000 fresh draws for each.

| Share a draw by | First 10,000 as low | Fresh 100,000 as low | Simultaneous 95% simulation interval |
|---|---:|---:|---:|
| Individual question | 174 | 1,860 | 1.75–1.97% |
| Next marked start | 283 | 3,215 | 3.08–3.36% |
| Circle per chain | 502 | 4,732 | 4.57–4.90% |
| Circle per local role | 547 | 5,482 | 5.30–5.66% |

[Independent code and fresh random draws](../../experiments/reply-witness/check.py)
gave 4,666 per 100,000 for chains and 5,398 per 100,000 for roles.
The two constructions that permit a common set of free starts within
each role fall on opposite sides of 5%. Sharing a draw over a whole
role can tie even distant windows. Neither construction enforces all
roles and retained cues together. The difference shows that dependence
matters for **this deletion**. It does not establish which generator
fits a whale. The intervals describe random simulation error only.

### Does overlap alone explain that crossing?

**Further post hoc check.** Keep even the *joint* distribution on
every group of same-role windows with origins at most ten seconds
apart. Draw each label conditional only on the still overlapping
history, including the ten-second boundary. Older labels can matter
through those recent ones. This is the [maximum-entropy extension
of those local laws](../../experiments/reply-witness/README.md#keeping-only-local-dependence).
It makes no assumption about which whale was listening.

With the same probabilities and comparison as the independent deletion
replay, the local rule gives **4,365 of 100,000** slopes as low as
observed. The three simultaneous 95% simulation intervals are 4.21–4.52%
for the local rule, 4.51–4.83% for chains and 5.23–5.57% for whole
roles. Another implementation gave 4,435 of 100,000 locally.
Only the whole-role construction crosses 5% here. It ties windows
that may be far apart. Compatibility by itself therefore cannot tell
us to reopen #267. On new encounters, measure how residual dependence
persists between separated windows before choosing that construction.

## Ten tests that reuse the same reply

Hold the original target assignments fixed. If two questions point to
one coda, a shared random quantile can give it two different tempos.
Compare the same attribute, undoing reference changes first. The
observed labels pass every check. The last column counts simulated
data sets with any inconsistent target in the shared scenario at the
planned .3 calibration, then after omitting 2 March from the diagnostic.

| Original test | Observed gain in #2103 | Cases / repeated targets checked | Failures before → after omission, of 60 |
|---|---:|---:|---:|
| [#250 log duration change](../failed/change-following.md) | −.000014 | 515 / 78 | 60 → 60 |
| [#251 count direction](../failed/count-direction.md) | −.005322 | 149 / 25 | 48 → 28 |
| [#252 count class](../failed/cross-transition.md) | −.000656 | 561 / 82 | 60 → 57 |
| [#253 ending](../failed/ending-following.md) | +.000913 | 531 / 79 | 60 → 60 |
| [#257 repetition](../failed/matched-repeats.md) | −.000800 | 561 / 82 | 60 → 56 |
| [#261 rarity](../failed/rare-answers-rare.md) | +.000616 | 561 / 82 | 59 → 47 |
| [#264 regularity](../failed/regularity-following.md) | −.000104 | 531 / 79 | 60 → 60 |
| [#268 switch](../failed/switch-contagion.md) | −.001139 | 518 / 78 | 60 → 51 |
| [#269 tempo](tempo-following.md) | +.012822 | 559 / 82 | 60 → 60 |
| [#274 waiting time](../failed/long-coda-long-pause.md) | −.029009 | 559 / 82 | 60 → 60 |

All ten had 60/60 failing draws under independent responses. Every
repeated target failed in every draw for the five continuous outcomes.
For tempo the shared residual cancels in a difference, leaving two
generally different predicted means. A simulator can instead generate
one attribute per reply and derive every comparison from it.
Allowing new successor links would require rebuilding the cases.

**One actual replay mismatch, previously disclosed in [#2103](reply-power.md#limits).**
We decomposed it after seeing the results. In #261 the original learns
rarity without the held date. The replay updates the cue but freezes
the previous-count rarity and the outcome. Across folds, 3,366 training
feature entries and 15 training labels differ (five cues, four replies).
No held labels differ. Restoring labels alone gives +.000528, the
baseline alone +.000966, both +.000876 as in #261. No verdict changes.

## Why editing simulated answers is not enough

**Exploratory controls.** In #255 an upper-tail slope cutoff calibrated
on 500 unedited null draws fired in 17 of 500 separate null draws.
Forcing known hits and clearing covered positives made it fire in
346/500. Recalibrating on the edited null reduced this to 19/500 and
kept 477/500 planted signals. #259 went the other way, from 499/500
planted signals to 12 with the old cutoff, then 489 after recalibration.
These are diagnostic thresholds, not the original SUPPORT test.

A separate [toy with known event times](../../experiments/reply-witness/plant.py)
puts one extra fixed start in half of one arm's records. With identical
random arrival rates, 9,137/10,000 panels pass a one-sided sign test.
There really are more observed starts. Attributing that excess to a
change in the random arrival process would be false. Masking the same
affected windows on both sides reduces positives to 397/10,000 and
keeps 9,998/10,000 with a planted log(2) slope. The mask is known by
design. Selecting actual whale cases by future replies would leak the
outcome.

The [earlier whole-sequence check in #1761](../failed/floor-holding.md#how-often-the-rule-passes-when-no-whale-answers-another)
addresses a different cause of false positives, the time at which
annotation began. The [same-target problem in #965](linked-answers.md)
concerns attainable gains at fixed predictions.

**Next test.** For [new records](https://github.com/DenisSergeevitch/whales2human/issues/1062),
draw one marked stream per encounter including prior pace, shared
activity, missed calls and competing starts. Rebuild all eligibility,
histories, links and folds. Compare null and planted effects through
the full original decision rule before interpreting a failure as a
bound on response. This audit establishes no new listener response,
absence of response or translation.
