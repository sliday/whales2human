# T-548 · Do other voices start into the tag wearer's codas beyond their own calling cycle?

Status: **supported as frozen on reused recordings (exploratory), weakened by post hoc
checks.** The frozen model pools all voices of a tag in one baseline, so by itself it does
not control each voice's own clock (code review). With one baseline per voice, the hazard
ratio is 1.92 (1.03–3.60), a narrow survival. The excess sits mainly in other-voice codas
whose pulse interval matches the wearer's. Without them the effect is not distinguishable
from none: HR 1.49 (0.89–2.50) per tag and 1.38 (0.82–2.30) per voice. This is an open
question, not a discovery. *Added 23 December 2026:* by [a stricter rule](one-whale-ranges.md)
the per-voice range is 0.97–3.83 and includes 1. One day makes it that wide: 2 March 2015 gives
1.52 and the other days 2.65 (1.81–3.88). Whether joining weakens when other whales are already
calling is [not shown](joining-when-busy.md), for lack of data. *Added 24 December 2026:* with each
caller number read [inside one conversation](number-two.md) the per-voice ratio is 2.01 (1.15–3.51). (Earlier versions of this status
line: "supported on reused recordings (exploratory)", then the same status without the per-voice
numbers.)

**Matched to each voice's own silences (post hoc), other voices (annotated non-wearer roles)
start a coda in the first second after a tag wearer's coda onset about 1.5 times as often as
their own calling rhythm predicts: 275 against 183.5 expected, hazard ratio 1.92 (date
jackknife 1.03–3.60). Without the 827 other-voice codas whose pulse interval is near the
wearer's, the per-voice hazard ratio is 1.38 (0.82–2.30), not distinguishable from none.**
The frozen model, which pools all voices of a tag in one baseline, gives 1.76× and HR 2.04,
but that baseline does not control a voice's own rhythm (see the
[counterexample](#post-hoc-check-each-voices-own-clock-code-review)). (Earlier version of
this sentence, from the pooled-by-tag baseline: "Other voices … start a coda in the first
second after a tag wearer's coda onset about twice as often as their own calling rhythm
predicts.")

Earlier work found that other voices start inside
an ongoing coda more often than rotated trains predict
([#104](https://github.com/DenisSergeevitch/whales2human/pull/104): 1.77×, about 1.4× within
bouts). One explanation needs no reaction at all. Each other voice could simply call on its
own schedule, with the wearer's codas happening to fall where those schedules come due. On
the S19A tags, **275** other-voice coda starts came within 1 s after a wearer coda onset.
Rotating the wearer's codas gives **154.1** expected (1.78×). Comparing moments at the
**same time since that voice's own last coda ended** gives **156.3** expected (1.76×). That
comparison pools all voices of a tag. Matching each voice only against its own silences
(post hoc, code review) gives **183.5** expected (1.50×). So the voices' own pauses explain
about a quarter of the rotation excess, not "almost none" as an earlier version of this page
said ([details](#post-hoc-check-each-voices-own-clock-code-review)). With the wearer's recent calling and
ending, and other voices' activity, in the model, the frozen baseline pooled by tag gives a
start rate in that second **2.04×** the rate at other moments of the same own cycle (1.92×
per voice, above). The date jackknife 95% interval
is 1.18–3.50. None of 499 rotations gave a coefficient as high (p 0.002).

The pattern is **consistent with** other whales joining a coda that has just begun. Timing
alone cannot show that the joiner heard the onset, or who coordinated. As a forecast it is
uneven. The held-out gain is **+0.0115 nats per start**, positive on only 7 of 13 scored
dates. The dominant date loses (−0.0198).

**Post hoc, at pre-publication review, the result weakened.** 827 of the 2,353 other-voice
codas lie within 0.10 ms of the wearer's inter-pulse-interval signature. They could be the
wearer's own codas labelled as another voice, or codas from companions of similar size.
Removing them lowers the hazard ratio from 2.04 to **1.49 (jackknife 0.89–2.50)**. That is
lower than all 200 per-tag-matched random removals of the same number of codas (median
1.83). Those codas alone give 2.58. A baseline per tag × activity cluster gives 1.82
(1.16–2.86), and 1.38 (0.84–2.25) when both checks are combined. The frozen verdict stays
**supported**. These checks were chosen after scoring and do not change it. They do mean
that the most direct non-social reading, mislabelled own codas, has not been ruled out
([details](#post-hoc-check-other-voice-codas-with-the-wearers-pulse-interval-pre-publication-review)).

**Post hoc, after code review, the own-cycle rival is only narrowly excluded.** The frozen
model gives each tag one baseline. When voices on a tag have different pause lengths, that
does not hold each recipient's own clock fixed. A synthetic test shows the problem. Two
voices call on fixed clocks with no response to the wearer, and the frozen model returns
**supported** (HR 14.3). One baseline per recipient voice gives HR **1.92 (jackknife
1.03–3.60)** on the real data, rotation p 0.002, held-out gain +0.0126, positive on 9 of 13
dates. The frozen gates, applied post hoc to this fit, still pass. With the IPI-near codas
also removed, HR is **1.38 (0.82–2.30)**
([details](#post-hoc-check-each-voices-own-clock-code-review)).

**Post hoc, after maintainer review, the per-voice excess is early.** In the first 0.5 s
after a wearer onset, 200 other-voice starts face 119.6 expected (1.67×). In the next 0.5 s,
75 face 64.0 (1.17×, HR 1.40, 0.73–2.65). Without the IPI-near codas, the late half shows no
excess (39 vs 41.3). The early window is where
[T-124](reply-gap.md#addendum--near-coincident-codas-no-copied-sequences-the-overlap-excess-is-fragile)
found that none of 440 near-coincident other-voice codas copies a wearer coda's complete
click sequence. That weighs against full copies or echoes, but not against partial or
mislabelled ones
([details](#post-hoc-check-early-and-late-in-the-cue-second-maintainer-review)).

@Takexito · [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) ·
[plan, frozen before scoring](../../experiments/join-cycle-plan.md) ·
[scorer](../../experiments/join_cycle.py) · [independent checker](../../experiments/join_cycle_check.py) ·
[how to reproduce](../../experiments/README.md#joining-beyond-the-own-cycle). Parent:
[T02 shared rhythm](shared-rhythm.md). Related: #104, #124, #129, #319, #359, #416, #457.

## Why the comparison matters

A rotation shifts the wearer's train against the others. It breaks every alignment, including
ones that neither whale produced in reaction to the other. If other voices call on a regular
cycle and the wearer tends to start where those cycles come due, rotation shows an "excess"
of joining with no reaction behind it. Here each other voice (a local role on one tag and
recording) is the recipient. Its clock is the time since its own last coda **ended**. The
model leaves that baseline free on each tag. All voices of a tag share it, which does not
control voice-specific pause lengths (see the
[post hoc voice check](#post-hoc-check-each-voices-own-clock-code-review)). The cue is a wearer coda onset in the last
second. Only the first click of that coda needs to have been heard, so no feature looks
ahead. [#359](https://github.com/DenisSergeevitch/whales2human/pull/359) applied
own-timing matching to the delayed peak after an end, not to starts inside a coda.

## The test

- **Data.** [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, 23 tag views.
  Dates come only from the `Date` column of [S01](../../SOURCES.md#s01-dominica-dialogues)
  `DominicaCodas.csv`, joined on `codaNUM2018`. sw115b, sw133b and sw134a are in 2016.
- **Case.** An other-voice silence interval runs from the end of a non-wearer coda
  (`Focal` = 0) to the same voice's next coda start, followed for at most 60 s. Voice =
  (Tag, REC, Whale). Follow-up is censored at the end of the activity cluster (30 s gap
  rule), because no annotated start is not the same as silence. It is also censored where a
  wearer coda of unknown end (more than 40 clicks) might still be running, and at the start
  of any duplicate-flagged row.
- **Cue at time t.** An unflagged wearer coda started in (t − 1, t].
- **Rivals in the model.** Each tag has its own free baseline over the voice's own elapsed
  time. Covariates:
  - a wearer coda ended in (t − 2, t] (the known post-coda shortage);
  - wearer onsets in (t − 60, t − 1];
  - onsets of other voices (not this one) in (t − 60, t];
  - another voice's onset in (t − 1, t].
  Ends count only once they have happened.
- **Model.** Stratified proportional hazards, ridge λ = 1, leave-one-date-out scoring and a
  date jackknife. The null is 499 seeded within-cluster rotations of the wearer's codas.
- **Cross-view duplicates.** Wearer codas that also appear on another tag of the same day
  (same click count, every gap within 2 ms) are flagged on both sides: 457 rows.
  - An interval is excluded if its origin or target row is flagged, or if a flagged row
    touches the 60 s before the origin: **509 intervals** (retained would otherwise be
    2,259).
  - A flagged row that starts later censors follow-up at its start (20 intervals).

## Counts

There are 2,510 candidate non-wearer rows:

- 157 on sw133b, which has no wearer labels;
- 12 of unknown end;
- 509 removed by the duplicate rule;
- 0 own overlaps;
- 1 ending inside an unknown-end wearer coda;
- 57 with no follow-up before the cluster ended;
- **1,774 retained** (sum 2,510).

The retained intervals belong to 177 voices on 21 tags. 1,617 end in an annotated start of
the same voice (events), and 157 are censored.

| Date | Tags | Intervals | Starts | Starts within 1 s of a wearer onset (O) | Expected at equal own elapsed time (E_own) | Held-out gain (nats/start) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a, sw106b | 82 | 71 | 24 | 8.31 | +0.1295 |
| 2014-04-24 | sw114b | 20 | 19 | 5 | 3.60 | −0.0053 |
| 2014-04-29 | sw119a, sw119b | 8 | 6 | 0 | 0.00 | (not scored) |
| 2015-03-02 | sw061b | 845 | 791 | 112 | 71.03 | −0.0198 |
| 2015-03-19 | sw078a, b, c | 85 | 73 | 6 | 6.54 | −0.0284 |
| 2015-03-26 | sw085a | 219 | 201 | 62 | 29.69 | +0.0747 |
| 2015-03-31 | sw090a, sw090b | 163 | 138 | 10 | 8.93 | −0.0057 |
| 2015-04-01 | sw091a, sw091b | 45 | 40 | 4 | 3.70 | −0.0331 |
| 2015-04-07 | sw097a | 26 | 25 | 4 | 3.92 | −0.0257 |
| 2015-04-10 | sw100a, sw100b | 121 | 111 | 23 | 11.08 | +0.0546 |
| 2016-04-12 | sw103a | 83 | 72 | 13 | 5.02 | +0.0663 |
| 2016-04-24 | sw115b | 37 | 34 | 2 | 1.21 | +0.0091 |
| 2016-05-12 | sw133a | 19 | 17 | 7 | 1.51 | +0.2020 |
| 2016-05-13 | sw134a | 21 | 19 | 3 | 1.80 | +0.0234 |
| **All** | 21 tags | **1,774** | **1,617** | **275** | **156.35** | **+0.0115** |

The counts are cases, not animals. **The dominant tag sw061b (one whale, one date) holds 791
of 1,617 starts and 112 of 275 cue starts.** O exceeds E_own on 12 of the 13 dates with any
expected count. The exception is 2015-03-19 (6 vs 6.54). Several whales were tagged more than once (for example FORK on sw078a, sw085a and
sw090b), so tags are not independent animals. The per-tag table is printed by the replay
command.

## Verdict against the frozen gates

| Gate | Result |
| --- | --- |
| Premise: excess against rotations | O/E_rot 1.784 (275 vs 154.13) |
| Coefficient in the predicted direction | β_cue = +0.7116, hazard ratio 2.037 |
| Rotation null (upper tail) | p 0.002 (0 of 499 rotations ≥ observed; median rotated β −0.019) |
| Held-out gain > 0 | +0.011534 nats per start |
| Gain > 0 on at least half of scored dates | 7 of 13 (narrowly) |
| Without the dominant date, removed from training and refitted | β_cue = +0.9772 (HR 2.657) |

**Supported**, as frozen. Date jackknife: SE 0.277, hazard ratio 1.18–3.50. The other
fitted coefficients were:

- a wearer coda ended in the last 2 s: −0.420;
- wearer activity: −0.098;
- other voices' activity: −0.066;
- another voice's onset in the last second: **+0.296** (HR 1.34).

So voices also start more often just after a third voice's onset. Joining is not specific to
the tag wearer.

Sensitivity (not used for the verdict):

| Change | HR | O vs E_own |
| --- | ---: | --- |
| Cue window 0.5 s | 2.436 | 200 vs 92.99 |
| Cue window 2 s | 1.799 | 346 vs 263.64 |
| Clock from the voice's own last start (delayed entry) | 2.026 | 275 vs 157.33 |
| Censor the 110 starts whose coda shares a click within 1 ms with a wearer click (possible double annotation, compare #457) | 1.775 | 224 vs 144.52 |
| Without sw061b (same as without its date) | 2.657 | 163 vs 85.32 |

## Post hoc check

The dominant date lost on held-out scoring, so after scoring we fitted sw061b alone
(`--posthoc`). Its own coefficient is positive: HR **1.66** on 791 starts (O 112 vs E_own
71.0). The other tags together give O 163 vs E_own 85.3. The held-out loss on that date is
therefore consistent with a smaller effect there, not one of opposite sign. Trained on the other dates,
the model predicts a stronger effect (HR 2.66) than sw061b shows. This is a post hoc
reading and does not change the frozen verdict.


## Post hoc check of the duplicate rule (self-review)

The frozen rule also excluded an interval when its **target** row (the voice's next coda)
was duplicate-flagged. That uses a mark from after the prediction time to choose the cohort.
Under a post hoc rule (`--posthoc-target`), a flagged target instead censors follow-up at
its start. The result: 1,779 intervals are retained (5 more, all censored; 504 excluded and
25 censored by the duplicate rule), with the same 1,617 starts and 275 cue starts. E_own is
156.12. HR is 2.042 (jackknife 1.18–3.52), rotation p 0.002 with E_rot 154.13, and held-out
gain +0.011507, positive on 7 of 13 dates. Without 2015-03-02 the HR is 2.669. The verdict is
still **supported**. The frozen numbers above are unchanged.

## Post hoc check: other-voice codas with the wearer's pulse interval (pre-publication review)

This check was added after scoring, at pre-publication review. It is **post hoc** and not
part of the frozen verdict. A reviewer on the sibling PR
[#465](https://github.com/DenisSergeevitch/whales2human/pull/465) (same data, mirror
question) found that its residual largely disappeared when it removed "other" codas whose
inter-pulse interval (IPI) lies within 0.10 ms of the wearer's (HR 0.78 → 0.93). The same
concern is stronger here. Suppose a wearer coda were labelled as another voice and started
inside one of the wearer's own codas. That alone would create "other voices start into the
wearer's codas".

**Rule.** We follow [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
(`ipi_roles.py`, [voice marker](voice-marker.md)):

- A coda's IPI is the median of its stored click IPIs (`IPI1`–`IPI40` in
  [S19A](../../SOURCES.md#s19a-retagged-deployment)), skipping 0 and the missing code 65535.
- The wearer's signature is the median coda IPI of that tag's unflagged (singly credited)
  wearer codas. It needs at least 10 such codas.
- An other-voice coda is **IPI-near** if it lies within 0.10 ms of the signature (exact
  comparison).

IPI grows with head and body length
([Gordon 1991](../../SOURCES.md#s91g-pulse-interval-size)), so an IPI-near coda is either the
wearer's own coda, labelled as another voice, or a coda from a companion of similar size. The
table cannot tell them apart. 19 tags have a signature. sw078b, sw115b and sw119b have fewer
than 10 usable wearer codas, so their 83 other-voice rows stay in every fit. sw114a and
sw133b have no other-voice rows to classify.

Of 2,353 other-voice rows, 827 are near, 1,439 far, 4 have no IPI and 83 are on tags without
a signature. The 0.10 ms band is wide. Different whales differ by a median of 0.254 ms
(#71), so many near codas certainly come from other whales. A per-tag-matched random
removal therefore serves as the comparison. In each tag it removes the same number of
other-voice rows with an IPI as the IPI split does, at random, in 200 draws (seed 20261222).
Removed rows still count for activity clusters and duplicate flags. They are no longer
origins, targets or covariates.

| Post hoc fit | Intervals | Starts | O | E_own | O/E_own | HR (date jackknife 95%) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen cohort (for reference) | 1,774 | 1,617 | 275 | 156.35 | 1.76 | 2.04 (1.18–3.50) |
| **IPI-near other-voice rows removed** (827 rows) | 1,156 | 1,003 | 139 | 103.07 | 1.35 | **1.49 (0.89–2.50)** |
| IPI-near rows alone (1,526 other rows removed) | 618 | 514 | 115 | 59.29 | 1.94 | 2.58 (1.24–5.38) |
| Matched random removal, 200 draws | — | 1,008 (mean) | 167.8 (mean) | 101.67 (mean) | — | median 1.83, 95% of draws 1.67–2.06, lowest 1.59 |
| Matched random keep (same size as "alone"), 200 draws | — | 461 (mean) | 81.0 (mean) | 46.39 (mean) | — | median 2.02, 95% of draws 1.52–2.47 |

None of the 200 random removals brought the hazard ratio as low as removing the IPI-near
codas did (p 0.005). Only 1 of the 200 random sets of the same size as the IPI-near set gave
a hazard ratio as high as the IPI-near codas alone (p 0.010). In the frozen cohort's own
events the split is just as sharp. Starts whose coda is IPI-near give O 125 against E_own
54.5 (2.29×). Far starts give 146 against 100.4 (1.45×).

**So the IPI split is not like a random thinning: the joining excess sits mainly in
other-voice codas whose pulse interval matches the wearer's.** Without them the hazard ratio
falls from 2.04 to 1.49. Its date jackknife interval (0.89–2.50) then includes 1. A residual
of about the size of #104's within-bout ratio (O/E_own 1.35) remains, but it is not
distinguishable from no effect at this sample size. This weakens the result. Two readings
fit, and these data cannot separate them:

- the wearer's own codas, or duplicate annotations or echoes of them, labelled as another
  voice;
- companions of similar size, whose joining would be real.

Commands and expected lines are in
[experiments/README.md](../../experiments/README.md#joining-beyond-the-own-cycle). The
independent checker reproduces both IPI fits to 6 decimals.

## Post hoc check: a finer baseline (pre-publication review)

This check is also **post hoc**. The frozen model gives each tag one free baseline over the
voice's own elapsed time. A tag spans hours, with quiet and busy stretches. So we refit with
one baseline per **tag × activity cluster**, taking the cluster (30 s gap rule) of the
interval's origin. Each start is then compared only with other voices' silences in the same
bout. There are 99 strata with starts. 45 of the 1,617 starts are alone in their risk set and
carry no information.

| Baseline | O | E_own | O/E_own | HR (date jackknife 95%) | Held-out gain |
| --- | ---: | ---: | ---: | --- | --- |
| Per tag (frozen) | 275 | 156.35 | 1.76 | 2.04 (1.18–3.50) | +0.0115, 7 of 13 dates |
| **Per tag × activity cluster** | 275 | 180.75 | 1.52 | **1.82 (1.16–2.86)** | +0.0087, 7 of 13 dates |
| Per tag × cluster, IPI-near rows removed | 139 | 110.98 | 1.25 | 1.38 (0.84–2.25) | — |

The bout-level baseline absorbs part of the excess (O/E_own 1.76 → 1.52, HR 2.04 → 1.82),
but the interval stays above 1 on the full cohort. Combined with the IPI check, it does not:
HR 1.38 (0.84–2.25). The checker reproduces the tag × cluster fit to 6 decimals.

## Post hoc check: each voice's own clock (code review)

This check was added after an automated code review of #548. It is **post hoc** and not part
of the frozen verdict. The plan's risk set at each start holds all of that tag's silences at
the same elapsed time, whichever voice they belong to. If voices on one tag have different
pause lengths, a fast voice's starts are compared with a slow voice's silences at the same
elapsed time. Where the wearer's codas fall relative to each voice's schedule then decides
the cue coefficient. That is exactly the own-cycle rival the test meant to exclude.

**Counterexample (self-test `synth_clock`, both scripts).** Six synthetic tags, one date
each. The wearer calls every 2 s. Voice 2 starts 0.3 s after each wearer onset and pauses a
fixed 1.8 s. Voice 3 starts 1.5 s after every tenth onset and pauses 19.8 s. Neither voice
responds to anything. The frozen model returns **supported**: HR 14.29, jackknife
13.47–15.15, gain +0.0135 on 6 of 6 dates, p 0.05 with 19 rotations. One baseline per tag ×
activity cluster gives the same HR, 14.29. One baseline per voice gives HR **1.00**. Adding
the voice's own onset count in the last 60 s as a covariate (r) on the per-tag baseline does
**not** remove the artefact (HR 7.80, first published as 6.31). Only the per-voice baseline
does. A planted joining effect (`synth_tag`, one voice per tag) keeps HR 3.28–3.29 under every
variant (first published as 3.15–3.28).

**Fits.** The per-voice baseline compares each start only with the same voice's other
silences at equal elapsed time. 77 of the 1,617 starts are alone in their voice's risk set
and carry no information. The covariate r = log(1 + the voice's own unflagged onsets in
(t − 60, t)) is a history-derived calling rate, available just before t.

**Corrected 23 December 2026 ([#1961](https://github.com/DenisSergeevitch/whales2human/pull/1961)).** Until then r also counted a start at t itself. That is
the start the model predicts: it was counted in 1,617 of 1,617 real starts and in none of the 102,099
silences compared with them. This made the four rows with r look better than they are. Both scripts
had the same slip, so their agreement did not show it. The rows without r, the frozen model and the
frozen verdict do not use r and are unchanged.

| Row with r | As first published: HR, held-out gain | Corrected |
| --- | --- | --- |
| Per tag | 2.23 (1.38–3.61), +0.0225, 9 of 13 | 2.10 (1.26–3.49), +0.0144, 8 of 13 |
| Per voice | 2.05 (1.22–3.45), +0.0262, 10 of 13 | 1.92 (1.02–3.59), +0.0088, 9 of 13 |
| Per tag, IPI-near rows removed | 1.67 (1.11–2.50), +0.0076, 9 of 12 | 1.57 (0.99–2.49), −0.0001, 9 of 12 |
| **Per voice, IPI-near rows removed** | 1.57 (1.08–2.27), +0.0189, 10 of 12 | 1.40 (0.87–2.24), +0.0005, 9 of 12 |

All rows, with the corrected values:

| Baseline | O | E_own | O/E_own | HR (date jackknife 95%) | Held-out gain, dates > 0 | Rotation p (499) |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Per tag (frozen, for reference) | 275 | 156.35 | 1.76 | 2.04 (1.18–3.50) | +0.0115, 7 of 13 | 0.002 |
| **Per voice** | 275 | 183.54 | 1.50 | **1.92 (1.03–3.60)** | +0.0126, 9 of 13 | 0.002 |
| Per tag + r (fails the counterexample) | 275 | 156.35 | 1.76 | 2.10 (1.26–3.49) | +0.0144, 8 of 13 | — |
| Per voice + r | 275 | 183.54 | 1.50 | 1.92 (1.02–3.59) | +0.0088, 9 of 13 | 0.002 |
| **Per voice, IPI-near rows removed** | 139 | 113.54 | 1.22 | **1.38 (0.82–2.30)** | +0.0019, 9 of 12 | — |
| Per tag + r, IPI-near rows removed | 139 | 103.07 | 1.35 | 1.57 (0.99–2.49) | −0.0001, 9 of 12 | — |
| Per voice + r, IPI-near rows removed | 139 | 113.54 | 1.22 | 1.40 (0.87–2.24) | +0.0005, 9 of 12 | — |

Without the dominant date 2015-03-02 (refit), the per-voice HR is 2.65. Its rotation null
gives E_rot 154.13 and a median rotated β of 0.011, and no rotation reached the observed β.
Applied post hoc to the per-voice fit, the frozen gates give **supported**. The coefficient
of r is −0.03 to 0.43, and −0.03 in the per-voice fit. So these data do not show that a voice
that has called more in the last minute starts again sooner. The earlier version said so, from
coefficients of 0.64–0.99 that came from counting the start itself.

**Reading.** The per-voice baseline is the control the counterexample calls for, so it is
the main line here. On the full cohort the cue effect survives it, but narrowly. The
jackknife lower bound is 1.03. O/E_own falls from 1.76 to 1.50, so voice-specific pacing
accounts for about a quarter of the excess over rotation ((183.5 − 154.1) / (275 − 154.1)).
The earlier sentence "the voices' own pauses explain almost none of the excess" was wrong
and has been replaced. Combined with the IPI-near removal, the per-voice fit gives 1.38
(0.82–2.30), which is not distinguishable from no effect. That agrees with the earlier
per-tag (1.49) and per-cluster (1.38) results. Adding r to the per-voice fit gives 1.40
(0.87–2.24) after IPI removal, so it does not separate the effect from none either.
(First published as 1.57, 1.08–2.27, one of seven post hoc fits, and already not read as
rescuing the effect.) The own-cycle rival is therefore
excluded only on the full cohort, and only narrowly. The mislabelled-own-coda rival remains
open. Commands and expected lines are in
[experiments/README.md](../../experiments/README.md#joining-beyond-the-own-cycle). The
checker reproduces all six real-data fits to 6 decimals.

## Post hoc check: early and late in the cue second (maintainer review)

This check was added after the maintainer review of #548 (revision 29f9ce2), which reported
the split from separate code. It is **post hoc** and not part of the frozen verdict. The 1 s
cue is split by the time since the latest wearer onset. **Early** means a wearer onset in
(t − 0.5, t]. **Late** means a wearer onset in (t − 1, t − 0.5] and none later. Each start
with the 1 s cue is in exactly one bin, so O and E_own add up to the 1 s values. The other
covariates are the frozen ones. The hazard ratios come from one fit with both indicators.
The intervals are date jackknife 95% intervals.

| Baseline, cohort | Early O vs E_own (O/E) | Early HR | Late O vs E_own (O/E) | Late HR |
| --- | --- | --- | --- | --- |
| Per tag (frozen baseline), all | 200 vs 92.99 (2.15) | 2.49 (1.58–3.94) | 75 vs 63.36 (1.18) | 1.37 (0.69–2.70) |
| **Per voice**, all | **200 vs 119.59 (1.67)** | **2.26 (1.27–4.00)** | **75 vs 63.95 (1.17)** | **1.40 (0.73–2.65)** |
| Per tag, IPI-near rows removed | 100 vs 58.05 (1.72) | 1.90 (1.11–3.26) | 39 vs 45.02 (0.87) | 0.97 (0.64–1.45) |
| **Per voice, IPI-near rows removed** | **100 vs 72.24 (1.38)** | **1.61 (0.99–2.61)** | **39 vs 41.30 (0.94)** | **1.03 (0.66–1.60)** |

**So the per-voice excess sits in the first half second.** Of the 91.5 starts above
expectation (275 − 183.5), 80.4 fall there and 11.0 in the second half, where the interval
includes 1. Without the IPI-near codas the late half shows no excess at all. The early half
keeps 1.38×, but its interval (0.99–2.61) just includes 1.

The early window is exactly where near-coincident codas lie.
[T-124's addendum](reply-gap.md#addendum--near-coincident-codas-no-copied-sequences-the-overlap-excess-is-fragile)
([#124](https://github.com/DenisSergeevitch/whales2human/pull/124), @siriusfreak, same S19A
tags) looked at the 440 other-voice codas (with an IPI) that start within 0.5 s of a wearer
coda's start, in either order. None of them matches its nearest wearer coda as a complete
click sequence (same click count and every gap within 2 ms). That includes the 114 within
0.1 s. This weighs against full copies, such as echoes or duplicate annotations of a whole
wearer coda. It does not exclude a partial copy with a missing or extra mark, or a wearer
coda credited to another role. T-124 itself found a small excess of wearer-like IPIs among
those near codas (38.0% vs 32.8%), and #914 found two joining codas whose first click looks
like a wearer pulse (see [third-party checks](#third-party-checks-not-recomputed-here-unless-stated)).
T-124's numbers are cited as published there and were not recomputed on this cohort. Its
window also includes other-voice codas that start before the wearer's, which this test does
not count.

**Reading.** An early concentration fits both remaining readings. A mislabelled or partly
copied wearer coda would start within a fraction of a second of the wearer's onset. A fast
joiner, starting soon after hearing a first click, would too. The split does not separate
them. It does mean the excess is not spread over the whole second, and the next test should
fix the 0.5 s split in advance. This split was chosen after scoring, and the frozen verdict is
unchanged. Commands and expected lines are in
[experiments/README.md](../../experiments/README.md#joining-beyond-the-own-cycle). The
independent checker does not implement this split. The maintainer's separate code gave the
same per-voice counts.

## Third-party checks (not recomputed here unless stated)

- **Per-voice refit** ([@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/548), computational approval on `36fade3c`). They ran `risk_sets(ivs, "voice")` with every other frozen rule kept: full cohort HR 1.9233 (date jackknife 1.03–3.60), gain +0.012561 on 9/13 dates; IPI-far 1.3766 (0.82–2.30); IPI-near only 2.3680 (1.34–4.20). The full-cohort and IPI-far numbers match the per-voice section above exactly.
- **Exposure sums and an audio check** ([@weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/548), [#552](https://github.com/DenisSergeevitch/whales2human/pull/552)). They reproduced all 1,774 intervals.
  - Of the 125 IPI-near cued starts, 94 already had a near prior in the same local voice. Matched near-vs-uncued returns (38 pairs) do not establish a source switch.
  - The exposure sum for 275 observed starts is 156.35 by tag, 183.54 by (Tag, REC, Whale) and 195.86 adding a prior band. With a measurable prior free of wearer overlap and waits over 1 s, the disjoint comparison is 55 vs 43.36.
  - In 47 indexed S07 clips, only one pair passed the stereo gates on both trains, and it was too ambiguous for reassignment.
  - Their reading: keep the timing excess separate from any claim of two callers.
- **Stereo direction check** ([@egbred in #914](https://github.com/DenisSergeevitch/whales2human/pull/914), inter-channel delay on the 120 kHz stereo clips of sw061b, 2 March 2015, S19A lines 2–219). Only 18 of the key pairs fall in that block, so this is an evidence gap for the effect itself (18 vs 14.26 expected on this subset, p 0.21; 14 two directions, 2 same, 2 unresolved).
  - A lead on the mislabelled-own-coda rival: in 2 of the 18 pairs (S19A lines 42→43 and 140→141) the joining voice's first click has the wearer's direction and sits 3.10 and 9.42 ms after a wearer click, about 1× and 3× the wearer's 3.09 ms pulse interval. These look like wearer pulses credited to the other voice at the first click, although the coda-level label still calls both pairs two sources.

## Limits

- **Reused recordings.** These tags have been studied many times, including by #104 and
  #457. This is a new test on old data, not a replication.
- **Who coordinates.** A 2× rate at equal own elapsed time is what joining in response to an
  onset would produce. It is also what a wearer would produce if it anticipated another
  whale's start from cues other than that whale's own pause length. Timing cannot separate
  the two. A common trigger acting within a second on both whales is also not excluded.
- **Rival: the wearer's own codas labelled as another voice.** If a wearer coda, a
  duplicate annotation of it or its echo is credited to another role and starts within 1 s
  of a wearer onset, it is counted as "another voice starting into the wearer's coda". That
  needs no second whale and no reaction. The shared-click screen (1 ms) removes only exact
  duplicates. The post hoc IPI check points this way: the excess sits mainly in other-voice
  codas within 0.10 ms of the wearer's signature, and without them HR is 1.49 (0.89–2.50).
  Similar-sized companions would give the same IPI pattern, so this rival is not shown. It is
  also not excluded, and it is the explanation that must be ruled out first. The excess is
  concentrated in the first 0.5 s after a wearer onset (post hoc split). There,
  [T-124](reply-gap.md#addendum--near-coincident-codas-no-copied-sequences-the-overlap-excess-is-fragile)
  found no complete copies, which weighs against whole-coda echoes but not partial or
  mislabelled copies.
  *Later (2026-12-24):* [T-2524](second-voice.md) ([#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524)) finds two directions in 24 of 28 overlapping
  pairs whose second voice has the wearer's interval, on two stereo hours of 2 March 2015. There the
  IPI check removes mostly real other whales. This was chosen after its score.
- **Annotation and assignment.** Other voices are annotated local roles, not identified
  whales. Annotators might mark faint other-voice codas more readily when they overlap a
  wearer coda, or the wearer's loud clicks might hide them. Either would bias the cue
  effect. Assigning starts to tracks can itself create overlap ratios
  ([#129](https://github.com/DenisSergeevitch/whales2human/pull/129)). The shared-click
  screen removes the most direct form of double annotation (HR 1.78 remains), but not these.
- **Pooled own clocks.** The frozen per-tag baseline does not control voice-specific pause
  lengths. A synthetic example with no response returns "supported" under it. The post hoc
  per-voice baseline removes that artefact, but it leaves 77 starts without a comparison
  and was chosen after scoring.
- **Partial annotation of other voices.** Unannotated codas of a voice lengthen its apparent
  own cycle. This affects both arms of the comparison but is not measured.
- **Uneven forecast value.** The gain comes mostly from a few dates (2014-04-16, 2015-03-26,
  2015-04-10, 2016-04-12, 2016-05-12). Six of 13 scored dates lose, including the dominant
  one.

## Next test

On recordings not yet used, freeze the same own-cycle model for other voices joining a
wearer onset, with one baseline per recipient voice (not per tag). First rule out mislabelled own codas. For the IPI-near joined codas, check from
audio or tag acceleration (the flutter a whale's own click produces on its tag, as #71
suggests) whether the wearer produced them. Score the far-IPI codas separately with the
split frozen in advance, and fix the 0.5 s early/late split of the cue second in advance too. Also check the joined codas from audio, to confirm separate sources and full
annotation around wearer codas. To test whether the joiner reacts, look for onsets the
joiner could not yet have heard (start-to-start delay shorter than the travel time on
localized pairs). Those should show no excess if joining is a reaction. Also test whether
the joiner's coda matches the type of the coda it joined, as
[Schulz et al. (2008)](../../SOURCES.md#s81o-coda-overlap-study) reported for overlapping
codas.

The one-cue-per-event follow-up is documented in the exploratory
[opportunity-cap audit](join-cycle-opportunity-cap.md) ([#2057](https://github.com/DenisSergeevitch/whales2human/pull/2057)); it leaves the next test above unchanged.
