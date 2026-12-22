# Can a whale's movement reveal that it just heard a call?

@lazarevtill with Claude Code (Claude Opus 5.5) · exploratory · 2026-12-21 ·
frozen before any coda time was aligned with a movement record

## Why turn the question around

Earlier listener tests each paired one property of a call with one response,
such as depth, pitch, turning, strokes or sudden movement. Each can miss a
response of another shape. Here we ask the reverse question. Given only how
the tag wearer moved, can we pick the moment at which another whale's coda
reached its tag from similar moments with no marked coda? If hearing a call
predicts **any** change in the measured movement, beyond the movement already
underway, that change also helps to pick the moment. One test then covers
turns, rolls, pitch, vertical speed and vigour, in either direction and at
any delay up to eight seconds.

- **Response.** Movement after the call picks its moment. The movement before
  the call does not do it as well.
- **Rival, a shared situation.** Whales call and move differently in the same
  phase. Movement before the call then picks the moment about as well.
- **No measurable response.** Neither does better than guessing, on a test
  shown to catch planted responses of a stated size.

## What we already know

These recordings are used up as unseen evidence, including the six dates of
[F04](../theories/failed/dive-state.md). We have read the results of #79,
#106, #171, #286, #391, #417 and #426 on the same tags. #286 saw more sudden
movements 4 to 6 s after a call, and #391 failed to turn that into a forecast.
We chose an eight-second window to include that delay. No result here can be
an independent replication.

## Who, when and what

- **Records.** [S19A](../SOURCES.md#s19a-retagged-deployment) coda times and
  local roles on every tag with a [S06](../SOURCES.md#s06-depth-and-posture)
  v2 movement file. Different wearers on one date are different listeners.
  Every tag of a date stays in one fold. `Whale` = 1 marks the wearer.
- **Caller and arrival.** Any coda of three or more clicks credited to a
  non-wearer (`Focal` = 0). Tag 133b has no wearer credits, so its codas only
  block quiet periods. Its first click on the wearer's own tag is time zero *s*. The
  sound reached the tag on the animal, so no travel time is needed. We
  cannot show that the whale attended to it. A wrong credit can remain.
- **Cue.** No marked coda from any voice overlaps [*s*−3, *s*), and no marked
  wearer coda starts in [*s*, *s*+8]. The second rule keeps the wearer's own
  calling out of the movement. It looks ahead, so this is a test of
  association after the call, and the same rule applies to every comparison
  moment. Later codas from other whales may follow. Going forward in time,
  keep cues whose windows [*s*−5, *s*+8] do not overlap.
- **Comparison moments.** Whole seconds away from *s*, 13 to 600 s, on the same
  tag, nearest first and earlier before later. No marked coda overlaps
  [*t*−3, *t*+8]. Depth is within the larger of 5 m and 25%. The vertical
  direction over the previous 5 s is the same (faster than 0.3 m/s down, up,
  or neither). Every moment is at least 13 s from every cue and every other
  comparison moment, so no movement is used twice. Cues take one moment each
  in turn, in time order, for eight rounds. Keep cues with at least two. An
  unmarked coda at a comparison moment weakens the contrast. It cannot create
  one.
- **Clock.** The sample at time *t* is number floor(10*t*), counting from zero.
  A coda ends at its start plus its gaps, of which the table lists at most 40.
- **Coverage.** Finite sensors over [−13, +8] s. Stop 30 s before the release
  times used in [W02](dive.py). Resample 12.5 Hz files to 10 Hz.

## Movement

All values are changes from the wearer's own previous 5 s, with four 2 s bins
after time zero.

1. Log RMS of successive differences of tag acceleration, by bin, minus its
   mean over the previous five one-second bins. Four values.
2. Log of 1° plus the whole-body rotation across each bin, scaled to one
   second, minus the same mean for the previous five seconds. Rotation is the
   angle between two orientations, so steep postures cause no trouble. Four
   values.
3. Change of vertical speed, change of pitch and the logs of 1° plus the net
   swing of the body axis and the net roll. Four values.

That gives twelve values. A response could go either way, so also take how
unusual each value is, its distance from the median of its own set. That makes
**24 measures**.

## Score

A set is one call and its comparison moments. For each measure, find the share
of comparison moments that the call outranks, counting ties as half, and
average over sets. **Guessing scores 50% on every measure.** The test statistic
is the largest distance from 50% across the 24 measures. For the null, name
one member of every set at random as the call and take the same maximum,
9,999 times. The *p* value adds one to both counts. It already accounts for
looking at 24 measures. Nothing is fitted, so there is nothing to train, tune
or leak between dates.

**Before the call.** Repeat with every clock moved 8 s earlier, so that the
"after" window ends at the first click.

## Checking sensitivity, without calls

Drop all real call moments. In each set name one comparison moment the
pretend call. Plant a response in the raw sensors of a random share of the
pretend calls, starting 0 to 3 s after time zero:

- a **turn** of 10, 20, 30 or 45° over 3 s,
- a change of **vigour** for 3 s, multiplying acceleration changes by 1.5, 2 or 3,
- one extra **tail stroke**, a pitch cycle of 5 s and 3, 6 or 10°.

Report how often the test detects each one at the 5% level when half of the
calls are answered, and the smallest share, in steps of 10%, detected in at
least 80% of 400 simulated studies. Check that
it raises a false alarm in about 5% of studies with nothing planted.
**Reference responses** are a 30° turn and a doubled vigour, in half of calls.
These numbers are committed before the real calls are scored.

## Decision

- **Candidate response** if *p* ≤ .05, the leading measure points the same way
  on at least two thirds of the dates with five or more cues, *p* ≤ .05 still
  holds without the tag with the most cues, and the leading measure is further
  from 50% after the call than before it, with a date-bootstrap 95% interval
  above zero.
- **Retired** if *p* > .05 and both reference responses are detected in at
  least 80% of simulated studies.
- **Inconclusive** otherwise.

Also report, without a vote: only codas after 5 s of quiet, the seven
development dates and the later dates separately, each date left out, and the
wearer's own codas as a comparison with a call that surely goes with
behaviour. A second implementation written from this page checks the count.

## What this cannot show

No answer about responses that start after eight seconds, about replies in
sound, or about calls inside a dense exchange. A failure bounds responses in
these 14 dates of off-Dominica recordings and in these measurements.

## Changes before any movement was scored

The first commit of this plan ranked moments with a ridge conditional logit
fitted on other dates. We replaced it with the fixed rank score above before
aligning any call with movement. By then we had only read the field names and
value ranges of one file, 061a, which has no codas in the table. It asks the same question, needs no penalty or
training split, and shows directly which measure leads. We also required an
explicit non-wearer credit, which removes 133b as a listener.

While checking the orientation convention, we rotated each file's magnetic
field into fixed axes. It pointed one way in most files (mean resultant .99 or
more) but not in 106b, 114b, 119b and 134a (.76 to .95). Their headings are
unreliable. That can hide a turn but cannot tie one to a call. We keep them,
because pitch, depth and vigour do not use the compass, and add a check
without them that has no vote.

A first calibration required 5 s of quiet and searched for comparison moments
in 13 s steps, first come, first served. It kept 67 calls and caught the
doubled vigour in 77% of studies. We compared rules on counts and planted
responses alone. On the seven development dates, 3 s of quiet with at least two
comparisons found by taking turns did best or tied (97 calls, 100% and 81% for
the two references). We froze that rule for all dates.

## Sensitivity, committed before scoring

131 calls qualify, from 20 tags on 14 dates, with 603 comparison moments. Of
2,353 non-wearer codas on tags with movement, 1,468 followed another coda
within 3 s, 277 were followed by a wearer coda within 8 s, 287 overlapped an
earlier cue, 183 had too few comparisons and 7 lacked movement. With nothing
planted the test raised a false alarm in 4.8% of 9,999 draws.

| Planted response | Detected when half of calls are answered | Smallest share detected in 80% of studies |
| --- | ---: | ---: |
| Turn 10° | 49.0% | 70% |
| Turn 20° | 99.3% | 40% |
| **Turn 30°** | **99.8%** | 30% |
| Turn 45° | 100% | 30% |
| Vigour × 1.5 | 45.8% | 70% |
| **Vigour × 2** | **90.2%** | 50% |
| Vigour × 3 | 100% | 40% |
| Tail stroke 3° | 37.5% | 80% |
| Tail stroke 6° | 89.0% | 50% |
| Tail stroke 10° | 99.8% | 40% |

Both references pass 80%, so a *p* above .05 retires the prediction. The test
is blind to answers given by fewer than about a third of listeners.

## Scored once, then these follow-ups

The frozen score came out at *p* = .0038 after the call and *p* = .0001 before
it. The leading measure was no further from 50% after than before (+.031,
95% −.073 to +.119), so the rule returns **inconclusive** and the rival
predicted the pattern better. The checks below were chosen **after** seeing
that and have no vote. They ask what the movement before the call is.

1. **Were earlier calls in the way?** The rule asks for only 3 s of quiet, so
   the eight seconds before a call can hold other codas, the wearer's own
   included. Repeat with 8 s and 13 s of quiet before calls and comparisons. If
   the signal before the call vanishes, earlier calls explain it.
2. **Did movement change when the call came?** Score each measure after the
   call minus the same measure before it. A response adds movement across the
   call. A situation already underway does not.
3. **When is the signal strongest?** Move the eight-second window from 24 s
   before to 16 s after the call, on the calls covered throughout. A flat
   profile means calls fall in restless periods. A peak before the call means
   the listener moved first. A peak after it would favour a response.
4. **Is one date behind it?** Show the leading measure before the call by date
   and without each date.
5. **The wearer's own calls**, before and after, on the same measures.
6. **How large a response could still hide?** Added after checks 1 to 5. Net
   swing and net roll are amounts, not changes, so a restless period raises
   them as much as a response would. Take the gain in score from before the
   call to after it, with a date bootstrap. Set it beside the gain that appears
   when a 30° turn or a doubled vigour is planted in half of the **real** calls.
7. **Silence first.** Added after check 6. In the main sample, a coda from
   another whale fell within the eight seconds before 45% of calls but only 6%
   of comparisons. For the wearer's own codas it was 16% against 4%. Movement
   before the call could then answer an earlier call. Repeat checks 3 and 6 on
   calls after 8 s and 13 s of quiet, where no marked coda can explain it.

8. **Calls are not independent.** Added after checks 1 to 7, during the final
   review of this page. The frozen null relabels each call on its own, but
   calls come in exchanges and an exchange may share one restless spell. That
   makes the frozen *p* values too small, and the false alarm rate above does
   not test for it. Repeat the test with all calls of a tag, then of a date,
   flipped around 50% together.

9. **The change at the call, by date, and what a test by date can see.** Added
   after an outside review of checks 1 to 8, and written down before running
   it. Check 2 is the most direct test of a change at the call, but it treated
   calls as independent. Repeat it with whole tags and whole dates flipped
   together, after 3, 8 and 13 s of quiet. If *p* by date is .05 or less at
   3 or 8 s, the page must say that something changed at the call. Then
   measure the test by date itself. Name a random comparison moment of every
   set the pretend call, as in the calibration, and report how often the test
   raises a false alarm with nothing planted, and how often it detects each
   reference response in half of the calls and in all of them. Planted
   responses are independent, so they cannot show what real clustering within
   a date does. Flipping also assumes scores symmetric around 50%, which the
   *unusual* measures only approach. The false alarm rate tests that.

10. **Does the same change survive silence?** Added after check 9 gave *p* =
    .036 by date for 3 s of quiet and .19 for 8 s. The change at 3 s is led by
    less rotation 2 to 4 s after the call. Report that one measure, by date,
    after 8 and 13 s of quiet too. Those calls are part of the same sample, so
    agreement would not be a replication. If it fades, movement tied to an
    earlier coda and dying down can explain it.

11. **Near and far comparisons.** @vezmenov rebuilt the sets from the raw
    files and [split the comparisons](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7898856670)
    at 60 s from the call. On the calls that have both kinds, the raised swing
    was small against near moments and large against far ones. We repeat that
    split here, and before looking apply it to one more measure, the change in
    rotation 2 to 4 s after the call from checks 9 and 10. If far moments
    carry that change too, a different activity state can explain it.

12. **Was anyone listening at the comparison moments?** Also raised by
    @vezmenov. Count the comparison moments that fall between the first and
    last marked coda of a recording (`REC`) on the same tag. Outside such a
    span, the table does not document that the audio was checked.

13. **A review after publication.** A separate agent was asked to break the
    result. Its main points are replayed by `--review`. The change at the call
    of checks 9 to 11 subtracts two earlier changes, so three of its four terms
    come from before the call. With the clock moved, the test of that change
    also passes at 9 of 20 other times. Most of the raised swing comes from two
    dates. Calls and comparison moments follow different rules after time zero,
    because a call may be followed by another whale's coda. The page is
    corrected, and [stillness-plan.md](stillness-plan.md) tests what is left.

## Notes after the recount

Added on 2026-12-21 after a second implementation, written from this page
alone, found the same 131 calls and 603 comparison moments. No rule or number
above changed.

- *Change of pitch* was ambiguous. The scorer uses the pitch at the end of the
  eight seconds minus the pitch at time zero. The recount subtracted the
  mean pitch of the five seconds before from the mean of the eight seconds
  after, and reached the same verdict.
- *All values are changes* is wrong for net swing and net roll. They are
  amounts of movement after time zero, with nothing subtracted. Check 6 deals
  with the consequence.
- Check 6 asked how large a response could hide. It cannot answer that. The
  turns were added to movement after real calls, which may already hold a
  response. The planted gain shows sensitivity to extra movement and sets no
  limit. That would need moments without a call, matched on the movement
  before them.
- **The scorer had a rounding error.** In an even set the two middle values are equally
  far from the median, but the subtraction could make them differ in the last digit.
  They then ranked one above the other instead of tied, in 93 of 516 cases after the
  call and 66 before it. The [finding](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7910656963)
  is by @weals-theater. The numbers above are the first ones and stay as they were. With
  the fix the false alarms stay at 4.8%, vigour × 2 is detected in 91.2% instead of
  90.2%, and the score after the call is 61.70% (*p* = .0041) instead of 61.77%
  (.0038). By whole dates it is *p* = .106 instead of .102. The score before the call
  and every decision stay. The recount had tied these values from the start.
- *Net roll* was never defined, as a [later review](https://github.com/DenisSergeevitch/whales2human/pull/429#pullrequestreview-6434886321)
  noted. A posture is heading, then minus pitch, then roll (Rz·Ry(−pitch)·Rx).
  Net roll is the size of the turn about the body's own axis in the rotation from
  the first posture to the last. The `--orientation` run tests the sign.
  It also shows two other readings. The plain difference of roll angles changes
  nothing by whole dates (*p* = .11 after the call). The turn about a fixed compass
  axis gives *p* = .008 after the call and .004 before it, so with that reading the
  prediction would stay inconclusive by whole dates. The scorer has used the body
  axis since the first run.
- The quiet time before a call went from 5 s to 3 s during calibration, as told
  above. That choice saw counts and planted responses, no score.
- "Its first click" under *Caller and arrival* means the first click of the
  caller's coda, not of a coda on 133b.
