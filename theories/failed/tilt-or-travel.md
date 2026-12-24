# Which way does a whale go when its nose points against its travel?

**The extra cue made the five-second forecast worse.** In all five eligible
later cases the tag was rising with the nose angled down. All five ended
shallower, as both models predicted. Allowing an accelerating opening to
predict more travel toward the nose raised the error in metres squared
from **0.284 to 0.302**. Retire this forecast. [Waiting for click three](#what-if-we-decide-exactly-on-click-three)
restored eight nose-up cases, all in one excerpt, and also raised error.

[T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· @sotnik000 with OpenAI Codex · 23 December 2026 · exploratory
· [Plan before scoring](https://github.com/sotnik000/whales2human/blob/f7618e698056c21e8c1f5500fb1fb1fadc940f1d/experiments/tilt-or-travel/plan.md)
· [Replay and independent check](../../experiments/README.md#tilt-or-travel)

## Why the other direction went missing

After scoring, we [checked the selection](../../experiments/tilt-or-travel/audit-plan.md)
at **all 273 outside starts** on the five later dates. Before any acoustic
filters, 26 had a downward tilt during a rise and 17 an upward tilt during
a descent. All 17 of the latter were five-click series in **one excerpt**,
sw100b003 on 10 April 2015. The third mark came 0.843–0.957 s after
the first. **None was available at the 0.8 s deadline.** Lines 3073 and
3074 even share an onset. Counts of labels need not count distinct sounds.

A later deadline alone could recover at most one date for the missing
direction. We did not move it. On the surviving cases the direction
indicator is constant, making the interaction identical to the ordinary
gap contrast. The two fits can still give different numbers because they
learned on both orientations. Comparing them here cannot separate a
general downward prediction from one that depends on tilt.

## What was predicted

[#777](sweep-lag.md) tracked pitch and depth agreement after the fourth
click. [#728](depthcurve.md) predicted travel against tilt after a speaker
change. [Gap order](depth-order.md) tested a general descent cue.
Here pressure and pitch already disagree before the first mark. A whale
can be completing a turn, or its tag can follow ordinary swimming motion.

Use Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) labels
from the Dominica Sperm Whale Project. At 0.8 s after an outside start
use (first gap − second gap) / (first gap + second gap), positive for
quickening. Predict the change in depth from issue to five seconds later
on Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) tag.
Depth increases downward. Read half-second trailing medians at native rate.

Both fits know the wearer's depth, tilt, recent movement through issue,
prior activity, opening span and both signed and absolute gap contrast.
Add the signed contrast multiplied by +1 for nose down and −1 for nose up.
Train both ridge fits once on earlier dates. The [plan](../../experiments/tilt-or-travel/plan.md)
gives the exact features, penalty, clocks and failure rules. The two
orientations in training had 54 quicker and 25 slower openings with the
nose down, 8 quicker and 5 slower with the nose up. The added slope was
+0.04654 m per training SD.

## Every later forecast

Entries are metres. Negative values mean a rise. The first column is the
line in S01, counting the header. The largest miss was on 091a. The nose
pointed down by 12.7° but the preceding rise was just 1 cm over two
seconds. After a quicker opening, allowing for tilt moved the forecast
even farther from the 1.55 m rise.

| Line | Tag | Gap contrast | Actual | Base | Add interaction |
|---:|---|---:|---:|---:|---:|
| 2693 | 091a | +.0325 | −1.553 | −.693 | −.665 |
| 3046 | 100b | +.2399 | −.054 | −.239 | −.214 |
| 3053 | 100b | +.2976 | −.352 | −.220 | −.195 |
| 3055 | 100b | +.2279 | −.551 | −.146 | −.121 |
| 3808 | 134a | −.0041 | −.530 | −.333 | −.334 |

Average squared errors first within each date, then equally over dates
with scores. The update helped **two cases and one date**. It missed
the required 2% improvement and the minimum ten cases per orientation.

| Date | Cases | Base | Add interaction | Gain if date omitted |
|---|---:|---:|---:|---:|
| 2015-04-01 | 1 | .740414 | .789781 | −.002972 |
| 2015-04-10 | 3 | .072091 | .078546 | −.024428 |
| 2016-05-13 | 1 | .039116 | .038605 | −.027911 |
| Equal dates | 5 | .283874 | .302311 | |

Predicting zero cost .945988 m² and repeating the prior five-second
change cost .588412. Gain was −.018437 m² (95% percentile interval
−.040069 to −.000998 over the 27 ordered date resamples). Three dates
give very coarse uncertainty. Only the three cases in sw100b002 could
exchange cues. Of 999 within-excerpt rotations including identity, 668
did at least as well (95th percentile −.018216 m²). There are only
three distinct rotations.

## Challenges

Rebuild the sample and refit for each planned check. The pre-cue
comparison uses a future acoustic label as a diagnostic only. All
sensor offsets are illustrative, with unknown filtering delay and drift.

| Check | Train | Test | Test dates | Base | Add interaction |
|---|---:|---:|---:|---:|---:|
| Motion 10 s earlier | 93 | 6 | 4 | 4.362061 | 4.364850 |
| Motion 0.5 s earlier | 86 | 6 | 3 | .684283 | .693198 |
| Motion 0.5 s later | 96 | 6 | 3 | .164647 | .174067 |
| At least 5° and 5 cm | 54 | 2 | 1 | .041394 | .137255 |
| Space decisions by 6 s | 64 | 4 | 3 | .285764 | .321813 |

The loss was smaller before the cue. Moving the clock earlier by 0.5 s
added line 3816, later added 3011. Neither change reversed a retained
orientation. Two additional checks after the first tally also failed.
Only line 3055 had already moved toward the nose by issue. On the other
four, still in conflict, frozen fits scored .268463 and .284500. Omitting
061b, which contributed 59/92 training cases and 11/13 nose-up cases,
gave .276993 and .291159.

## Coverage and assignment

These are [previously studied dates](../../experiments/README.md#which-recordings-count)
shared with [#1741](../current/count-repeat-transfer.md). Use one tag per
date, no 133 clock correction and no alternate annotations. Earlier and
later recordings are disjoint by date. Animals and social units can recur.
The ledger distinguishes original collection, annotation and sensor release.

| Panel | Dates | REC | Series | Clicks | Outside starts | <3 by issue | Gap <10 ms | Competing marks | History or stop | No conflict | Scored |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Earlier | 7 | 103 | 2491 | 13973 | 1525 | 514 | 3 | 488 | 8 | 420 | 92 |
| Later | 5 | 28 | 423 | 2507 | 273 | 60 | 0 | 91 | 0 | 117 | 5 |

Exclusions run left to right. There was no missing follow-up after
eligibility in either cue class. Earlier tags 106a, 114b, 119a, 061b,
078a, 085a and 090a supplied 0, 0, 2, 59, 11, 18 and 2 decisions.
Later 097a and 115b supplied none. The replay lists per-tag spans and
stops, including conservative release exclusions. Hiding later marks
left the prefix decisions unchanged.

The outside labels are provisional. No full train on 091b or 100a
matched any of the four scored openings on their companion tags by
equal count and all gaps within 2 ms. There was no second S01 view of
134a. No prior wearer credit entering a scored history matched a sibling
wearer credit under that screen. Removing such credits changed nothing.
The screen uses complete series only after scoring. It cannot verify
who produced a sound or exclude echoes, masking or timing errors.
An unmarked interval does not establish silence. The marks are on the
recording clock. No path delay to the ear, hearing or reaction is assumed.

Codex implemented the plan and an independent implementation rebuilt
the histories by searching native sample times and solving an augmented
least-squares system. It reproduced every later line and both forecasts
to ten decimal places. This checks arithmetic on the same recordings.

A future test needs synchronized independently assigned sources, both
orientations across several encounters and a deadline checked for coverage
before reserving outcomes. That would separate ordinary surfacing from
a response that changes direction with posture.

## What if we decide exactly on click three?

**Eight of the 17 missed cases returned. The interaction still hurt.**
On the previously used recordings, the two fits made 19 forecasts.
Giving acceleration a different effect for nose up and nose down
increased mean squared error by **4.08%**, from .188014 to .195694 m².
On the two additional dates, **none of 108 outside starts qualified**.
The new rule failed on reused data. Its transfer to an independently
labelled encounter is unscored.

[Follow-up plan before new scores](https://github.com/sotnik000/whales2human/blob/f7dc30236db912f5c2e69e5c7bee5aa2114da832/experiments/tilt-or-travel/third-plan.md)
· [Additional checks after scoring](../../experiments/tilt-or-travel/third-plan.md#additional-checks-after-the-primary-score)
· [Commands](../../experiments/README.md#at-click-three)

### Two more dates, no eligible conflicts

Apply the frozen models to dates outside the original 12. Assayag et al.'s
[S19A](../../SOURCES.md#s19a-retagged-deployment) Focal and Whale fields
agree on all 186 rows of 103a and 133a. Use local outside roles and the
native [S06](../../SOURCES.md#s06-depth-and-posture) 10 Hz clock.
The 133a [clock comparison](jocasta.md) supports S19A times as supplied.
Using the S01 time instead would move every start by 7,446.3355 seconds.
Both deployments have a depth reading over 20 m after the last series.
This supports continuing attachment without proving it. These dates have
appeared in [other work](../current/count-repeat-transfer.md). They are
separate recordings from the original test, drawn from the same collection.

| 2016 date | Tag | REC | Series / clicks | Outside | Competing mark | No prior conflict among remaining | Scored |
|---|---|---:|---:|---:|---:|---:|---:|
| Apr 12 | 103a | 14 | 134 / 659 | 87 | 28 | 59 | 0 |
| May 12 | 133a | 8 | 52 / 266 | 21 | 13 | 8 | 0 |

After scoring we also let in all 41 competing prefixes. **Even then,
no outside start had the required pitch and pressure disagreement.**
With movement sampled 0.5 s earlier, line 3699 on 133a alone qualified
(3.01687 to 3.03224 m²). Sampling 0.5 s later left none. We kept the
recorded clock. A missing opportunity says nothing about a response.

### What the third mark changed

The decision, competition check, last movement sample and five-second
target now follow the third recorded mark, however long it takes. Tilt
and prior travel must still oppose each other before mark one. Both
models know how long we waited and how the wearer moved by mark three.
Refit both on the same seven earlier dates. The interaction slope was
+.04511 m per training SD. Exposure to the fixed-clock results makes
the reanalysis exploratory.

| S01 panel | Outside | <3 marks | Tiny gap | Competing mark | History or stop | No conflict | Scored |
|---|---:|---:|---:|---:|---:|---:|---:|
| Earlier | 1525 | 7 | 3 | 666 | 23 | 650 | 176 |
| Later | 273 | 0 | 0 | 88 | 0 | 166 | 19 |

No missing outcomes after eligibility in any panel. The same five
original later decisions remain. On just those lines, error at click
three rose from .499935 to .507458 m². Comparing .188014 directly to
the old .283874 as a timing benefit would change the sample, training
and target together. The checked scripts reproduce both clocks.

Of the original 17 nose-up conflicts, lines 3073–3080 and 3084 had
a competing mark by click three. The other eight all had a shorter
second gap, in one REC on 100b. Six ended shallower. In two, the rise
was already underway at issue. Both models predicted a rise in all
eight. The interaction helped only two, raising error from .015270 to
.017542 m². At line 3065 the nose pointed up, but the tag went 9.2 cm
deeper. The update predicted a 20.5 cm rise instead of 19.4 cm.
Across 11 nose-down cases, error rose from .192842 to .200203 m².

| Later tag | Cases | Base | Add interaction | Cases helped | Gain omitting date |
|---|---:|---:|---:|---:|---:|
| 091a | 4 | .414904 | .436765 | 1 | −.000590 |
| 100b | 14 | .026133 | .027686 | 5 | −.010744 |
| 134a | 1 | .123006 | .122632 | 1 | −.011707 |

097a and 115b again had no decisions. Zero and persistence scored
.426202 and .319035 m². The gain was −.007680 m², with a descriptive
95% interval of −.017461 to −.000044 across 27 ordered date resamples.
Only three dates contributed. The required 2% gain, majority of dates,
minimum ten cases per orientation and gains in both orientations failed.

### Attempts to break the link

* Of 999 rotations within recording, 796 matched or beat the gain.
  Eighteen cases could move. The 95th percentile was +.025540 m².
  Swapping the two gaps while preserving their sum gave a larger gain
  (+.001096 m²), though both swapped forecasts were worse in absolute terms.
* Shifting motion ten seconds earlier gave a 2.64% improvement with
  the opposite slope (8.20318 to 7.98660 m² on 20 cases). Simply
  repeating prior travel scored .16602. That check uses future sounds
  to probe timing and cannot be used as a live forecast.
* Among 11 cases still in conflict at issue, error rose from .147031
  to .149813. Rebuilding at −0.5 and +0.5 s gave losses of 2.40%
  (21 cases) and 3.74% (25). Requiring 5° and 5 cm lost 17.01%
  (4 cases). Spacing decisions by 6 s lost 1.47% (13). Leaving out
  061b, the largest training date with 80 cases, lost 2.13%.
* The other tag on May 12, 133b, has **no Focal values** in S19A.
  Treat all starts as anonymous marks on this one 12.5 Hz view.
  Among 157 series (14 REC, 910 clicks), 56 had competing marks, 85
  lacked conflict and 16 qualified. Error rose from .285691 to .311120
  m², eight cases helped and eight hurt. The −0.5 s check improved
  by 0.69% on nine cases. This cannot identify a listener. Rechecking
  the [nine paired timing matches](jocasta.md) after scoring gave
  offsets of 109.2366–109.3769 s. **None** of the 16 scored cases
  matched. Full trains serve only this retrospective check.

The second implementation reproduced the 19 labelled predictions and
both empty dates. S19A and S01 line numbers are local to each CSV.
The next useful recordings would contain both shortening and lengthening
openings in each orientation, with independent caller assignments and
enough pre-onset disagreement on several dates. Inspect eligibility
before looking at the later movement.

### Did the nine paired series fail because of competing marks?

**No. The tag was already rising before every series.** In two bouts
on 12 May, the 133b nose was up by 17.6°–69.9° at onset. Depth had
already decreased by 1.34–2.44 m over two seconds. It decreased by
another 0.77–1.47 m by the third mark. A forecast starting there cannot
explain the start of those rises. No competing mark blocked any prefix.
Moving sensor time half a second either way produced zero conflicts again.

[Audit plan after learning there was no overlap](https://github.com/sotnik000/whales2human/blob/e17fe07fb55b9de31e23fc8cc1b2d8c3b149b6d3/experiments/tilt-or-travel/third-plan.md#paired-timing-audit-after-finding-zero-overlap).
Use the same [S19A](../../SOURCES.md#s19a-retagged-deployment) full
matches. Read [S06](../../SOURCES.md#s06-depth-and-posture) on 133b
alone, with no transfer of timestamps between devices. The two columns
of rises below are positive metres upward. At onset the trailing median
uses six ticks. At click three it uses six or seven, none shared.

| 133a line | 133b line | Opening candidates on a / b | Rise before onset | Rise to mark three |
|---:|---:|---:|---:|---:|
| 3688 | 3750 | 1 / 1 | 2.43 | 1.39 |
| 3689 | 3751 | 2 / 2 | 2.44 | 1.16 |
| 3690 | 3752 | 1 / 1 | 2.44 | 1.16 |
| 3691 | 3886 | 3 / 4 | 1.34 | 0.77 |
| 3692 | 3887 | 1 / 1 | 1.65 | 0.89 |
| 3694 | 3889 | 1 / 1 | 2.08 | 1.23 |
| 3695 | 3890 | 2 / 3 | 2.25 | 1.47 |
| 3696 | 3891 | 2 / 2 | 2.33 | 1.32 |
| 3697 | 3892 | 2 / 2 | 2.44 | 1.32 |

Both devices agree on the sign of the gap contrast in all nine pairs.
Only 3752 slowed. Using the first two gaps alone (2 ms tolerance each,
any length and role across the other file), only **4/9** matches were
unique in both directions. This tests the information in the opening,
without a clock model. The nine full matches require later clicks.
Neither matching procedure establishes who emitted the series. These
are correlated samples from one date. A separate recount from the
original tables and native ticks agreed. This audit added no forecasts.

The [remaining rise time test](rise-duration.md) excludes this entire date.
It asks how much longer an ascent lasts when we already know it is underway.
