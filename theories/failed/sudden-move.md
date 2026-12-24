# T-286 · Does a listener make a sudden movement just after another whale's coda?

**No.** When another whale's coda ended, the tag wearer was no more likely to
make a sudden movement in the next two seconds than in the two seconds before
that coda began: **0.348 versus 0.361** of 391 codas on four recording dates.
Adding "a coda just ended" to a forecast that already knew the wearer's own
recent movement made held-out predictions slightly **worse** on three of four
dates. Sudden movements were most common 4–6 s *after* the coda. That pattern
is consistent with a general rise in activity rather than a reaction locked
to the coda.

[Plan before scoring](../../experiments/sudden-move-plan.md) ·
[Code](../../experiments/sudden_move.py) ·
[Replay](../../experiments/README.md#sudden-movement-after-a-coda) ·
[#286](https://github.com/DenisSergeevitch/whales2human/pull/286) · @Takexito
with Claude Opus 5.5 (Claude Code)

## The prediction

The whale that wears a tag is also a listener. When its tag records another
whale's coda, the recording time is when that sound arrived at the listener.
This avoids the travel-time uncertainty that affects tests across two tags or
an array. Many animals respond to an abrupt sound with a brief orienting
or startle movement. If sperm whales do this for codas, the tag's
acceleration should change abruptly (a **jerk spike**) just after the coda's
last click.

- **Cue.** The last click of a coda that [S01](../../SOURCES.md#s01-dominica-dialogues)
  assigns to a voice other than the wearer (role ≥ 2), on the listener's own tag.
- **Outcome.** Whether the jerk, `10 Hz × ‖A[i] − A[i−1]‖` from the
  [S06](../../SOURCES.md#s06-depth-and-posture) accelerometer, exceeds that
  tag's own 95th percentile at least once in the next 2 s.
- **Comparison.** The same listener in the 2 s ending 0.1 s before that coda's
  first click (PRE), the coda's first click being later on the same clock.
  A ridge logistic forecast knows the wearer's jerk over the previous 10 s and
  2 s, depth, |pitch| and the number of other annotated codas finished in the
  last 30 s. The cue forecast also knows whether the coda has just ended. Fit
  on three dates, score the fourth.
- **Rival.** Shared social activity: codas and sudden movements both happen
  when whales socialize near the surface. This predicts elevated movement
  before and long after the coda, and the same pattern for the wearer's
  **own** codas.

Every feature uses only sensor samples at or before the moment, indexed
with `floor(t × 10)`, and only codas whose last click had already been recorded.
A built-in test overwrites every sample after the moment and checks that no
feature changes. Missing annotation is never treated as silence: the one
control that relies on the absence of annotated wearer clicks is labelled as
such below. The outcome
comes from the continuous sensor record, and PRE is defined by the coda itself
("not yet started"), not by a gap in the annotations.

## What happened

| Date (S01 `Date`) | Tags | Cues | PRE | POST | Mean D | Brier gain from the cue |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a, 106b | 33 | 0.333 | 0.424 | +0.091 | −0.003366 |
| 2014-04-29 | 119a, 119b | 42 | 0.190 | 0.119 | −0.071 | +0.001371 |
| 2015-03-19 | 078a, 078b, 078c | 82 | 0.207 | 0.268 | +0.061 | −0.002201 |
| 2015-03-31 | 090a, 090b | 234 | 0.449 | 0.406 | −0.043 | −0.001178 |
| **All** | 9 tags | **391** | **0.361** | **0.348** | **−0.013** | **−0.001344** (1/4 positive) |

PRE and POST are the shares of cues with a spike in each window. `D` is the
post-coda outcome minus the pre-coda outcome for the same coda. The 95% interval for pooled `D`,
resampling the 65 recording files (`REC`), is **[−0.075, +0.045]**. Rotating
every cue on a tag by one random 60–600 s offset gave a null mean of −0.000
(SD 0.025), and the observed value had **p = 0.71**. Among the 113 codas
where only one of the two windows had a spike, the spike came after the coda
54 times and before it 59 times.

**Window profile** (all 391 cues): 0.404 at 4.1–2.1 s before the first click,
0.361 just before, 0.348 just after the last click, **0.435** at 4–6 s after.
The late rise is significant on its own (+0.074, 95% [+0.018, +0.125]), and
the post-coda window is the lowest of the three later ones. A reaction to the
coda would peak right after the coda. The pattern is consistent with a rising
level of activity. It does not identify that activity.

### Attempts to disprove the null

- **The wearer's own codas** (242 cues, same rules): D = +0.058, 95%
  [−0.009, +0.126], larger than for other whales' codas. Producing a coda, or
  the activity around it, is at least as closely associated with sudden movement
  as hearing one. Its forecast gain was also negative on three of four dates.
- **No annotated wearer click** (the plan's "wearer quiet" control; 268 cues
  with no *annotated* wearer click from PRE to 2 s after the coda):
  D = 0.000, 95% [−0.061, +0.056]. Brier gain −0.002942, positive on 1 of 4
  dates. S01 is a [partial annotation](../../experiments/README.md#which-recordings-count),
  and the sensor-span checks establish sensor coverage, not complete vocal
  annotation. These cues may still contain unannotated wearer codas or clicks,
  so this subset does not show that the wearer was silent. An earlier version
  of this page called it "no wearer click".
- **Dominant date.** 2015-03-31 has 234 of 391 cues. Dropping it from
  training and testing and refitting gave gains of +0.000117, −0.002917 and
  −0.000254 (mean −0.001018, 1/3 positive), and D = +0.032, 95% [−0.056, +0.117].
- **Stricter spike (99th percentile).** Gain −0.006303 (0/4 positive).
  D = −0.082, 95% [−0.149, −0.015]: rare large spikes were *less* common
  just after the coda than just before it, mostly on 2015-03-31 (−0.154).
- **Spent dates** (trained on all four development dates, scored once):
  2015-04-01 gain +0.003215 (84 cues), 2015-04-10 +0.000529 (79 cues), with
  D = −0.018, 95% [−0.121, +0.070]. These small gains cannot reverse the
  development failure. Both dates had been used before.

### Who counted

| Step | Other-whale candidates |
| --- | ---: |
| S01 rows with role ≥ 2 on the 12 development tags listed in the plan | 1,897 |
| Sensor file not available locally (061b 871, 085a 233, 114b 22) | −1,126 |
| No unique date | 0 |
| Cross-view duplicate block | −14 |
| Outside the analysed span (106a after the suspected release) | −34 |
| Non-finite sensor value | 0 |
| Spacing (outcome windows of accepted cues may not overlap) | −332 |
| **Retained** | **391** |

**Cross-view duplicates.** 109 wearer (role 1) codas matched a wearer coda on
another tag on the same date, with the same click count and every gap within
2 ms. All are flagged on both sides: 119a and 119b 37 each, 090a and 090b 8
each, 091a 8 and 091b 11. Blocking every cue whose 30 s history or windows
contained a click of a flagged row removed **14 development cues** (7 on 090a,
7 on 090b; 403 → 391). It removed 16 transfer cues and, in the own-coda placebo,
94 cues, including the flagged rows themselves.

The spent-date transfer started from 279 candidates: 16 duplicate blocks, 100
spacing rejections, **163 retained**.

### Independent check

A separate agent wrote [sudden_move_check.py](../../experiments/sudden_move_check.py)
from the plan alone, without reading the scorer. It used its own fitting
routine (L-BFGS-B) and random seeds. It reproduced every date, flag, threshold,
exclusion count and retained cue (391 development, 163 transfer, 242 own-coda),
and every paired-contrast point estimate to four decimals (bootstrap intervals differ slightly with the seed). Its Brier gains, after its
ridge objective was aligned with the scorer's (see below), agree with the
scorer's within 0.000003 on every score (date mean −0.001343 vs −0.001344,
1/4 positive), and its rotation p was 0.704. This is a check of the calculation on the same data. It is not a
replication.

An earlier version of the check penalized `1.0 × Σ slope²`, twice the
scorer's `0.5 × 1.0 × Σ slope²` (the scorer's Newton step adds `1.0 × w` to
the gradient). The plan's "penalty 1.0" does not fix the factor of ½. With
the doubled penalty the check reported a date mean of −0.001333 and gaps of
up to 0.0005 on single dates (for example 0.000490 at the 99th percentile
on 2014-04-16). This page said they agreed "within 0.00008". That held for
the primary forecast (largest gap 0.000076) but not for the other
forecasts. The differences came from the different penalty, not from the
optimizer. With matched objectives, the remaining differences
(≤ 0.000003) are consistent with L-BFGS-B stopping on its relative-reduction
criterion. No count, contrast or scorer number changed.

### Changes after the plan

No threshold, window, feature or rule changed. After the plan commit the
scorer was corrected to take the sensor file year from the S01 date (it had
looked for a 2014 file for 100a), the omitted wearer-quiet (no annotated wearer click) forecast was added
as the plan requires, and SHA-256 values for 091a, 091b, 100a, 100b and the
S19A table were added to [inputs.sha256](../../experiments/inputs.sha256).
Each run was the same single scoring.

### Revisions after review

- **Wearer-quiet label (post hoc wording, no number changed).** The plan's
  "wearer quiet" subset is selected by the absence of *annotated* wearer
  clicks. No offline source documents complete vocal annotation for these
  tags, so the subset is now reported as "no annotated wearer click", and
  the wearer may still have vocalized. The selection rule and all numbers are
  unchanged.
- **Checker penalty.** The independent check's ridge penalty was halved to
  match the scorer's objective (see [Independent check](#independent-check)).
  This is a correction to the check, not a new analysis choice. Scorer
  results and the verdict are unchanged.

## Limits

- **Same recordings, exploratory.** All dates were used in earlier work. This
  is not a replication. Three development tags (061b, 085a, 114b) were absent,
  including the tag with the most annotated codas.
  Their S06 v2 files are in the same public archive with checksums in
  `experiments/inputs.sha256`. In the maintainer's independent review of #286,
  including them gave 949 cues on 7 dates, D −0.0105 [−0.049, +0.020] and a
  date-mean gain of −0.00045, so the verdict stays failed. These are the
  reviewer's numbers; this PR's scripts were not rerun on the larger set.
- **It does not see people who nod** (23 December 2026, [#2374](https://github.com/DenisSergeevitch/whales2human/pull/2374)). At this size and noise the same test says yes in 1% of samples of [people in meetings](../current/nod-control.md), who nod mostly while the other still speaks. So the failure here cannot rule out a weak answer or one like a nod. It does count against a frequent startle just after the coda: with a movement added after 30% of the calls the test says yes in 87% of samples. *Corrected on 24 December 2026:* this note first said that people hold still and that the failure is no evidence.
- **Sensitivity.** With 391 paired cues the interval still allows an effect
  of about +0.045 in spike probability. [#89](positive-control.md) shows how
  listener designs can miss known responses.
- **What the tag measures.** A 10 Hz accelerometer cannot distinguish a startle
  from a roll, a fluke stroke, contact with another whale or tag movement. The
  recording proves that the sound reached the tag, not that the wearer attended to it.
- **Voices.** "Another whale" pools all non-wearer roles in S01. Some
  of these may be distant or echoes. A response limited to close callers would
  be diluted.

## Cross-sensor follow-up

The [cross-sensor jerk audit](../../experiments/coda-jerk-corroboration/README.md) compared the same tag’s acceleration and magnetometer around wearer and non-wearer marks. Recovery of known implanted events fell below its planned calibration gate. The original forecast result remains in force.

## Next test

Use tags with synchronized audio at a higher accelerometer rate (≥ 50 Hz) so
a startle can be separated from strokes. Restrict to callers whose direct
path and range are established independently, for example with a second tag
on the caller. Compare codas with matched non-coda clicks from the same caller,
which keep the social context and change only the sound.
