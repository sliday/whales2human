# Does a whale turn after its own coda? (caller-own-turn)

**Status: open, inconclusive.** Stage 3 (Caller). Owner @aklto with Claude Code.
This is a planned sensitivity check on reused later dates, not a held test
([why](#why-this-is-not-a-held-test)). The rule frozen on seven development
dates gained +2.83 deg² on 3 of 4 scored later dates, but the rotation null
gave p = .126. One tag (115b), one coda train on one descent, carried most of
the gain, and much of it is a level effect: the rival underpredicts all
turning there, and randomly placed labels earn +1.02 of the +2.83. A
level-free contrast added post hoc gives +3.71° with rotation p = .26, and
+0.91° without 115b. A coda the wearer made 10 to 15 s *later* (placebo)
gained about as much as the real coda (+3.57 against +2.83). No lead of the
call over the turn was shown.

*Replaced after independent review:* "The rule frozen on seven development
dates did **not** pass the 'held' check on the later dates." The later dates
could not give a held test.

## The question

When the tag wearer starts a coda, does its heading change more over the
next 10 s than its own prior turning, roll, pitch, depth, vertical speed,
recent calling, bout activity and elapsed bout time predict? The
[plan](../../experiments/caller-own-turn-plan.md) was committed before any score.
The [development choice](../../experiments/caller-own-turn-dev.md) between "any
own coda" (C1) and "own coda with a fast W02 opening" (C2) was then frozen,
before any later date was loaded (by commit order).

Data: Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) coda
times and `Focal` credits, and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 heading, pitch, roll and depth for the same tags.

## Why this is not a held test

The plan called the dates from 2015-04-01 on "held out" and aimed at Stage 3
"held". After independent review we read the test as a sensitivity check,
planned in advance, on reused dates. This reading departs from the frozen
plan, which stays unchanged. The scripts still call these dates "held".

- The [date rules](../../experiments/README.md#which-recordings-count) say these
  dates have already been scored and cannot provide another unseen test.
  2016-04-12 (sw103a) is not on that list, but earlier studies used it, and it
  has no cue point here. [#876](https://github.com/DenisSergeevitch/whales2human/pull/876) ruled the
  same for an earlier test on them ([dive](../../discoveries/dive.md)): a
  sensitivity check, not a held test.
- The plan's expected direction came from [heard-call](heard-call.md)'s
  own-coda result (more body-axis swing around the wearer's own codas, 66.7%
  after and 68.4% before), which pooled all 14 dates, these included.

So even a pass under the plan's thresholds would not have moved the progress
bar. The dates were held out of fitting, not unseen.

## Result

| Step | Dates | Points (cue +) | Result |
| --- | --- | --- | --- |
| Development, leave one date out | 7 | 2,149 (633) | C1 +0.129 deg², 5/7 dates; C2 −4.61 (2 scored dates). C1 frozen. |
| Later dates (the plan's held-out split), frozen development models | 4 scored of 6 with points | 264 (51) | **+2.83 deg², 3/4 dates** |
| Rotation null, 999 draws | same | | null mean +0.82, 95th pct +3.62, **p = .126** |
| Future placebo (own coda in t+10…t+15 s) | same | | **+3.57** (larger than the real +2.83) |
| Level-free contrast (post hoc after independent review), 999 draws | same | | **+3.71°**, null mean +0.46, **p = .260** |

Gain = mean squared error of the rival minus that of rival + cue, on 10 s
net heading change in degrees (later mean 13.2°). Per later date: 2015-04-01
−0.78, 2015-04-10 +0.11, 2016-04-24 +10.15 (115b, 7 cue points), 2016-05-13
+1.84 (7 cue points). Without 2016-04-24 the mean gain is +0.39 (2/3).

Plan verdict: **INCONCLUSIVE** (gain > 0 but p between .05 and .20). The
placebo condition (placebo < half the real gain) also failed. An independent
recount ([check script](../../experiments/caller_own_turn_check.py), separate
code with pandas and a different rotation generator) gives the same points,
gains and placebo, rotation p = .120, and the same verdict.

**Reading** (wording corrected after review). No lead of the call over the
turn was shown. The future placebo gained about as much as the real cue
(+3.57 against +2.83, with no uncertainty on the difference). Of the summed
placebo-minus-real difference (+2.96 over four dates, mean 0.74), 2015-04-01
gives +1.81 (61%), 115b +1.07 (36%) and 2015-04-10 +0.70; the placebo was
lower than the real cue only on 2016-05-13 (−0.62). *Replaced after
independent review:* "Most of the 0.74 gap comes from 115b." So the data
cannot tell calling-then-turning from calling and turning that merely
co-occur within restless vocal periods, the strongest rival in the plan.
Descriptively, mean turn after an own coda was larger than without one on all
four scored dates (for example 7.7° against 4.7° on 2015-04-01). Most of that
difference is already in the rival. The 3/4 sign count includes 2015-04-10
at +0.11, which is effectively zero.

## A level effect (post hoc, after independent review)

[`caller_own_turn_review.py`](../../experiments/caller_own_turn_review.py)
([output](../../experiments/caller-own-turn-review-output.txt), R1). The
development-fitted rival underpredicts turning on 115b by 22.6° on average.
There, any label with a positive coefficient lowers the error, wherever it
sits. Placing the same number of cue labels at random among a date's points
(2,000 draws) shows how much gain a label earns from the level alone.

| Later date | Rival residual, all / cue / non-cue (°) | Gain (deg²) | Random-label gain | Contrast, cue − non-cue (°) |
| --- | --- | ---: | ---: | ---: |
| 2015-04-01 | −1.5 / −2.6 / −1.2 | −0.78 | −0.28 | −1.38 |
| 2015-04-10 | −2.3 / −1.9 / −2.4 | +0.11 | −0.52 | +0.49 |
| 2016-04-24 (115b) | +22.6 / +33.0 / +21.0 | +10.15 | +5.77 | +12.09 |
| 2016-05-13 | −0.3 / +2.0 / −1.7 | +1.84 | −0.87 | +3.62 |
| **Mean** | | **+2.83** | **+1.02** | **+3.71** |

Random labels give +5.77 of 115b's +10.15 and +1.02 of the +2.83 mean, which
is why the rotation null centres above zero (+0.82). The contrast is free
of the level: within each date it compares the rival's residual on cue points
with that on non-cue points. Its equal-date mean is +3.71° (rotation null with
the scorer's scheme, 999 draws: mean +0.46, 95th percentile +9.58, p = .260).
Without 115b it is +0.91° (2 of 3 dates positive). The reviewer's separate
code gave similar values (random labels +1.08, contrast p = .284). This
statistic was chosen after the result and is not a plan criterion.

## Post hoc checks (after the result and after review; verdict unchanged)

[`caller_own_turn_posthoc.py`](../../experiments/caller_own_turn_posthoc.py)
refits on development points and scores the later dates with 499 rotations.
The reference rerun gives +2.83, p = .134.

| Check | Later gain (deg²) | Scored dates positive | Rotation p |
| --- | ---: | ---: | ---: |
| P1 Drop the 102 own codas annotated on both tags of a pair at a shared clock offset (090a/b 8 pairs, 091a/b 6, 119a/b 37; no later cue point changes) | +3.60 | 2/4 | .144 |
| P2 Rival also gets surface indicators (depth < 2 m, < 10 m) | +1.55 | 3/4 | .156 |
| P3 Abstain on steep pitch in the past 21 s only, not in the outcome window | +2.33 | 3/4 | .134 |

*Replaced after independent review:* P1 "Drop the 109 own codas
double-credited across paired tags". The first rule matched codas by shape
alone, with no time condition. On 091a/b only 6 of its 11 matches sit at the
pair-clock offset (about −2000.2 s); the other five lie hours apart (−9,320 to
+20,190 s) and are not copies. With the shared-offset rule of
[companion-regular](companion-regular.md), 102 codas are flagged. None of the
7 dropped codas falls within 60 s before a scored point, so the gains are unchanged
([review script](../../experiments/caller_own_turn_review.py) R5: +3.60, 2/4,
p = .127 with 999 draws).

No later tag has 120 s or less of covered time, so the null rotated every tag
(P4).

**What P2 removes** (R3). 115b supplies 84% of the summed per-date drop (4.31
of 5.13). None of its points is shallower than 49 m, so the surface
indicators are constant there. Its drop comes from refitting on the
development dates, where the cue coefficient falls from +1.43° to +1.00° once
the indicators are added. It is not surface state on later cue points.
*Replaced after independent review:* "Surface state takes about half of the
gain (P2), which supports the co-occurrence reading."

## Limits

- **Tiny later sample.** 264 later points from 8 tags, 51 with the cue (6 tags
  on the 4 scored dates). Most grid times were steep (|pitch| > 60°, heading
  undefined) and abstained: 778 later, 1,041 development. sw097a had no usable
  point and sw133b no own coda.
- **Reused dates.** The later dates were spent in other studies (W02 later
  dates, F04, heard-call), and the expected direction came from a result
  pooled over all 14 dates. This is a sensitivity check, not a held test or a
  replication. It could pass neither "held" nor "transferred".
- **One descent carries the mean.** All 50 points of 115b (2016-04-24) lie at
  49–275 m (median 165 m), pitch −7° to −39°, 50–295 s after tag-on, all
  descending, in the first dive after tagging (to 695 m). Its 7 own codas form
  one train 67–101 s after tag-on, at 67–100 m. So the dominant date is one
  coda train on one descent. Turning there is large (mean 40.8° per 10 s,
  against 6.7° on the other later tags) and the rival underpredicts it. A
  response to tagging, or the tag settling on the body in the first minutes,
  explains that as well as calling does (R2). *Replaced after independent
  review:* "Heading near the surface. 115b's errors are large (rival MSE 1,201
  deg²). Heading at the surface can swing with rolling". No 115b point is near
  the surface.
- **Same whales.** TBB (091a, 097a), SOPH (100b) and JOCASTA (133a) also wear
  development tags. Dropping those later tags leaves +6.00 on 2 dates. That
  rests on 115b and 134a alone.
- **Credits.** `Focal` = 1 can be wrong. On 29 of the 51 later cue points (57%) a
  heard coda starts within 1 s of the cue coda, so those cue points sit in
  overlapping exchanges where credit is least certain. Dropping them leaves
  one scored date (+0.62), too few for the plan rule. Codas annotated on both
  tags of a pair were not excluded in the plan (see P1).
- **Abstention looks ahead.** The planned gate drops points with |pitch| > 60°
  anywhere in (t − 21, t + 10], including the outcome window. The result holds
  only for moments that stay level for the next 10 s. A past-only gate (P3)
  gives a similar result. (The plan said t − 20; the code reads from t − 21.)
- **The null does not preserve state.** On the three scored dates other than
  2016-04-24, 43 of 44 cue points lie shallower than 10 m, and rotated codas
  can land at depth, where turns are usually small. On 115b every point is at
  depth. P2 is a partial check. A null matched on depth and pitch was not run.
- **Tag shaking.** Sound production could disturb heading. The cue coda falls
  inside the 1 s window that defines h(t). This was not tested.
- **Recount scope.** The recount was written after the result. It
  reimplements the same design to check the code: points, gains, placebo,
  rotation and verdict. It does not redo the C1/C2 selection or the
  sensitivities. S06 checksums were added to it after review.
- **Timeline.** The first four commits (plan, freeze, result, first post hoc)
  carry timestamps within 11 minutes of each other. Git records their order, not
  when anything was run. Nothing in the repository can prove that no
  later-date run happened before the freeze.
- **Overlap.** Outcome windows of adjacent grid points overlap (10 s on a
  5 s grid). The date is the scoring unit, and the null moves whole own-coda
  trains within a tag.

## Related work

- [#1537](https://github.com/DenisSergeevitch/whales2human/pull/1537) (open):
  a steady beat of codas from another whale and the wearer's next rotation,
  scored by squared error against a movement forecast on six later dates. It
  is the closest design. There the codas are heard; here they are the
  wearer's own.
- A sibling study by the same owner, submitted as a separate PR, asks whether
  the wearer turns more after its own coda goes unanswered, on two-tag pairs
  with a shared clock, including 091a/b (2015-04-01).
- Listed in the plan: #567 (tempo and the receiver's banking), #1572 (one coda
  and the caller's current depth state), #1590 (own surface opening and the
  next dive), #576 (buzz lane), #79, #1454, #1163, #32 (listener or calf turns
  and rolls).

## Next test

The call-specific question needs moments when calling *begins* after a quiet
period with the posture held level. One way is the first own coda after
≥ 60 s of the wearer's silence, against matched quiet moments with the same
prior turning. Score it on recordings not yet used, with a pre-declared future
placebo and a level-free score, and leave out the first minutes after tagging.
No public collection now pairs caller-credited codas with heading on new
encounters (see [SOURCES](../../SOURCES.md)). This stays open until one does.
