# Next buzz · T-590's click-rate cue and the wait to the caller's next buzz

@aklto with Claude Code (Opus 5.5) · 22 December 2026, revised 23 December
2026 after independent review · [#1939](https://github.com/DenisSergeevitch/whales2human/pull/1939) ·
[Plan](../../experiments/next-buzz-plan.md) · [Development choice](../../experiments/next-buzz-dev.md)
· [Held-out output and checks](../../experiments/next-buzz-results.md)
· [Replay](../../experiments/README.md#a-buzz-and-the-callers-next-buzz)

**A re-test of [T-590](tempo-pause.md)'s cue on a longer wait. It held on
the 9 CETI 2024 tags that could be scored. Exploratory, no stage change.**
A feeding buzz is a rapid click series made while a sperm whale closes on
possible prey. T-590 found that a buzz with a faster median click rate is
followed by a slightly shorter pause before the next echolocation train.
Here the same cue, the same release and the same split (fit on Dominica
2014–18 DSWP tags, score on Project CETI 2024 tags) forecast a longer
interval: from a buzz's end to the start of the same whale's **next listed
buzz** in that dive (median 91 s, mean 125 s). The rival held depth,
vertical motion, buzzes so far, elapsed time and the whale's own previous
wait. The frozen rule lowered log error on all 9 scorable tags (gain
+0.0385, tag bootstrap +0.0209 to +0.0634, permutation p 0.001).

**Up front: a third of the scorable CETI rows are not in that test.** Of
312 CETI rows with a listed next buzz, 100 come from three tags (U002,
U003, U007) without movement data. The rival needs depth, so it cannot
score them. [T-1176](../failed/last-buzz.md) had already listed these three
tags as lacking movement data
([replay notes](../../experiments/README.md#last-buzz-of-the-dive)). The
plan's list of data already examined does not say so. With all 12 tags and
a rival without movement (order, elapsed time, previous wait), the gain is
+0.0218 with an interval from −0.0044 to +0.0550. That fails the plan's
second criterion. This check was run after the verdict.

**What it is.** A held exploratory result on the annotated sound sequence.
It asks for no stage change. A buzz is a biosonar sound, not a call.
"The next listed buzz" is a property of the annotation, closer to Stage 2
than to something the caller does
([#1176](https://github.com/DenisSergeevitch/whales2human/pull/1176),
[T-1176 scope](../failed/last-buzz.md)). T-590, with the same cue and split,
held on 9 of 10 tags and asked for no stage change either. The frozen plan
named the Stage 3 *held* check as its target; that claim is withdrawn, and
the maintainer may decide otherwise. This result says nothing about another
whale, prey capture or meaning.

## What repeats T-590 and what is new

| | [T-590](tempo-pause.md) | This page |
| --- | --- | --- |
| Data and split | Zaffina et al. release, fit on DSWP 2014–18, score on CETI 2024 | Same |
| Held-out rows | 227 buzzes, 19 dives, 10 tags | 212 buzzes, 18 dives, 9 tags, mostly the same rows |
| Cue | Log median click rate | Median click rate, picked from five candidates by a rule in the plan, on DSWP only |
| Outcome | Last click to the next echolocation train, seconds | Buzz end to the next listed buzz, median 91 s. T-590's pause is a median 3.3% of it |
| Rival | Duration, depth, vertical velocity before, order | Order, depth, vertical velocity before and during, elapsed time, previous wait |
| Direction | Faster, shorter pause | Faster, sooner next buzz |
| Result | 9 of 10 tags, within-dive rotation p 0.0016 | 9 of 9 tags, within-dive rotation p 0.0005 (post hoc) |

New here: the outcome is about 30 times longer than T-590's pause. The
rival includes the whale's own buzz timing (previous wait, elapsed time,
order). The cue was picked by a fixed rule. What repeats: the cue, its
direction, the release, the split and most of the held-out rows. T-590's
direction on these CETI rows was public before the plan.

## The test

Data: [Zaffina et al. derived buzz tables](../../SOURCES.md#s590z-dominica-feeding-buzzes)
(DSWP 2014–18 and Project CETI 2024, release `8ae26d8`). At a buzz's last
click, forecast `log` seconds to the start of the same tag wearer's next
listed buzz in the same dive. Score only when such a buzz is listed.

- **Rival R:** log order in dive, mean depth, vertical velocity before and
  vertical speed during the buzz, log time since the dive's first buzz, the
  previous wait (with a first-buzz flag). Ridge regression, each whale
  weighted equally.
- **Cue:** chosen on DSWP alone by a rule fixed in the plan. Of five sound
  features, only median click rate gained on at least 60% of whales
  leave-one-whale-out (+0.0102, 12/20). The literature favourite, ramp-up
  duration, lost. The DSWP fit (−0.10 log s per SD) was frozen.
- **Pass rule:** tag-mean gain > 0, tag-bootstrap lower bound > 0, ≥ 60%
  of tags positive and within-tag permutation p < 0.05.
- **Order of work.** Git shows the order of the commits only: the plan,
  86 s later the 260-line scorer with the development output, then 3.5
  minutes later the test output. It cannot show when anything was run.
- **Plan and code differ in one place.** The plan says the DSWP
  sensitivity adds `buzz_start_s` as time since the dive's start. The
  scorer uses `buzz_end_s`. That sensitivity was printed on development
  data only and did not choose the cue.

| CETI 2024 held out | Value |
| --- | --- |
| Buzz ends scored (tags, dives) | 212 (9, 18) |
| Mean squared log error, R → R + rate | 0.6005 → 0.5619 |
| Gain (95% tag bootstrap) | +0.0385 (+0.0209 to +0.0634) |
| Tags improved | 9 / 9 |
| Within-tag permutation | p = 0.001 |
| Mean absolute error | 70.0 → 68.2 s |
| Drop any one tag | +0.0277 to +0.0417 |

Exclusions, of 336 CETI buzzes: 24 last buzzes with no listed successor,
and 100 buzzes from three tags with no movement data. Ten of the 13 CETI
tags have movement data. One of them, U006, has a single buzz and no next
buzz, so 9 tags remain.

## What could explain it instead

These checks were added after the verdict.

- **Dive phase or patch.** Shuffling the rate among buzzes of the same dive
  never matched the gain (p = 0.001). After the independent review we also
  rotated each dive's run of rates in order, the null that
  [T-1400](buzz-tempo-transfer.md) used. Off Norway, T-1400's rate–pause
  links failed it (p 0.92 and 0.95), and T-1400 read them as state shared
  across dives rather than a link from one buzz to its pause. Here it gives
  p = 0.0005 (2,000 rotations). The next buzz's rate
  in place of the buzz's own adds nothing (−0.0011, 5 of 9 tags), although
  the two correlate (0.37). The own rate still helps beyond the previous
  buzz's rate (+0.0348, 9/9, 194 buzz ends). This argues against a slow
  state of the dive. It cannot exclude something that changes from one buzz
  to the next, such as the prey at that moment.
- **The pause after the buzz.** T-590's pause is a median of 3.3% of the
  wait, too short to produce this gain. Removing it left +0.038 (9/9), and
  adding it to the rival left +0.030. This shows the pause is too small to
  matter. It does not test the pause mechanism.
- **Missed buzzes.** A next buzz missed by the annotators would lengthen
  the wait. Keeping only waits up to 120, 180 or 300 s left +0.052, +0.040
  and +0.042, all with intervals above zero. Only an audit of the audio
  could rule this out completely.
- **Outcome definition.** The release does not define
  `time_to_next_buzz_s` in the files we read. The plan took it as
  start-to-start because no CETI value falls below its buzz's duration and
  the lowest values look like DSWP start-to-start. That check cannot tell
  the two readings apart. In random sets of 312 DSWP pairs, end-to-start
  waits show none below the duration in 42% of draws, a lowest value of at
  least 8.17 s in 68%, and both in 32%. Read as end-to-start, the frozen
  models still give +0.0328 (9/9, +0.0156 to +0.0550), or +0.0323 (9/9)
  with previous wait and elapsed time rebuilt the same way. Taken as
  start-to-start and fitted on CETI with duration in the rival, the gain is
  +0.051 (8/9).
- **Tactic.** Adding 3-D speed, duration and ramp-up left +0.037, 9/9.
- **Collection shift.** Refitting both models on CETI alone, leaving out one
  tag at a time, kept the gain (+0.055, 8/9).

## Limits

- **Counterexample.** On the three CETI tags without movement data, with a
  rival of order, elapsed time and previous wait only, the cue lost
  (−0.024, 1 of 3 tags). Including them, that acoustic-only gain is +0.022
  with an interval that includes zero, a fail of the plan's second
  criterion. Those three tags have slower clicks (median 49.6 Hz) and later
  buzzes in the dive. The release does not say why they lack movement data.
- **Weak development effect.** On DSWP the gain was +0.010, positive on
  12 of 20 whales (exactly the selection threshold), with an interval that
  includes zero. The held-out gain is about four times larger, and we
  cannot explain why.
- **Same population, earlier use.** Both collections are off Dominica, and
  repeat animals cannot be excluded across years. The CETI rows were used
  before for other endpoints, including T-590's pause, which shares this
  cue and direction. The rule was still chosen on DSWP only.
- **Units.** Nine tags in 2024 with unknown dates and groups. Buzzes within
  a dive are serially dependent. The bootstrap resamples tags, not buzzes.
- **Small effect.** Log error falls 6.4%. Mean absolute error falls 1.8 s
  on waits with a median of 91 s, and rises on two tags.
- **A listed buzz is not a catch.** A missing listing is not silence, and
  click rate is not a measure of prey.

**Next:** test the frozen DSWP rule on a buzz collection from another
population with depth and buzz timing for every tag (for example Norway or
the Gulf of Mexico). Find out why U002, U003 and U007 lack movement data.

## Replaced after independent review

- Replaced: the page sat in `discoveries/` as "A faster buzz, a sooner next
  buzz", headed "Held on later tags", and the records claimed the Stage 3
  *held* check (Caller 1 → 2 of 4). Now a current theory, no stage change.
- Replaced: "9 of the 9 Project CETI 2024 tags with movement data (12 tags
  have a scored next buzz)". Ten tags have movement data. U006 has one buzz
  and no next buzz, so 9 could be scored.
- Replaced: "The definition check shows `time_to_next_buzz_s` is
  start-to-start" (plan and records). The check does not discriminate; the
  result holds under both readings.
- Replaced (PR text): "waits of about a minute". The median is 91.0 s, the
  mean 124.7 s.
- Replaced (PR text): #1400, #1596 and #1010 called open. All three are
  merged.
