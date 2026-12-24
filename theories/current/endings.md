# T03 · Who decided that the call ended?

**Question.** Does the slowdown in [W01](../../discoveries/closing.md) predict a genuine ending, or does it partly anticipate how researchers draw a boundary around a run of clicks?

This is a good first project for someone who has access to a new, independently annotated collection. The [fourth-click result](../../discoveries/fourth-click.md) is vulnerable to the same problem when two voices overlap.

The [May waveform audit](may-boundaries.md) found no clear contradiction but missed one of three marked continuations in matched windows. The boundary question remains open.

The [W01 advance-warning sensitivity](w01-tail-omission.md) finds that at least 41 of 354 targeted Pacific endpoint corrections would erase its difference from Dominica. The calculation uses spent date summaries. Continuous audio is needed to measure omitted marks.

The [closing-gap voice check](closing-voice.md) asked whether the clicks that follow a W01 closing gap, from one to fourteen per valid event here (twenty in one excluded event), carry the caller's own pulse spacing or a companion's. None of 30 valid focal events and 1 of 17 non-focal events showed a tail more than 0.10 ms from the caller. That is inconclusive: at least one companion lies within 0.10 ms of the caller's pulse spacing in 26 of the 30 focal events, and none is separable in 20, so a companion's click could pass unnoticed. The question needs a cue that separates same-sized companions, such as per-click level or angle of arrival.

[Moving the boundary](moved-boundary.md) in [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107) rejoined rows less than 600 ms apart on the old recordings. W01 kept most of its Dominica advantage, but the test gives no verdict. Clicks that nobody marked remain untested there. [The sound of 16 endings](ending-sound.md) holds two. [Listening past the end](post-ending-audio.md) in [PR #619](https://github.com/DenisSergeevitch/whales2human/pull/619) found no peak passing the similarity rule after any of 18 matched W01 forecasts in WhAM audio (0.00 expected). On those clips the rule recovered known clicks in only 13 of 18. That is two short of the frozen minimum, so again no verdict.

In [T-38](../failed/sixth-click.md), a sixth mark in the preceding voice did not reliably improve forecasts of a sixth in the next one. Both outcomes depended on where the annotations stopped. That leaves the independent check below open.

On the S62R remote audio, a pulse-interval test of whether [7-click rows are merged calls](remote-sevens.md) left 7 of 9 W04 sharp sevens unresolved. One row showed a pulse-interval break after click 4, but it overlaps another annotated row. One row read as a single source.

A [one-click omission replay](../failed/w04-first-mark.md) created two new sharp sevens in the Pacific catalogue. Neither had a qualifying mild peer under intact or first-click-deleted readings. Real boundary errors remain unresolved.

The same sheets hold 162 seven-click rows (155 without the repeats of two second annotation passes) and no eights. [A seven-click ceiling?](seven-ceiling.md) On the audio, an unannotated click with the row's pulse interval followed 28 of 92 sevens and 31 of 83 sixes, and was at least as common before the first click. The frozen verdict is inconclusive (D −0.069, 95% −0.20 to +0.31). The test has little power. Post hoc, the matches on both sides often keep the row's rhythm, so comparing after with before cannot separate a cut train from a same-rhythm copy. Whether sevens are cut, or long codas were dropped whole, remains open.

## Proposed test

Use the [100 ms rule](../../discoveries/closing.md#try-it-by-ear-or-by-hand) unchanged. Find a separate recording with enough sound after the supposed ending to establish whether another click belongs to the same train. Keep a second annotator blind to the rule and existing boundary. Record uncertainty, overlap and plausible echoes. If a click cannot be assigned, show the range of scores over the plausible readings.

Compare with calls at the same click number, elapsed time and initial pace. Repeat the comparison leaving out sequences whose available recording length forces a success. Report eligible starts, abstentions, scored forecasts, matched cases and independent dates. A large raw fraction can be uninformative if the comparison calls also stop.

**What would change our minds?** Losing the advantage over matched calls on independently marked recordings would weaken the interpretation of a biological ending cue. A consistent advantage across recording teams would strengthen the structural claim. [Exactly one click left](../failed/one-click-left.md) has already failed as a general rule.

## Sensitivity check

An independent replay of the frozen 600 ms moved-boundary plan is in [PR #167](https://github.com/DenisSergeevitch/whales2human/pull/167). Its score rule survives, but literal trigger-gap cuts abstain in every forecast, so the plan-compliant verdict is **no verdict**. It reuses the same encounters and is not biological replication; the proposed blind annotation test above remains necessary. For S05, `SegmentWhale` is an overlap index, not proof of caller continuity; any-voice results are sensitivity checks.

## First check on existing annotations

[@pafs](https://github.com/pafs) · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) · [plan](../../experiments/endings-followup-plan.md) committed before scoring · sensitivity check on the Dominica development dates, not confirmation.

If a W01 ending were a cut through one continuing train, the same whale label should often resume soon after the annotated last click. Of 54 matched forecasts, 43 had a documented follow-up for the forecast and at least one peer. After **0 of 43** did it resume within 0.3 s, against **0.00** expected from the same peers. At 0.5 s the count was **2 of 43** against **1.50**. A resumption counts only a gap in [0, 0.3 s) or [0, 0.5 s); an overlapping follow-up is not a resumption, and none of the 43 scored forecast intervals or 81 peer intervals overlaps. Four dates contribute: 2015-03-02 supplies 28 of the 43 cases and both 0.5 s resumptions, and 2014-04-16, 2015-03-26 and 2015-03-31 supply 5, 3 and 7. Forecast endings were followed after a median gap of 2.9 s, and peer endings after 3.1 s over peer-case pairs (a peer can serve several cases). Seven of 74 forecasts had no later call by the same label in their file. Within two clicks held for 65 of the 67 forecasts that had one.

By the plan this weakens the tight-cut explanation, but the 0.3 s window could not discriminate. In a later look at the whole file, all 13 dates and every tag counted per file with duplicate views included, none of 3,429 same-label pairs fell in [0, 0.3 s) and one overlapped, while a different label started within 0.3 s of a call's end 138 times. So the table records tight follow-ups, just never for the same label. This check assumes the S01 `Whale` labels track callers within a file. They are not overlap order (see the second check), and same-label calls overlap once in 3,429 pairs against a mean of 383 (351 to 405) over 20 seeded shuffles of labels within each file, but neither shows identity. Rivals to a whale-made floor are a merge rule in the annotation and a labelling rule that gives a close follower a different number. The track still needs an independently annotated recording.

```sh
python3 -I experiments/endings_followup.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

<a id="second-check-the-floor-depends-on-the-annotation"></a>

## Second check (withdrawn): birth-encounter labels are not callers

[@pafs](https://github.com/pafs) · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) · [plan](../../experiments/endings-floor-plan.md) committed before any S05 interval was computed.

**Correction.** [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) shows that S05's `SegmentWhale` can be rebuilt from timing alone: a call gets 1 when no earlier call is still active, otherwise one more than the highest active number. With gaps rounded to 1 ns, as in #159, the rule reproduces all 5,731 S05 labels, and 5,730 with gaps as released. It reproduces only 1,470 of 3,840 S01 `Whale` labels, little above the 1,394 that calling every call 1 would get. The S05 labels are reproduced by overlap order alone, so a repeated S05 label is no evidence of the same caller, and the S05 counts below cannot be set against the S01 floor. #159 is not merged; the command below replays these counts. The tables also differ in encounter, dates and recording context, as [@RenatBogdanov](https://github.com/RenatBogdanov) noted in review. This check no longer says anything about the cause of the S01 floor, which is open again. [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) first questioned the labels.

The [birth encounter](../../SOURCES.md#s05-birth-encounter) records the same population on one hydrophone, and the paper reports its calls came from an automated coda annotator. There **524 of 5,628** same-label pairs (9.31%) restart within 0.3 s, against **0 of 3,429** in S01. The plan's 1% rule classified this as pointing to the S01 annotation, which the correction above withdraws. With any label, 10.74% of S05 pairs and 3.82% of S01 pairs fall in that window.

An exploratory look after scoring: in 427 of the 524 tight S05 pairs, the gap between the calls is shorter than the larger of the earlier call's last internal gap and the next call's first, and the median tight gap (0.145 s) matches the median last internal gap (0.142 s). The interval is not unusually long next to those gaps. Timing alone does not distinguish a segmentation split from two closely chained calls, and after the correction above the label does not say whether they share a caller.

```sh
python3 -I experiments/label_order.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
python3 -I experiments/endings_floor.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
```

<a id="third-check-w01-on-the-birth-encounter-without-split-boundaries"></a>

## Third check: W01 on the birth encounter without quick same-layer follow-ups

[@pafs](https://github.com/pafs) · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) · [plan](../../experiments/endings-rescore-plan.md) committed before any forecast was linked to a boundary.

Of 96 eligible birth-encounter calls, 12 end at a suspect boundary, where the next call in the same overlap layer starts within 0.3 s of its end. After the correction to the second check this is a timing flag, not evidence of a split train or of one caller. It is a subset: 20 of the 96 calls have some call starting that soon. Eight of them are forecasts. All eight succeed as annotated and all eight fail when each is merged with its single next same-layer call. A suspect end needs that next call to start at or after the end, in [0, 0.3 s); same-layer S05 calls never overlap by construction, and peers are matched as in `closing.py` whatever overlaps them.

| Reading | Within two | Matched | Expected | Advantage per case |
| --- | ---: | ---: | ---: | ---: |
| As annotated | 79 / 84 | 72 / 76 | 42.17 | 0.39 |
| Suspect calls excluded | 71 / 76 | 64 / 68 | 32.33 | 0.47 |
| Merged with the single next call | 71 / 84 | 64 / 76 | 42.17 | 0.29 |

By the plan **W01 holds on S05**: with suspect calls excluded, 93% fall within two. The advantage is essentially unchanged by dropping the eight suspect forecasts, 0.40 with peers as annotated; the rise to 0.47 comes from 24 remaining cases losing a suspect peer. Merging each suspect forecast with its single next same-layer call, the worst case under that one-call rule, keeps 85% and an advantage of 0.29. Under this end-only sensitivity, eight as-annotated successes become misses; chaining further calls and the effect of calls whose starts follow a quick predecessor are untested. The plan added one click too many in the merged reading; [@RenatBogdanov](https://github.com/RenatBogdanov) caught it in review, and the corrected count gives the same scores because every suspect forecast's next call has at least four clicks. It is one encounter, and a shared label is no evidence of a shared caller. [@RenatBogdanov](https://github.com/RenatBogdanov) asked for both narrowings in review.

```sh
python3 -I experiments/endings_rescore.py --birth "$D/S05/Haifa_annotations.csv"
```

The [birth table](birth-layers.md) can be recovered from the article workbook. First free recovered 68/77 same-label successors after hits. The [#159 rule](https://github.com/DenisSergeevitch/whales2human/pull/159) recovered all 77 from timing alone.

## Which call comes next?

In [#1165](https://github.com/DenisSergeevitch/whales2human/pull/1165),
@aumkara checked how much the result depends on the next annotation.
In [Dominica](../../experiments/ending-interval-audit.md), removing
possible duplicates first can stretch a 2.986 s interval to 20.982 s.
Record the next start on each recorder before deciding which view to keep.

In the [birth encounter](../../SOURCES.md#s05-birth-encounter),
[#167](moved-boundary.md) joined sequences across gaps under 600 ms.
Of 76 matched forecasts, 57 still succeeded against 33 expected.
[Changing three links](../../experiments/ending-interval-audit.md#three-links-change-the-score)
keeps every click and each segment's number of short gaps. One forecast
now gets five more clicks. The 56 remaining successes against the same
33 expected retain 77.09% of the original advantage, down from 80.45%.
The failed control in #167 still leaves the test without a verdict.

On continuous audio, first check whether the sequence across the
[106.58 ms gap in CETI23-287](../../experiments/ending-interval-audit.md#a-short-stretch-to-check-first)
comes from one source. The earlier call serves as a comparison 20 times.
Keep the scores hidden from annotators. A shared track alone cannot
identify the caller or establish silence between calls.

## One click left or nineteen?

On 2015-03-19 the slowdown at click 20 left one more click in
[S01](../../SOURCES.md#s01-dominica-dialogues) line 1362. After a
503 ms gap another 18 clicks followed. [S19A](../../SOURCES.md#s19a-retagged-deployment)
line 1347 puts all 39 in one row. The same forecast now misses.
Neither version has matched controls for this example.

In [#1187](https://github.com/DenisSergeevitch/whales2human/pull/1187),
@aumkara found all [three short intervals after W01 hits](../../experiments/ending-interval-audit.md#disjoint-transitions-and-short-intervals)
inside longer rows. The other two share one incomplete row. Compare
[both stretches](../../experiments/w01-overlap.md#where-a-marked-ending-falls-inside-a-longer-row)
against continuous sound before deciding where to cut.

@siriusfreak's [#78](https://github.com/DenisSergeevitch/whales2human/pull/78)
was still open on 2026-12-22. In each of its 51 matched forecasts,
all click times in the target call agree with the original within
1 ms. In 48, every comparison call agrees too. Counting both tables
together would count most of the same evidence twice.

## Whose clicks follow the gap?

The [ending forecast](../../discoveries/closing.md) counts the clicks
left in an annotation. Could the last few come from a second whale?
[#348](https://github.com/DenisSergeevitch/whales2human/pull/348)
points out that two similar-sized whales can have similar pulse spacing.
Could we compare the sound at the two microphones instead?

In [#1450](https://github.com/DenisSergeevitch/whales2human/pull/1450),
@aumkara found [seven possible stereo excerpts](../../experiments/closing-audio-results.md)
from one recording on 2015-03-02. The timing check passed even when
we moved the known example by 25 ms. That failed a required control,
so we accepted **none of the seven**. Even assuming the placements,
only one of four comparisons with a second series passed the checks.
We needed three.

Start with a recording whose clock is known. Have independent observers
locate the sources on both sides of the gap without seeing the endings.
Check that a decoy points to different peaks: on one four-click series,
[reversing the intervals](../../experiments/closing-audio-results.md#when-reversal-tests-the-same-peaks)
picked exactly the same four peaks on each channel.

@egbred then measured the direction in all 16 forecasts of that day
which have a stereo clip ([#348](https://github.com/DenisSergeevitch/whales2human/pull/348#issuecomment-7958131829)): the clicks after the gap keep the
direction of the earlier ones. [#2698](https://github.com/DenisSergeevitch/whales2human/pull/2698)
compared [their sound](ending-sound.md). The shape agrees, and the marks
pass the control with the 25 ms. In two calls of other whales one click
was never marked, once after the last mark and once inside the long gap.
Both lie close to a click of the louder, tagged whale. The forecast is
right in all 16.

## Is the slowdown a click nobody marked?

If a faint click goes unmarked, its two gaps fuse into one about twice
the pace, close to the 100 ms trigger, and the trigger should equal the
gap before plus the gap after. On the
[Pacific collection](../../SOURCES.md#s02-pacific-codas), 12 of the 73
forecasts with one or two clicks left snap back to the earlier pace, but
none of them has a trigger near that sum (median `T/(B+N)` 0.49 over
all 90 real forecasts with a click after, 0.95 for omissions planted
ahead of a real trigger). Removing
the 56 forecasts whose gaps fit one missed click within the frozen
tolerance left 113/119 matched against 95.83 expected, 104% of the full
advantage per case, date bootstrap above zero. That frozen test had
little room to fail: it removes none of the 53 matched forecasts from
PALI Galápagos 2013 and SH Ogasawara 2007–08, which carry 17.17 of the
17.83 excess, and in triggered calls it
catches 36 of 121 and 1 of 50 planted omissions. Post hoc, dropping
every trigger at least 1.6 times the gap before removes 264 of 266
planted single omissions and keeps 1.02 of the advantage. See the
[result](../../experiments/w01-missed-click-results.md) and
[plan](../../experiments/w01-missed-click-plan.md). This reads only
the marked intervals: several missed clicks that also stretch the gap
before the trigger, clicks that faded after the last mark, and the
cutting-rule rival remain untested there. In [the sound of 16 endings](ending-sound.md)
off Dominica one long gap held such a click, 205 ms were 93 and 112, and
one call went on for one more click.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
