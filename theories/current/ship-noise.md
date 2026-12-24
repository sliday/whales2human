# Does ship noise loosen the timing between two callers?

T-477 · [#477](https://github.com/DenisSergeevitch/whales2human/pull/477) · @gulldan · 2026-12-21 · exploratory, reused recordings

**Inconclusive. Both differences point the way a hearing explanation
predicts, and neither clears the planned bar.** Codas in a bout overlap
more than chance and follow each other after a short pause less than
chance. During bouts that Diamant and colleagues labelled as ship noise
both departures were smaller. The turn deficit went from −0.138 to −0.072
per consecutive pair and the overlap excess from +0.080 to +0.051. Rotating
the noise labels along each date's bouts gave differences that large in
15% and 18% of draws. The plan needed 2.5%. Numbers on this page are from
the run [corrected after review](#changes-after-review).

[Plan, written before the scorer](../../experiments/ship-noise-plan.md) ·
[script](../../experiments/ship_noise.py) ·
[replay](../../experiments/README.md#ship-noise-and-two-callers) ·
sources [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S82R](../../SOURCES.md#s82r-recording-identifiers)

Related work, found after the plan was committed:
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124), since merged as
[the reply gap](reply-gap.md), and the open
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104) establish
the turn deficit and the overlap excess with a within-whale interval null
and bout-level rotations. [#345](https://github.com/DenisSergeevitch/whales2human/pull/345),
since merged as [the label audit](ship-noise-vowel-audit.md),
audits the same noise labels against depth. This page adds one thing: the
comparison of those two timing scores between noise and quiet bouts.

## Why this test

Most listener tests here compare a cue with the listener's own history and
lose. A shared state that drives both whales is the standing rival, and no
amount of history fully removes it. Ship noise comes from outside the
animals. If each whale times its codas against what it hears, masking
should weaken the timing between them. If both follow a shared state or
their own rhythm, masking changes nothing once each whale's own rate and
coda durations are held fixed.

## What was counted

- **Tables.** The retagged Dominica table of Assayag et al. joined to the
  ship-noise table of Diamant et al. on the coda number. 1,369 rows joined
  and every joined duration agreed within 1 ms. 1,338 carry a noise label
  of 0 or 1.
- **One tag per date**, the one with the most labelled codas: 13 dates.
- **Bout.** Codas of one tag and one `REC` whose starts are at most 60 s
  apart, with at least 6 codas and 2 `Whale` labels. Quiet if every
  labelled coda in it is 0, noise if every one is 1.
- **Events.** Consecutive starts by different labels. Overlap: the later
  coda starts before the earlier one ends. Turn: it starts 0–2 s after.
- **Chance.** 500 surrogates per bout that permute each label's own
  start-to-start intervals and durations.

Of 151 bouts, 55 were too short or had one label, 11 had both noise labels
and 10 had no labelled coda. 75 were scored.

| | Bouts | Dates | Pairs | Overlaps vs expected | Excess | Turns vs expected | Excess |
| --- | ---: | ---: | ---: | --- | ---: | --- | ---: |
| Quiet | 49 | 10 | 1,174 | 336 vs 242.3 | +0.080 | 176 vs 338.3 | −0.138 |
| Noise | 26 | 10 | 379 | 86 vs 66.7 | +0.051 | 64 vs 91.4 | −0.072 |

| Score | Noise minus quiet | Rotation tail, predicted side | Tail under the plan's non-zero rule | Date bootstrap 95% | Leave one date out |
| --- | ---: | ---: | ---: | --- | --- |
| Overlap excess | −0.029 | 0.182 | 0.163 | −0.058 to −0.003 | −0.036 to −0.022 |
| Turn excess | +0.066 | 0.146 | 0.120 | +0.024 to +0.127 | +0.050 to +0.087 |

The bootstrap intervals exclude zero and the label rotation does not. The
rotation is the planned test. It keeps ship passes as runs, and with 26
noise bouts in a handful of runs it has little room.

## By date

Seven dates have both conditions.

| Date | Tag | Quiet bouts / pairs | Noise bouts / pairs | Overlap difference | Turn difference |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 2 / 40 | 2 / 47 | +0.010 | −0.043 |
| 2014-04-29 | sw119a | 1 / 24 | 1 / 20 | −0.015 | +0.013 |
| 2015-03-02 | sw061b | 10 / 392 | 4 / 70 | −0.062 | +0.026 |
| 2015-03-31 | sw090a | 12 / 200 | 2 / 11 | −0.045 | +0.157 |
| 2015-04-01 | sw091b | 2 / 36 | 4 / 52 | −0.072 | +0.080 |
| 2015-04-10 | sw100b | 1 / 47 | 4 / 55 | −0.025 | +0.146 |
| 2016-04-12 | sw103a | 4 / 65 | 3 / 30 | +0.060 | +0.024 |

The turn difference is positive on six of seven and the overlap difference
negative on five. **Counterexamples:** 16 April 2014 runs against the
prediction on both scores and 12 April 2016 on overlap. Six dates have one
condition only (sw114b, sw097a and sw115b noise, sw078a, sw085a and sw134a
quiet) and enter only the pooled score.

## What weakens it

- **Depth, the strongest rival and unresolved here.**
  [#345](https://github.com/DenisSergeevitch/whales2human/pull/345) reports
  that codas labelled as noise were made about 5.2 times deeper and with
  4.3 times the vertical speed of quiet ones. Noise against quiet is then
  partly diving against surface bouts. Whales that are descending may
  time codas differently for reasons that have nothing to do with
  hearing. I did not know this when I wrote the plan, and this test does
  not separate the two. *Later:* [T-2495](ship-noise-classifier.md) finds
  that depth and speed together may also explain how a classifier tells
  the marked codas.
- **Coverage.** The share of non-focal codas is the same, 0.560 in both.
  But noise bouts hold fewer labels (2.23 against 2.86) and fewer codas
  (15.6 against 25.0). If noise hides distant callers from the annotator,
  the remaining pairs are a different mix, and the pattern could weaken
  with no change in behaviour.
- **Own calling.** Mean coda duration is 0.750 s in noise and 0.991 s in
  quiet, in line with Diamant et al. The surrogates keep durations, so the
  expected counts already fall. The score is the departure from them.
- **Fragile to the bout rule.** With a 30 s gap the differences shrink to
  −0.010 and +0.035 (tails 0.47 and 0.42). With 120 s they stay at −0.031
  and +0.063 (0.19 and 0.23).
- **Window.** A 1 s turn window gives +0.053 with tail 0.048, a 3 s window
  +0.034 with 0.26. These were sensitivity checks, not the verdict. Under
  the plan's non-zero rule the 1 s tail read 0.011, which the corrected
  rotation does not support.
- **All 21 labelled tags**, labels rotated within tag: −0.015 (0.19) and
  +0.056 (0.093). Second tags on a date can be views of the same exchange.
- **Credits.** `Whale` labels are local and unverified
  ([T-297](pair-range.md)). The comparison assumes the same credit error
  in both conditions.
- **Seen before the plan.** A pilot with `REC` as the unit gave +0.065 for
  turns with a shuffle tail of 0.088. The plan records it.

## What would move it

First, repeat the comparison within depth strata using the
[S06](../../SOURCES.md#s06-depth-and-posture) pressure records, so that
noise and quiet bouts are matched on the wearer's depth and vertical
speed. If the difference disappears there, depth explains it. A noise
label also does not say how loud the ship was at either whale. Beyond
that, the decisive data are a received noise level per bout and more ship
passes on dates with a quiet stretch on the same tag. The prediction to freeze
before then: the turn deficit shrinks with received level within a date,
with the same surrogates and label rotation. A listener forecast should
follow. If a partner's coda helps predict the next start in quiet and not
in noise, shared state is a poor explanation.

An independent recount of bouts, codas, pairs, overlaps and turns in pandas
matched the script on both conditions.

## Changes after review

The first two follow the [automated review of this PR](https://github.com/DenisSergeevitch/whales2human/pull/477#pullrequestreview-6436065768), the last the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/477#pullrequestreview-6453448971), which recomputed the corrected numbers with separate code. The verdict did not change.

- **Rotation null.** The plan rotated each date's labels by a non-zero
  offset. That leaves out every joint rotation in which some date stays
  as observed, so the tail comes out too small. On a made-up case of five
  dates with two bouts each it gave 0.0001 where the exact value is 1/32.
  The script now draws every offset, zero included, and prints the
  plan's version beside it. The tails rose from 0.163 to 0.182 for overlap
  and from 0.120 to 0.146 for turns.
- **Repeatable draws.** The surrogates used the caller labels in the order
  of a Python set, which changes from run to run, so the same seed gave
  slightly different expected counts. The labels are now sorted, and two
  fresh runs print identical output.
- **First version, kept for the record.** Quiet 336 vs 242.9 and 176 vs
  337.0. Differences −0.028 (tail 0.162) and +0.065 (tail 0.120). Bootstrap
  −0.058 to −0.002 and +0.024 to +0.125. The noise row and all counts of
  bouts, pairs, overlaps and turns are unchanged.
- **Index row, 2026-12-22.** The row for this page in the
  [index of current theories](README.md) still gave the first version's
  tails, 0.12 and 0.16. It now gives 0.15 and 0.18 and says that the
  planned bar of 0.025 was not reached. No number on this page changed.
