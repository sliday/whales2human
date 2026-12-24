# T-426 · Does another whale's coda delay the listener's next tail stroke?

**Inconclusive.** When another whale's coda ended at the tag of a whale
swimming steadily at depth, the listener's next tail stroke was late by
more than half a cycle in **15 of 95 cue cases** (coda ends, not
animals: 54 of the 95 cases and 12 of the 15 delays come from one tag
wearer, `sw061b`; the 95 cases come from 23 dives and the 15 delays from
9 dives). At comparable moments with
no annotated coda it was late in **825 of 12,890** (6.4%). One recording
date carries the difference. Without it, codas were followed by a late
stroke in **3 of 41** cases (7.3%) against 6.4%. Dropping that date and
refitting made the forecast slightly worse. The permutation gate now
passes (p 0.013), but two other gates still fail, so the verdict does not
change. *Earlier version* (zero-interval rule, see the
[correction](#correction-coda-end-unknown-only-above-40-clicks)): 14 of 91,
51 and 11 on `sw061b`, 3 of 40 without it, p 0.053. The excess is
concentrated in one tag and one dive: 12 of the 15 delays are on
`sw061b`, 6 of them in a single dive. Post hoc, it is not confined to
ascents. It appears in descending, level and rising listeners and at
every depth band ([diagnostics](#post-hoc-diagnostics-after-the-second-review)).
So the main rival is that one whale in one dive and social context
behaved differently, not an ascent glide. *Earlier wording*: "The pattern
fits a pause in swimming while listening. It fits shared ascent
behaviour on one whale equally well."

[Plan before scoring](../../experiments/stroke-pause-plan.md) ·
[Code](../../experiments/stroke_pause.py) ·
[Independent check](../../experiments/stroke_pause_check.py) ·
[Replay](../../experiments/README.md#stroke-pause-after-a-coda) ·
[#426](https://github.com/DenisSergeevitch/whales2human/pull/426) · @Takexito
with Claude Opus 5.5 (Claude Code)

## The prediction

A swimming sperm whale beats its tail at a steady rate. We accepted
rhythms of 3–10 s per stroke. Each stroke tilts the body slightly,
so the stroke rhythm shows up as a small oscillation in the
[S06](../../SOURCES.md#s06-depth-and-posture) pitch record. The tag also
records the codas the wearer hears. A whale that pauses to listen should
skip or delay its next stroke right after a coda. This test looks at a
single stroke, measured against the listener's own ongoing rhythm.
Earlier stroking tests ([#171](https://github.com/DenisSergeevitch/whales2human/pull/171),
[#106](https://github.com/DenisSergeevitch/whales2human/pull/106))
counted strokes over 30 s, mostly near the surface. A brief pause can
leave such a count unchanged. A pause also need not produce the jerk tested in
[#286](https://github.com/DenisSergeevitch/whales2human/pull/286).

- **Cue.** The end of a coda that [S19A](../../SOURCES.md#s19a-retagged-deployment)
  marks as not from the wearer (`Focal` = 0), on the wearer's own tag.
- **Listener state.** At least 20 m deep, four or more stroke marks in the
  previous 30 s with median period 3–10 s, variation (CV) at most 0.25 and
  amplitude at least 1°, and the latest stroke no more than 1.5 cycles
  old. The wearer was not itself calling.
- **Forecast.** From the last stroke and the median period, project the
  next stroke after the cue (F). **Delayed** means no stroke by F + half a
  period. An early stroke counts as not delayed.
- **Comparison.** Moments on a 10 s grid on the same tags that meet the
  same state rules, with no annotated coda in progress and none ended in
  the last 10 s. These are "no annotated coda" moments, not silence.
- **Baseline forecast.** Depth, depth rate, mean pitch, period, CV,
  amplitude, phase in the cycle and annotated codas in the last 30 s. A
  ridge logistic model is fitted on the other development dates and
  scored on the held-out date. The cue model adds "a coda just ended".
- **Rival.** Dive phase. Whales call in particular parts of a dive, and
  they also stop stroking (glide) in particular parts of a dive.

Every feature uses only sensor samples at or before the cue
(`floor(t × fs)`) and only codas that had finished. The stroke filter is
causal (it runs forward only). A built-in test overwrites every sample
after the moment and adds a later coda, then checks that no feature or
eligibility decision changes. It covers cues and controls on 133 moments.

## What happened

Development dates (dates from the S01 `Date` column of each tag's codas):

| Date | Tags | Cues delayed | Controls delayed | Brier gain from the cue | Excess delays at cues |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a, 106b | 0/5 | 96/1905 | −0.000026465 | −0.058 |
| 2014-04-24 | 114b | 0/9 | 78/1239 | −0.000209473 | −0.156 |
| 2014-04-29 | 119a, 119b | 1/4 | 176/2898 | +0.000003340 | +0.189 |
| 2015-03-02 | 061b | **12/54** | 59/858 | **+0.000686612** | **+0.178** |
| 2015-03-19 | 078a, 078b, 078c | 0/0 | 242/2774 | (no cue) | — |
| 2015-03-26 | 085a | 0/4 | 43/793 | −0.000142307 | −0.043 |
| 2015-03-31 | 090a, 090b | 2/19 | 131/2423 | +0.000100630 | −0.018 |
| **All** | 12 tags | **15/95** | **825/12,890** | **+0.0000687230** (3/6 positive) | |

"Excess delays" is the held-out cues' observed delay rate minus the
baseline forecast for them. The coda end follows the plan: it is unknown
only for codas of more than 40 clicks.

| Verdict gate (predicted direction: more delays after codas) | Plan rule | *Earlier version* (zero-interval rule, post hoc) | Passed (plan rule) |
| --- | --- | --- | --- |
| Mean held-out Brier gain > 0 | +0.0000687 | +0.0000367 | yes |
| Gain > 0 on a majority of dates | 3 of 6 | 3 of 6 | **no** |
| Cue coefficient > 0 in every fold | 6 of 6 | 6 of 6 | yes |
| Tag-stratified risk difference > 0 | +0.093 (date bootstrap 95% −0.032 to +0.141) | +0.089 (−0.032 to +0.138) | yes |
| Permutation p ≤ 0.05 (cue labels shuffled within tag, 1000 refits, same seed) | **0.013** | 0.053 | **yes** (earlier version no) |
| Drop 2015-03-02 from training and testing, refit: gain > 0 | −0.0000248, coefficient negative on 2015-03-31 | −0.0000248, same | **no** |

The verdict stays **inconclusive** under both rules. The plan rule passes
one more gate (permutation), but the majority-of-dates gate and the
dominant-date refit still fail.

Each gate checks the predicted direction. A synthetic set in which codas
make strokes earlier is classified "fails". A synthetic set in which
they make strokes later is classified "supported".

**Later dates** (already spent, scored once with the development fit,
not part of the verdict): 4 of 49 cues delayed, mean gain +0.000362,
positive on 1 of 7 dates, risk difference +0.001. The only positive date
is 2016-04-24 (`sw115b`): 3/7 cues delayed against 15/128 controls. Its
tag has only 128 eligible control moments. 2016-04-12 (`sw103a`) had 1
delay in 16 cues against 79/1,091 controls (gain −0.000535). The other
five later dates had 0 delays in 26 cues. *Earlier version*
(zero-interval rule): 4 of 47, mean gain +0.000349, risk difference
+0.004, `sw103a` gain −0.000459, 0 delays in 24 cues on the other five
dates. *Earlier version* (also without `sw103a`): mean gain +0.000484,
positive on 1 of 6 dates, risk difference +0.011. See
[adding sw103a](#correction-adding-sw103a-to-the-later-dates).

### Counterexamples and the dominant date

On `sw061b` (2015-03-02) the 54 retained cues fall into 11 calling
episodes (separated by more than 600 s). Six of its 12 delays come from
one episode of 15 cues (13 in the earlier version) between 15,517 and
16,220 s on the tag clock
(S19A file lines 524–762). Five of these six (lines 695, 701, 708, 741
and 762) came while the listener rose from about 170 m to 24 m with its
head up, and its stroke period lengthened to between 5.5 and 8.5 s.
**Flagged case: line 741.** Its pause began before the coda ended. The
stroke forecast at 16,151.30 s was already missing when the coda ended
at 16,152.42 s (phase 1.20 cycles), and the delayed control at 16,150 s
shares the same missing stroke. The coda began at 16,151.14 s, only
0.16 s before that stroke was due, so this delay is not a response to
the coda's end and at most marginally to its start. It remains a delayed
case under the plan rule. The
sixth (line 550) came at 90 m while it descended slowly. A rising whale
may stop stroking and glide near the surface. A coda and an ascent glide
would then coincide without one causing the other. The model's
depth-rate and pitch terms did not absorb this. Post hoc, split by
vertical direction (development): rising (faster than 0.3 m/s) 9/48
delayed versus 7.4% of rising controls, level 2/13 versus 6.5%,
descending 4/34 versus 5.6% (earlier version 8/47, 2/12, 4/32). The
added delay (S19A line 156, 6,945.94 s) came at 642 m while the listener
rose at 1.37 m/s, so it also falls in the rising group.
Stratified by tag, the excess is positive in all three directions,
largest in rising listeners but not confined to them (see the
[diagnostics](#post-hoc-diagnostics-after-the-second-review)). An ascent
glide therefore cannot explain the descending and level delays. *Earlier
wording* of this paragraph presented ascent as an equally good
explanation.

Cases that went against the prediction include all nine cues on
2014-04-24 (`sw114b`) and all twelve on 2015-04-10 (`sw100a`, `sw100b`).
None of these was followed by a delayed stroke.

### Secondary checks (not part of the verdict)

- **Before the coda.** For 60 development cues (59 in the earlier
  version) we measured the same
  listener again, starting 1.5 cycles + 0.1 s before the coda's first
  click, with the cycle measured at that earlier moment from its own past
  ([corrected after review](#correction-placebo-timing-from-the-placebo-moment)).
  That second check ends before the coda begins. Delays occurred at
  8 cues only, before the coda only at 3, both at 0 (the same under the
  zero-interval rule). This is consistent
  with a coda-locked effect. It is too small to separate one from an
  ascent that began between the two moments. *Earlier version* (cycle
  measured at the coda's end): also 59 pairs, 8 cue-only, 3 before-only,
  0 both, but 4 of the 59 pairs were different cues.
- **Timing residual.** On average, the next stroke came 0.091 cycles later
  than forecast after cues (median 0.030; earlier version 0.092, median
  0.042) and 0.005 cycles later at controls (median −0.013). Residuals are capped at −0.5 and +2 cycles.
- **Coverage.** Controls restricted to the annotated span of each
  recording segment (247 controls): risk difference +0.153 (earlier
  version +0.147), but the Brier gain fell to −0.0050 (−0.0051). With so few controls the model is unstable.
  This check uses later marks to define the span and serves only as a
  coverage sensitivity check.

## Counts and exclusions

Cue candidates (plan rule): 2,510 (2,353 non-wearer rows plus all 157
rows of `sw133b`, which has no `Focal` value) = **144 retained** + 157 no
wearer label + 2 sensor gap + 1,103 shallow + 168 no rhythm + 512
irregular rhythm + 52 weak rhythm + 21 rhythm already interrupted + 67
wearer calling + 88 duplicate in history + 10 duplicate in target + 186
spacing (another retained cue within 10 s). No cue has more than 40
clicks, and no cue abstained for an unknown end. Control candidates:
72,307 grid moments = **21,103 retained** + 78 sensor gap + 31,564
shallow + 2,099 no rhythm + 15,709 irregular + 943 weak + 415 already
interrupted + 29 wearer calling + 325 coda nearby + 24 duplicate in
history + 18 duplicate in target. The 7 development dates hold 95 cues
and 12,890 controls; all other retained rows (49 cues) are on later
dates. 21,247 cases in all.

*Earlier version* (zero-interval rule, now the post hoc sensitivity):
**138 retained** + 157 no wearer label + 12 cue end unknown + 2 sensor
gap + 1,095 shallow + 168 no rhythm + 510 irregular rhythm + 52 weak
rhythm + 21 rhythm already interrupted + 67 wearer calling + 13 another
coda's end unknown + 88 duplicate in history + 10 duplicate in target +
177 spacing; controls as above except 324 coda nearby + 1 coda end
unknown. The page labelled the 12 cue exclusions "more than 40 clicks".
That label was wrong: all 12 are non-wearer codas of 5 to 25 clicks with
a zero interval. The only S19A row with more than 40 clicks is the
wearer's 54-click coda on `sw061b` (line 396). An earlier version of the
first sentence also gave 122 retained, the count before `sw103a` was
added; the counts sum to 2,510 only with 138.

*Earlier version* (before `sw103a` was added): 122 retained cues, with
87 no sensor file (`sw103a`), 1,090 shallow, 165 no rhythm, 477
irregular, 50 weak, 20 already interrupted, 59 wearer calling and 158
spacing; 67,837 control moments = 20,012 retained + 75 sensor gap +
28,867 shallow + 2,027 no rhythm + 15,177 irregular + 920 weak + 389
already interrupted + 28 wearer calling + 299 coda nearby + the same
remaining counts.

**Cross-view duplicates.** 457 rows are flagged: a wearer coda that
appears on another tag of the same date, with the same click count and
every gap within 2 ms. Both views are flagged. Duplicates removed 98 cue
cases (88 in history, including flagged cues, and 10 in the target
window) and 42 control moments (24 and 18). The target-window block is
the only rule that looks past the prediction moment, and it is counted
separately.

## Post hoc diagnostics after the second review

A second review of [#426](https://github.com/DenisSergeevitch/whales2human/pull/426)
by @siriusfreak (independent code, earlier zero-interval rule) argued that
the excess reflects concentration in one tag and one dive rather than
ascent. We checked each claim with our own code under the plan rule
(`--diagnostics` in both scripts; the checker repeats every line except
the random dive bootstrap). These checks were chosen after seeing the
outcomes. They are **post hoc**, descriptive and outside the verdict.

**Direction and depth.** MH risk difference by tag, development:

| Group (at t0) | Cues delayed | Controls delayed | MH RD |
| --- | ---: | ---: | ---: |
| Descending (depth rate > 0.3 m/s) | 4/34 | 310/5,557 (5.6%) | +0.060 |
| Level | 2/13 | 196/3,024 (6.5%) | +0.086 |
| Ascending (< −0.3 m/s) | 9/48 | 319/4,309 (7.4%) | +0.115 |
| 20–100 m | 6/52 | 38/583 (6.5%) | +0.039 |
| 100–300 m | 8/40 | 64/1,182 (5.4%) | +0.144 |
| ≥ 300 m | 1/3 | 723/11,125 (6.5%) | +0.268 |

Matching each cue to controls on the same tag, in the same direction and
within 25 m of depth: 88 cues have a match (7 do not); 14 were delayed
against 10.79 expected. `sw061b` alone gives 11 against 4.95. Without
`sw061b` the other 38 matched cues give 3 against 5.84, fewer than
expected. Stratified by tag × direction × 25 m bin: 13 against 9.92 on
82 cues, MH +0.087. Our matched expectation is larger than the
reviewer's (12 against 5.24 under the earlier rule), because many
matched control sets are small and some contain delayed rising
controls. Both counts agree on the point that matters: the excess
survives matching on direction and depth, and it sits on `sw061b`.

**Units: tags, episodes and dives.** A dive here is a run of samples at
10 m or deeper (5 m and 20 m give the same counts); an episode is a run
of cues on one tag with gaps of at most 600 s. The 95 development cue
cases come from 9 tags, 26 episodes (31 with 120 s gaps) and 23 dives.
The 15 delays come from 3 tags, 9 episodes and 9 dives. One `sw061b`
dive (cues at 15,517–16,220 s) holds 15 cues and 6 delays; no other dive holds
more than 2. Without `sw061b`: 41 cue cases, 15 episodes, 15 dives, and
3 delays in 3 dives.

**Dive bootstrap.** Resampling the 100 development dives that hold a
retained case (cues or controls; 2000 draws, seed 20261221) and
recomputing the tag-stratified risk difference gives +0.093, 95% +0.008
to +0.173. Without `sw061b` it gives +0.017, 95% −0.060 to +0.113 (91
dives). The reviewer reported −0.006 to +0.188 under the earlier rule
with their own dive definition. This interval treats dives as
independent although the dives of one tag share one whale and one day.
The plan's declared uncertainty is the date bootstrap (−0.032 to
+0.141), and the verdict comes from the frozen gates. Neither interval
changes the verdict.

**Other whales' codas against the wearer's own codas.** If the delay is
a response to hearing another whale, the wearer's own coda ends, scored
with the same rules (the wearer-calling rule ignores the scored coda
itself), should show less of it. All development tags: other-whale cue
ends 15/95 delayed, own coda ends 5/81. Without `sw061b`: 3/41 against
1/38. Without `sw061b` and only in dives that hold both kinds: 0/18
against 0/27 (the reviewer reported 0/18 against 0/32; our own-coda
count differs, likely through eligibility details). Outside `sw061b`
there are too few delays of either kind to show that the effect is
specific to other whales' codas.

**The dominant dive has one control, and it is not clean.** During a
calling episode almost every grid moment is within 10 s of a coda, so
the `sw061b` dive that holds 15 cues and 6 delays has a single retained
control, at 16,150 s. It was delayed, and coda line 741 started at
16,151.14 s, inside its outcome window (forecast stroke 16,151.30 s,
deadline 16,154.05 s). The plan screens the look-ahead window only for
cross-view duplicates, so this control is retained under the plan, but
it is not a no-coda baseline. Across development, 18 of 12,890 controls
(2 delayed) have an annotated coda starting in (t, F + P/2]. Dropping
them (post hoc) gives MH +0.093 (plan +0.093), mean gain +0.000119
(+0.0000687), 3/6 dates positive, and a dominant-date refit of
−0.0000311 with all fold coefficients positive. The majority-of-dates and
dominant-date gates still fail.

**Delays that began before the coda ended.** Of the 15 delayed cues,
only line 741 lies inside the outcome window of a delayed control
([flagged above](#counterexamples-and-the-dominant-date)); it is also the
only delayed cue with a phase above one cycle at t0. Without it the
development count would be 14/95; we do not drop it, because the plan
has no such rule.

**Pause or faint stroke?** We band-passed the whale-frame z acceleration
(`Aw`, third column) with the same causal 0.10–0.35 Hz filter and looked
for an upward zero crossing in each cue's outcome window. Delayed cues
had one in 6 of 15 cases, non-delayed cues in 70 of 80. So in about
three of five delayed cases the accelerometer also shows no stroke-band
crossing, but in 6 of 15 it does, which may be a stroke too faint to
move pitch across zero. This crossing is not a validated stroke detector
(the reviewer reported 7/14 and 69/77 under the earlier rule). Proper
accelerometer stroke detection remains the next step.

## What this cannot show

- **Clock alignment.** Sound times (S19A `TsTo`) and sensor samples were
  aligned by tag-file seconds, as in earlier studies. We could not check
  that alignment to a fraction of a stroke. An offset of a few seconds
  would blur a real effect toward zero.
- **Unannotated sound.** A control moment can contain unannotated codas
  or another whale's echolocation. Missing annotation is not silence.
- **What a stroke mark is.** A mark is an upward zero crossing of
  band-passed pitch (0.10–0.35 Hz). It was not validated against
  accelerometer stroke detection. Turns and posture changes can create or
  hide marks. Post hoc, 6 of the 15 delayed cues still show a stroke-band
  crossing in the z acceleration during the outcome window
  ([diagnostics](#post-hoc-diagnostics-after-the-second-review)), so some
  "delays" may be faint strokes rather than pauses.
- **Independence.** The unit counted is a cue case (one retained coda
  end), not a listener. The 95 development cue cases come from 9 tag
  deployments on 6 dates: `sw061b` 54, `sw090b` 10, `sw090a` 9, `sw114b` 9,
  `sw085a` 4, `sw106a` 3, `sw119b` 3, `sw106b` 2, `sw119a` 1 (earlier
  version 91, with `sw061b` 51 and `sw119b` 2). In larger units
  (post hoc): 26 calling episodes and 23 dives; the 15 delays fall in 9
  episodes and 9 dives, 6 of them in one `sw061b` dive
  ([units](#post-hoc-diagnostics-after-the-second-review)). We did not
  establish how many distinct animals wore these tags. Cues within one episode share a dive and a social
  context. The date bootstrap and leave-one-date-out scoring treat dates
  as units, but 6 of 6 scored development dates are few. *Earlier
  wording* in the [review record](../../DISCOVERY_REVIEWS.md) said "14/91
  listeners". It was corrected after the automated review of
  [#426](https://github.com/DenisSergeevitch/whales2human/pull/426).

## Independent check

[`stroke_pause_check.py`](../../experiments/stroke_pause_check.py) was
written from the plan without importing the scorer. It has its own CSV
reader, its own direct-form filter loop with the same Butterworth
coefficients, its own crossing search and medians, and a plain-Python
Newton solver for the same penalized logistic loss. It rebuilt all
21,247 cases with identical labels under the plan rule, and the 21,241
cases of the zero-interval sensitivity (20,134 before `sw103a` was added).
Features agree to 1e-9, the last printed digit. Every fold
gain, the dominant-date refit, the later-date scores and both risk
differences agree to nine printed decimals. It does not repeat the
random bootstrap and permutation.

The check exposed a bug, fixed before this report. At 44 control moments
the projected stroke fell exactly on the grid time. The scorer's
floating-point floor placed the forecast at the moment instead of strictly
after it, as the plan requires, and 8 labels differed. Both programs now
use exact fractions for the period, forecast and outcome edge. The
verdict did not change. The mean gain moved from +0.0000366 to +0.0000367
and the permutation p from 0.052 to 0.053.

## Correction: coda end unknown only above 40 clicks

The automated review of [#426](https://github.com/DenisSergeevitch/whales2human/pull/426)
found that both scripts treated every coda with a zero inter-click interval
as having an unknown end. The [plan](../../experiments/stroke-pause-plan.md)
(eligibility step 8) declares an end unknown only for codas of more than
40 clicks, and defines the end as `TsTo + sum(ICI1..ICI(n-1))`. The
zero-interval rule was never declared. It was a deviation from the plan.
The plan is unchanged; this section records the deviation and its fix.

- **Primary now follows the plan.** Both scripts compute the end as the
  plan says and abstain only above 40 clicks. The zero-interval rule stays
  as a labelled **post hoc** sensitivity (`--zero-ici-unknown`), and it
  reproduces every earlier number exactly. We chose the primary rule from
  the plan's wording, not from its result.
- **Why the zero-interval rule was there, and why it stays as a
  sensitivity.** S19A has 14 rows whose end could be in doubt: the
  wearer's 54-click coda on `sw061b` (line 396) and 13 rows of 5 to 25
  clicks with at least one zero interval (12 non-wearer, 1 wearer). A zero
  interval is not a real gap between two clicks. Post hoc, we compared
  each row's summed intervals with its S19A `Duration`. They agree within
  1 ms on every one of the 3,919 rows without a zero interval, but differ
  by more than 1 ms on 10 of the 13 zero-interval rows, by up to 0.86 s
  (line 156). For those rows the plan-literal end may come before the last
  click. This check was made after the review and is descriptive only.
- **Recount (both scripts agree; 21,247 cases, labels identical).** The 12
  earlier "cue end unknown" codas and the 13 cue and 1 control abstentions
  for another coda's unknown end are now evaluated. 144 cues retained
  (earlier version 138). Development 95 cue cases (91), 6 added and none
  removed: `sw061b` lines 156, 563 and 571, `sw119b` line 3646; on later
  dates `sw097a` lines 2860 and 2863. One of them was delayed: line 156 on
  `sw061b`, itself a zero-interval row whose summed intervals (0.19 s) are
  0.86 s short of its `Duration` (1.05 s). That delay came at 642 m during
  an ascent. No label of a shared case changed.
- **Development 15/95** (`sw061b` 12/54) against 825/12,890 controls;
  earlier version 14/91 (11/51). Mean gain +0.0000687 (+0.0000367), 3/6
  dates positive (3/6), cue coefficient positive in 6/6 folds, MH +0.093
  (+0.089). Permutation p **0.013** (0.053), same seed and 1,000 refits.
  Dropping 2015-03-02 and refitting gives −0.0000248 with a negative
  coefficient on 2015-03-31 (unchanged). **Later dates 4/49** (4/47),
  mean gain +0.000362 (+0.000349), MH +0.001 (+0.004).
- **Verdict unchanged: inconclusive.** Under the plan rule the
  permutation gate passes, which it did not before. The
  majority-of-dates gate (3 of 6) and the dominant-date refit still fail.
  The plan requires every gate, so the result is not "supported". The
  only delay added comes from the dominant tag during an ascent, so it
  does not weaken the ascent-glide explanation. Without `sw061b` the
  development rate is 3/41 (7.3%) against 6.4% of controls.

## Correction: adding sw103a to the later dates

The plan excluded `sw103a` (2016-04-12) only because its sensor file was
not in our input set. In review, @vezmenov
([#426](https://github.com/DenisSergeevitch/whales2human/pull/426))
pointed out that [S06](../../SOURCES.md#s06-depth-and-posture) v2
`sw16_103aprh10.mat` is in the archive and matches the hash already
pinned in the main [manifest](../../experiments/inputs.sha256). We
verified the hash and added the file to
[stroke-pause.sha256](../../experiments/stroke-pause.sha256). No rule
changed. Adding the file is a deviation from the plan's input list. The
plan itself is unchanged. 2016-04-12 is a spent later date, so this
changes only the labelled secondary.

- **Recount (both scripts, independently).** 87 non-wearer candidates:
  16 retained, 33 irregular rhythm, 19 spacing, 8 wearer calling, 5
  shallow, 3 no rhythm, 2 weak rhythm, 1 rhythm already interrupted. 4,470
  grid moments, 1,091 retained. **1/16 cues delayed vs 79/1,091 controls
  (7.2%)**, held-out Brier gain −0.000459. This matches the reviewer's
  independent count.
- **The single delay** is S19A file line 3165 at 8,281.82 s on the tag
  clock, depth 325.6 m, descending 1.36 m/s, period 7.5 s, forecast
  deadline 8,287.45 s, next mark 8,289.4 s.
- **Descent breakdown (descriptive, post hoc).** Twelve of the 16 cues came
  while the listener was descending faster than 0.3 m/s. 1 of these 12 was
  delayed, against 40/389 (10.3%) descending controls on this tag. None
  were level (controls 11/297). 0 of 4 ascending cues were delayed
  (controls 28/405). This spent date gives the proposed descending-or-level
  restriction no support. It is not a test of that restriction. All later
  dates together: descending 4/41 cues vs 223/3,492 controls, ascending
  0/6 vs 242/2,852 (earlier version 3/29 vs 183/3,103 and 0/2 vs 214/2,447).
- **Primary verdict unchanged.** 2016-04-12 is not a development date.
  Every development count, fold gain, permutation p, placebo and
  annotated-span number is identical to the earlier run. The verdict stays
  **inconclusive**.

## Correction: placebo timing from the placebo moment

In review of [#426](https://github.com/DenisSergeevitch/whales2human/pull/426),
an automated reviewer noted that the pre-coda placebo time used the stroke
period P measured at the **coda's end**. The [plan](../../experiments/stroke-pause-plan.md)
says P is measured at the placebo moment t_p itself. The period at the coda's
end includes strokes made during and just before the coda, so the placebo
moment depended on later behaviour. The plan is unchanged; this section records
the deviation and its fix.

- **New rule (post hoc implementation of the plan's wording).** P at t
  depends only on k = floor(t × fs). Both scripts scan k forward from the
  earliest possible placebo sample (P = 10 s) and take the first t_p =
  coda start − 1.5 P(t_p) − 0.1 s whose own sample is k and whose P is
  3–10 s. P(t_p) uses marks at or before t_p only, and the choice of t_p
  uses no sample after t_p. With P read at t_p, the placebo outcome closes
  by coda start − 0.1 s, so the "window overlaps cue" exclusion can no
  longer occur. When no such t_p exists, the cue abstains as "no
  placebo-local timing". The old rule is kept as a labelled sensitivity.
- **Self-tests.** On a synthetic stroke train that slows just before a
  coda, the new rule places the placebo at 92.4 s and finds no delay,
  while the cue-end rule places it at 88.8 s and finds a delay. On real
  placebo moments, overwriting every sample after t_p does not move t_p
  or change any placebo feature.
- **Recount (both scripts agree).** All dates: 89 placebo moments scored
  (earlier version 89). Abstentions: 24 irregular rhythm (26), 15 no
  placebo-local timing (new reason), 5 wearer calling (6), 2 weak rhythm,
  1 rhythm already interrupted (0), 1 duplicate in history, 1 shallow,
  0 no rhythm (8), 0 window overlaps cue (5). 83 moments are scored under
  both rules; 17 have the same t_p, and 1 label changed (`sw103a`, S19A
  line 3159, a later date: delayed before the coda under the old rule, not
  delayed under the new one).
- **Development pairs.** 59 (earlier version 59): 55 shared, 4 entered
  (`sw061b` line 762, `sw085a` 1828, `sw090b` 2383, `sw114b` 3404) and 4
  left (`sw061b` 701 and 718, `sw106b` 3392, `sw114b` 3422). No shared
  pair changed its label. Delayed at the cue only 8, before the coda only
  3, both 0, neither 48. These are the same totals as before.
- **Verdict unchanged.** The placebo is a secondary check. No primary
  number changed, and the verdict stays **inconclusive**.
- *These counts use the earlier zero-interval rule.* Under the plan rule
  ([correction](#correction-coda-end-unknown-only-above-40-clicks)) 92
  placebo moments are scored, 60 development pairs: 8 cue-only, 3
  before-only, 0 both; 86 scored under both timing rules, 1 label changed
  (the same `sw103a` line 3159).

## Correction: a skipped permutation test no longer counts as p = 0

The automated review of [#426](https://github.com/DenisSergeevitch/whales2human/pull/426)
also found that `--perms 0` made the scorer report `permutation p: 0.0`
without running any permutation. That passed the p ≤ 0.05 gate. On this
data set other gates already failed, so the verdict was still
inconclusive. A case table that passed every other gate would have been
called supported without a null test. Now `--perms 0` leaves p unknown
and prints "not computed", and an unknown p cannot pass the gate.
Negative counts are rejected. The checker has the same rule. It does not
repeat the permutations, so its verdict is at most inconclusive unless the
scorer's p is passed with `--p`. New synthetic self-tests in both scripts
check this. A forward synthetic set that is supported with 200
permutations becomes inconclusive with none. The published run used 1000
permutations, so no number changed. p stays 0.053, and the verdict stays
**inconclusive**. (p 0.053 is the earlier zero-interval rule; under the
plan rule p is 0.013, see the
[correction](#correction-coda-end-unknown-only-above-40-clicks).)

## Later measurement checks

[Two sensors](../failed/second-sensor.md) checked magnetic crossings
under the earlier end rule. [Stroke replay](../failed/stroke-replay.md)
checked all 15 delays under the corrected rule. Seven had unstable
earlier amplitudes. Both oscillations weakened by more than half in
4/8 stable cases. The rejection of a majority is fragile. Excluding
already overdue line 741 post hoc gives 4/7. The stroke interpretation
remains open.

## Next test

Freeze the plan rule unchanged, for listeners in every direction, and
test it on new tags where each coda's caller and the tag clock are
verified against the sound file. Use dives as the unit of uncertainty
beside cue cases, and validate stroke marks against accelerometer
strokes. The current data cannot separate a listening pause from
behaviour specific to one whale in one dive. Only 41 of the 95
development cues come from tags other than `sw061b`.

A restriction to **descending or level** listeners may be scored only as
a labelled secondary, because it has **already been seen** on the
development data: 6/47 cues delayed against 506/8,581 controls (5.9%,
MH +0.068), and 2/21 (MH +0.044) without `sw061b` (post hoc
[diagnostics](#post-hoc-diagnostics-after-the-second-review)). The excess
is not confined to ascents, so the restriction is no longer motivated by
the ascent rival. *Earlier version* of this section proposed freezing
the rule with that restriction ("listeners that are descending or level,
excluding ascents above 100 m") as the next test, without saying that it
had been examined.
