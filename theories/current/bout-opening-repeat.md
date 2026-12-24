# T02 · Opening repeats did not beat a nearby cue

2026-12-22 · @SeiOkami with OpenAI Codex · [#1498](https://github.com/DenisSergeevitch/whales2human/pull/1498) · [Shared rhythm](shared-rhythm.md) · [Plan](../../experiments/bout-opening-repeat-plan.md) · [Replay](../../experiments/README.md#opening-repeat-and-the-next-marked-role)

**Inconclusive on reused recordings.** Knowing that the other role repeated
its first two intervals lowered equal-date Brier loss from **0.148680 to
0.148263** when predicting whether the wearer supplied the next marked start.
Using the preceding opportunity's repeat indicator, within the same
annotated episode and role, gave a larger gain on the same movable cases.
The result leaves shared activity and the wearer's existing rhythm as
plausible explanations.

## Test and sample

The prediction was issued on the wearer's tag clock, 100 ms after the third
marked click from a nonwearer role. An opening repeated if each of its first
two gaps was between 0.8 and 1.25 times the corresponding gap in that role's
last opening in the same episode. The outcome was whether the first marked
start in the next 4 s came from the wearer. A marked start by another role
scored 0. We censored windows with no qualifying next mark, a tied mark or a
disputed source. The outcome is conditional on a marked next start.

The baseline used the wearer's last period and how close the wearer was to
its expected next start, recent activity, role order, episode age and rank,
and both openings' intervals. Models were fit without the scored date,
putting simultaneous tag views and excerpts from the date in the same fold.
Date folds can share individuals. The known episodes were previously used,
including for [#1317](../failed/unanswered.md), which tested stopping and
found a similar contrast in reverse. [#258](../failed/opener-invites.md) tested
openers after a gap in the annotations. Here every issued prediction already
had two recent wearer starts and a previous opening from the cue role in
the same episode. [#1297](../failed/join-opening-match.md) compared the other
voice's gap with the wearer's last one.

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) provides
3,933 marks on 23 listed tags across 14 dates. We grouped by tag, recording
section and published Bout label. This yielded 269 episode views, of which
88 had an issued prediction and 78 contributed a scored prediction. The
Bout label is a grouping field, with uncertain meaning for coverage. We
restored the three sections of sw061b00 with [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues and took the modal date per tag from its historical table. Both
releases draw on the Dominica Sperm Whale Project. The replay checks all
three ledger digests. Separate table redistribution terms are unclear, and
the contribution ships code, aggregates and source row locators.

From 2,510 candidate nonwearer or unknown-focal marks, the scorer excluded
157 with unresolved source or episode, 2 without a usable cue prefix, 482
with a start already marked by issue, 1,340 without the required recent
history, 7 with ambiguous history and 36 with competing prefix clicks.
Among 486 issued forecasts, **349** had a qualifying next mark and **137**
had unknown outcomes. Unknowns included 134 with no next mark in the same
episode and horizon, two ambiguous marks and one tie.

## Results

| Opening | Wearer next | Other role next | Unknown |
| --- | ---: | ---: | ---: |
| Repeated | 141 | 133 | 116 |
| Differed | 27 | 48 | 21 |

Among observed next marks the raw wearer shares were 141/274 (51.5%)
after repeats and 27/75 (36.0%) after changes. A post hoc count showed
that 44 of the 75 scored changes came from 2 March 2015. Excluding that
date leaves 85/156 (54.5%) after repeats and 14/31 (45.2%) after changes.
The raw gap shrinks from 15.5 to 9.3 percentage points. The planned
forecast comparison uses all eligible dates.

Assigning every unknown outcome in each cue class first 0 and then 1 gives
ranges of 36.2–65.9% and 28.1–50.0% across all issued forecasts. These
are bounds on that imputation exercise. Physical behavior remains uncertain
in incompletely annotated windows.

| Date | Scored | Baseline Brier | With repeat |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 19 | .16015 | .15317 |
| 2014-04-24 | 6 | .05583 | .05255 |
| 2014-04-29 | 19 | .13898 | .14245 |
| 2015-03-02 | 162 | .21699 | .21617 |
| 2015-03-19 | 27 | .18136 | .16920 |
| 2015-03-26 | 30 | .19988 | .20136 |
| 2015-03-31 | 21 | .25744 | .25628 |
| 2015-04-01 | 28 | .12369 | .11913 |
| 2015-04-07 | 14 | .13364 | .12248 |
| 2015-04-10 | 8 | .08590 | .07443 |
| 2016-04-12 | 8 | .22959 | .22397 |
| 2016-04-24 | 4 | .03490 | .03659 |
| 2016-05-12 | 1 | .25035 | .27957 |
| 2016-05-13 | 2 | .01281 | .02834 |
| **Equal-date mean** | **349** | **.148680** | **.148263** |

Nine dates had both cue levels and both outcomes. The gain of **.000417**
has a descriptive 95% interval of **−.005667 to +.005444** from resampling
fixed date contrasts. This shares training folds and some whale IDs. Removing
March 2, the largest date, and refitting gave **+.000815**. On the 188 movable
cases, the real cue gained **+.007332**, the preceding opportunity's cue
**+.011735**, and the following opportunity's cue **+.000634**. Rotations are
offline comparisons that keep cue order and episode membership with wrap.
The preceding cue beat the real cue, so the frozen forecast missed its gate.

[An earlier test in #33](../failed/next-role.md) also forecast whether the
wearer would start next within four seconds and compared Brier losses on
held-out dates. It used the split-five opening at click five. Adding that
cue worsened loss on all six scored dates (equal-date mean 0.210774 to
0.219640). Here the repeat cue slightly reduced mean loss but did worse
than the preceding cue on movable cases. Neither test established the
predicted advantage. Both reused Dominica recordings.

At a 0.5 threshold, the baseline missed 99 next roles and the augmented
model missed 98. The largest added Brier error was S19A cue line 469 to
wearer line 470 (header is line 1). The changed opening lowered the wearer's
forecast probability from .255 to .145. For cue line 518 to other-role line
519 it lowered .764 to .644, the largest improvement. The private audit
option records all issued decisions, including unknowns, with both forecasts
for scored decisions. The second implementation checks source pointers and
refits the held-date loss from the audited features by a different numerical
method. It shares the primary opportunity selection.

## Source and timing limits

The duplicate screen flagged 109 marks credited to two wearers on the same
date. Such histories or outcomes were excluded when relevant. An additional
competing-click screen compares times within 2 ms around either cue prefix.
Requiring the cue and earlier wearer pulse medians to differ by more than
0.10 ms (at least two stored estimates each) left 253 scored cases and
reversed the gain (**−.000697**). Pulse spacing is a source check with residual
path and measurement uncertainty. Focal/IDN identifies the intended wearer
under the catalogue labels. The other role can pool animals. The tag clock
measures marked arrivals, and there is no propagation or direct-path
calibration here. The forecast cannot verify hearing or earlier movement.
Known outcomes can still omit earlier unmarked calls.

The next test needs localized caller and wearer tracks with audio coverage,
movement history and both repeat classes in the same episodes. Retain all
covered windows and predeclare the comparison with nearby repeat cues.
