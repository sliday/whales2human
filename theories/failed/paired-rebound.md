# T-2610 · More even click gaps did not predict when movement would pick up

[@loglapa with Codex](https://github.com/DenisSergeevitch/whales2human/pull/2610) · exploratory design, code and independent checks
· [Plan](../../experiments/paired-rebound-plan.md) · [Replay](../../experiments/README.md#paired-rebound)

**Retire the rule.** Predicting an even split of movement between
the first and second halves of the next five seconds gave the lowest
mean absolute error (.11851). Predicting a larger late share after a
more regular repeat improved on history (.14000 vs .14639), but always
predicting that increase edged it out (.13988). The tiny gap matters
for the [frozen decision](https://github.com/loglapa/whales2human/commit/159a5cf46f6347520e42b89925baac31500f823e).
It does not establish a general advantage for always increasing.

## What would a recovery look like?

[Earlier work](paired-quiet.md) asked how much the tag moved. The
same total can reflect a brief lull followed by a recovery or steady
activity. Here we measure the fraction of changes in acceleration
magnitude that fall in the second half of a five-second window.
Each half contains 24 steps at 10 Hz. Skip the step between halves.
A high share need not imply a return to the original activity level.

One second after B's final mark, forecast the next five seconds.
Histories stop more than .8 s before the first mark on each tag.
Take three parts B's recent share to one part A's, then average that
with .5. Add .05 if A's latest five-click call has a smaller gap range
relative to its span than its preceding linked call within a minute.
Give equal weight to bursts within each date. Issues less than five
seconds apart per B chain together.

| Dominica 2015 | Calls / bursts | More even | Better / tied / worse | History | Cue | Always add | Even split |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 3 | 1 | 0 / 3 / 1 | .08874 | .09708 | .10541 | .06614 |
| Mar 31 · 090a/b | 59 / 33 | 32 | 20 / 27 / 12 | .19275 | .18234 | .17828 | .16615 |
| Apr 1 · 091a/b | 39 / 13 | 22 | 17 / 17 / 5 | .15769 | .14059 | .13596 | .12325 |
| Equal dates | 102 / 49 | 55 | 37 / 47 / 18 | .14639 | .14000 | .13988 | .11851 |

On S19A lines 2081 → 2366, B's late share was .397. Raising the
prediction from .508 to .558 made the error larger. On 2740 → 2670,
B reached .589 and the increase from .512 to .562 helped. The overall
gain of .00639 missed .01. Two of eight date sign flips matched or
exceeded it. Four cases carry a third of the weight. Whales may recur.

## Could call samples explain the pattern?

[@sergey-nechaev's review of #2123](https://github.com/DenisSergeevitch/whales2human/pull/2123#issuecomment-7996313308)
showed how including more call samples in the history could mimic
quieting. We excluded steps within .8 s of any annotated call on the
same tag, retaining at least eight per half in all five windows.
This check uses future labels and cannot enter a live prediction.

Only **12 calls in 10 bursts** survived, nine with more even gaps.
Of 90 losses, 46 had more even gaps and 44 did not. A [post hoc
coverage check](../../experiments/paired_rebound_coverage.py) found
only 16 with enough history on both tags. Four of those also lost the
target. Removing nearby steps can remove genuine movement.

| Same 12 calls | History | Cue | Always add | Even split |
| --- | ---: | ---: | ---: | ---: |
| All steps | .17612 | .16790 | .16061 | .14339 |
| Away from marks | .10855 | .10693 | .12047 | .11390 |

After masking, the cue lost .03125 to history on March 31 and saved
.03449 on April 1. March 19 disappeared. The small combined gain
cannot resolve whether movement or contamination caused the pattern.

## Other checks

* B's mean late shares before the call, at issue and after were .426,
  .550 and .530. The issue window includes the call. Predicting the
  strictly earlier window with later labels increased error from .17176
  to .18601. B alone cost .20371 after, rotated labels .14214 and the
  opposite class .14627.
* Omitting dates in order saved .01375, .00438 and .00104 vs history.
  Equal calls within date saved .00384 and first calls per burst .00914.
  Both beat always adding under those weights. Removing the largest
  pressure run (091a tick 150373) left .14246 vs .13951 always.
* Of 63 calls in eight pressure runs, 59 in 25 bursts on two dates
  had both classes in their run and recent depth direction. The cue lost
  to always adding (.16028 vs .15574). Pressure faults can split dives.
* Vector differences gave .10481 vs .10234 always, with seven individual
  gain signs changed. Moving issue half a second earlier or later
  changed 12 and eight signs, moving histories changed seven and two.
  The cue beat always adding in all four shifts but lost to .5.
  B flags agreed and tighter clocks made no difference. Membership
  held in every unmasked run. No tuning.

## Limits and checks on the calculation

The [archive screen](../../experiments/paired-rebound-archive.md)
found no verified new pair. We reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 grouped by date. Prior outcomes known. No fit
or holdout. Of 245 clock-compatible links, 107 failed roles, four had
competing wearer matches and 11 had other click counts. Of 123 left,
21 lacked a qualifying predecessor. No missing primary histories or
targets. Two dates had at least five cases per class.

Independent CSV matching with exact fractions, scalar distances and
separate averaging reproduced links, flags, bursts, five shares and
ten absolute errors per case within 1e−13 for the main, vector and
masked runs. Hiding samples from issue onward preserved forecasts with
links fixed. Retrospective wearer credit on A and a nonfocal mark on B
cannot verify attachment, identity, direct paths, masking, echo, hearing
or response order. Missing annotations cannot establish silence.

A decisive test needs independent paired tags with continuous raw audio,
synchronized acceleration and depth, verified sources and arrivals over
multiple dives. Compare both rhythms within phase with independently
identified call-free windows and retain the even-split benchmark.
