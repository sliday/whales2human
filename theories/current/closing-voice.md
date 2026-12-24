# T03 · Whose clicks follow the closing gap?

**Inconclusive.** The median pulse spacing of the clicks that follow a
[W01](../../discoveries/closing.md) closing gap never lay more than 0.10 ms
from the caller's own in valid focal events (**0 of 30**) and did so in **1 of
17** valid non-focal events on the development dates. That gives the partner
reading no support. It does not prove the caller's own voice either. In **26 of 30** focal
events at least one labeled companion has a pulse spacing within 0.10 ms of
the caller's, so that companion's click could have passed unnoticed; in 20 of
30 no labeled companion could have been told from the caller at all. Keep
[W01](../../discoveries/closing.md) as a forecast of the annotation. Whose
clicks the forecast counts is still open.

[Plan, frozen before scoring](../../experiments/tail-voice-plan.md) ·
[analysis](../../experiments/tail_voice.py) · [recount](../../experiments/tail_voice_check.py) ·
[how to repeat](../../experiments/README.md#closing-gap-voice-check) ·
[T03](endings.md) · [#348](https://github.com/DenisSergeevitch/whales2human/pull/348) · @Anarh2404.

## Two readings of one forecast

[W01](../../discoveries/closing.md) waits for the first gap of at least 100 ms
from click nine onward in a fast regular sequence. The table then allows at
most two more clicks. If the caller slows down and adds them, the forecast is
about the *caller's* ending. If the call really ended before the gap and the
annotation joined a companion's trailing clicks, the forecast counts the
*partner's* next clicks and [W01](../../discoveries/closing.md) is a
cross-whole timing statement. The two readings predict different voices for
the post-gap clicks.

Assayag et al.'s [retagged table](../../SOURCES.md#s19a-retagged-deployment)
records one **inter-pulse interval (IPI)** per click. Each click carries its
sender's pulse spacing, which the role labels did not use for timing. The
assay compares the IPI of the clicks after the gap with the coda's earlier
clicks and with the last equally many regular clicks (a placebo). A post-gap
click is *far* when its median IPI lies beyond max(0.10 ms, 3 × the regular
population standard deviation) from the earlier clicks and *plausible* as
another whale when it is within 25% of the coda's median. A value exactly on
the threshold is not far.

## What the table gave

One view per coda. Of 3,933 codas, 258 have at least nine clicks, 57 of those
never reach a 100 ms gap and 111 fail the opening rule, leaving **89 events**:
72 on the seven development dates and 17 on the six spent dates. One
development coda was recorded on both tags of 31 March and counted once, so
**88** events remain. Only five development dates supply events; 24 and 29
April 2014 supply none. `sw103a` has no qualifying coda.

**Dates and encounters.** The retagged table reannotates the
[S01](../../SOURCES.md#s01-dominica-dialogues) encounters
([overlap table](../../SOURCES.md#which-recordings-overlap)), and earlier
work used every date below, so no split here is independent. The 71 kept
development events come from 16 April 2014 (9, all non-focal, `sw106a`),
2 March 2015 (38 on ATWOOD's `sw061b`: 32 focal, 6 non-focal), 19 March 2015
(4: `sw078a` 3, `sw078c` 1), 26 March 2015 (10 non-focal, `sw085a`) and
31 March 2015 (10 non-focal: `sw090a` 3, `sw090b` 7). The 47 valid development
events by date are 2, 31, 2, 7 and 5. The 17 kept spent events come from
1 April 2015 (`sw091a`, 8), 7 April 2015 (`sw097a`, 1), 10 April 2015
(`sw100b`, 3), 12 May 2016 (`sw133b`, 3) and 13 May 2016 (`sw134a`, 2); the
8 valid ones are 3, 0, 3, 0 and 2 of these. The three `sw133b` events have
IPI values for only 3, 8 and 7 of their clicks, the rest being placeholders,
and the plan requires one for every click; their `Focal` field is blank, so
they are listed apart, neither as focal nor as non-focal. The transfer date,
12 April 2016 (`sw103a`), has no qualifying coda. Each tag's recording is
kept whole; the only two-tag view is the 31 March pair counted once. The
retagged REC column `sw061b00` pools three S01 recordings (`sw061b002`,
`sw061b003`, `sw061b004`); voices below are grouped by the S01 recording
label, matched by exact start time. 3,747 of the 3,933 retagged rows match
an S01 start time; the other 186 (`sw103a`, `sw133a`) keep their REC label,
and every kept event matches.

| Group | Events | Valid | Far | Far and plausible | Placebo far | Paired up / down | Companion voices > 0.10 ms from the caller |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Development focal | 33 | 30 | 0 | 0 | 0 | 16 / 7, p = .093 | every voice in 3; some in 6; none in 20; no other voice in 1 |
| Development non-focal | 38 | 17 | 1 | 1 | 0 | 12 / 3, p = .035 | every voice in 2; some in 2; none in 10; no other voice in 3 |
| Spent focal | 3 | 3 | 0 | 0 | 1 | 1 / 2 | every voice in 3 |
| Spent non-focal | 11 | 5 | 0 | 0 | 0 | 2 / 3 | every voice in 4; no other voice in 1 |
| Unclassified (blank `Focal`, all `sw133b`) | 3 | 0 | — | — | — | — | — |
| Transfer (`sw103a`) | 0 | 0 | — | — | — | — | — |

- **Development focal.** 29 events on 2 March 2015 (ATWOOD, `sw061b`) and one
  on 19 March (FORK). Tail sizes 1, 2 and 3 or more: 2, 21 and 7. W01 held in
  29 of 30. Every tail median sits 0.008–0.054 ms from the coda's core.
- **Direction of the paired counts.** In both development groups the tail sits
  farther from the core than the last regular clicks do more often than not
  (16 / 7 and 12 / 3, the second nominally significant). That is the direction
  the partner reading predicts. In the development focal events the distances
  stay under the floor; the non-focal exception is reported below. The source
  of the lean is not identified here.
- **Development non-focal.** Five dates; 15 of 17 W01 hits. The one far tail
  is `sw061b001_124` line 52 (`codaNUM2018` 4984): core 3.308 ms, tail 3.154 ms,
  distance 0.154 ms against a 0.144 ms threshold. No concurrent role matched
  the tail within 0.05 ms. The role's own other codas in that recording did.
  One spent tail (`sw091a002_14558` line 2650, 1 April 2015) sits exactly on
  the threshold and is not counted as far; its last three pulse spacings are
  3.017, 2.917 and 3.033 ms, and the lowest equals the spacing of the wearer
  TBB's concurrent coda on the next row (median 2.9167 ms), whose second
  click follows it by 6.2 ms. Whether that click was TBB's or the
  companion's own cannot be decided here.
- **Exclusions.** Three focal and 21 of 38 non-focal development events are
  invalid. In 15 of the non-focal ones one to three regular clicks (three in
  the events `sw106a004_30827` lines 3307, 3313 and 3314) lie more than 15%
  from the coda's median, at roughly half, roughly double or another distant
  value. Whether these are pulse-count errors or a second voice is not
  decided here. The non-focal groups are therefore selected subsets of
  the long non-focal codas. Dropping at most one such regular click
  from the reference (post hoc) makes all 33 focal events valid with still 0
  far and 24 development non-focal with 1 far; the paired test then reads
  18 / 7, p = .043, so the same rule returns *inconclusive* on that reference.
  It also admits one spent non-focal event with a far tail
  (`sw097a001_664` line 2871, nine clicks: core 3.017 ms, single tail click
  2.892 ms), so spent non-focal reads 1 of 6. That tail matches no concurrent
  role and lies 0.03 ms from the wearer TBB's own spacing.
- **The 54-click row.** `sw061b002_14375` line 396 (ATWOOD) records 54 clicks
  but only 40 gaps and IPIs. [S01](../../SOURCES.md#s01-dominica-dialogues)
  lists its first 17 clicks as one coda: its first gap of at least 100 ms
  (122.33 ms) is followed by two clicks, 212.75 and 325.55 ms apart; the
  retagged row joins two later codas to it. The primary flow sets it aside as
  unassayable. Scored on its 40 recorded clicks (post hoc) it is valid and not
  far: focal 31 of 34, paired 16 / 8, p = .152. Thirty valid events is exactly
  the plan's support floor, so this matters for the floor and not for the
  direction.
- **Credited to two roles (post hoc).** Eight of the 55 valid events contain
  a click within 2 ms of a click credited to another role in the same
  recording, with the same IPI: 1 of 30 development focal (line 871),
  6 of 17 development non-focal (lines 1673, 1675, 1678, 1734, 1817, 2288) and
  1 of 3 spent focal (line 2977). In seven the coincidence is at a regular
  click. In `sw085a001_2121` line 1734 the final click comes 1.5 µs before
  the second click of the wearer's coda on line 1735, both at 3.325 ms, so
  the same click may be credited to both roles; it is one of the four tail
  clicks of that event. Removing coincident tail clicks changes no far count
  and moves W01's development non-focal count from 15 to 16 of 17. The frozen
  score keeps the events as annotated.
- **Duplicate view.** The two 31 March rows with equal gaps (`sw090a005_33616`
  line 2261 and `sw090b005_32163` line 2556) start 1,449.65 s apart on their
  tags, which is the clock offset between `sw090a` and `sw090b` on that day
  (176 of 179 same-pattern pairs fall in the same second). They are one coda
  heard twice. After review the rule requires that time agreement; the
  pattern-only rule of [closing.py](../../experiments/closing.py) gives the
  same count here.
- **Sensitivity.** Floors of 0.075 and 0.15 ms, spreads of 2× and 4×, a
  tighter focal limit and keeping every tag view leave the development focal
  count at 0 and the development non-focal count at 1, except at 4× SD, where
  the one far tail (regular SD 0.048 ms, threshold 0.193 ms) falls inside the
  threshold and the count is 0.

## The decision and how it departs from the plan's rule

Applied to the numbers, the frozen rule reads **partner reading refuted**:
0 of 30 is at most 10%, p = .093 is above 0.05, and 1 of 17 is at most 10%.
This page reports *inconclusive* instead. That is a departure from the rule as
written, made for two reasons stated in the same plan. Challenge 2 said a
refutation is proportional to the share of voice pairs the assay can separate,
and that share is small here (next section). The robust reference, added after
scoring, turns the paired test to p = .043 and the same rule to inconclusive.
The scope does not change either way: 29 of the 30 focal events are calls of
one whale on one day, the paired test treats them as independent, and without
2 March 2015 one focal event remains.

## Why this does not settle the question

- **Resolving power.** A *voice* is another role in the same S01 recording
  with at least five clean codas; its spacing is the median of their medians.
  A clean coda has at least three valid IPIs with a population standard
  deviation of at most 0.05 ms.
  In 29 of the 30 development focal events such a voice is present. In **3**
  (the `sw061b003` events) every voice lies more than 0.10 ms from the caller.
  In **6** (the `sw061b002_14375` events) only some do: voices 0.20–0.48 ms
  away next to one within 0.03 ms. In **20** none does: the seven
  `sw061b002` events have every voice within 0.03 ms, and in
  `sw061b001_124` and `sw061b001_3872` the companions' clean codas centre on
  3.14–3.16 ms against ATWOOD's cores of 3.08–3.16 ms. **1** event
  (`sw078a002_9457`, FORK on 19 March) has no other-role row. So a
  companion's click could have passed unnoticed in 26 events, and in 20 no
  labeled companion could have been told from the caller at all. Grouping by
  the retagged REC column instead gives 10, 6, 13 and 1 (19 events): the
  truncated label `sw061b00` pools `sw061b002` with `sw061b003`, whose
  voices lie 0.25–0.41 ms from ATWOOD, and lent them to the `sw061b002`
  events. The script's assay lines give the table-wide role and wearer
  separations with exact-boundary counts; they are not used here. A shared IPI is therefore weak evidence of one animal. The merged
  [T-166](../failed/remote-voice.md) found three pairs of named wearers within
  0.0125 ms, and the [voice marker](voice-marker.md) check gave up separating
  whales tagged on the same day for the same reason. On 31 March the
  [two-tag voice check](pair-voice.md) separates PINCHY from FORK by 0.146 ms
  bout by bout, the kind of difference this assay needed and lacked on 2 March.
- **Non-focal estimates.** Non-focal IPIs are noisier (within-coda spread
  median 0.028 ms, 90th percentile 0.70 ms) and often contain one to three
  deviating clicks in an otherwise steady series. The check removes many
  non-focal events for such clicks, whether they are measurement errors or
  mixed voices is not decided, and the non-focal groups stay small. [Two tags also disagree on the pulses of
  one call](../../discoveries/pulse-views.md) by up to 1.37 ms, so a per-click
  spacing is a measurement at one recorder, not a property shared by all.
- **Assay checks that did pass.** The IPI is estimated per click: 45 of 1,367
  focal codas and 4 of 1,980 non-focal codas have exactly zero spread, and
  exactly one click beyond the threshold occurs in 12 focal and 45 non-focal
  codas (two or more in 3 non-focal codas); the 128 codas with a blank
  `Focal` enter neither control. The within-coda spread of focal codas has a
  median of 0.009 ms. The bands used here (0.05 ms within, 0.10 ms between)
  match the merged [alternating-voices check](alternating-voices.md).

## Limits

One whale on one day supplies 29 of the 30 focal events. The birth encounter
and May 2018 carry no IPI columns, so there is no independent encounter for
this assay. A shared IPI does not prove one animal; a different IPI does not
identify which animal. How the annotators estimated the spacing for each click
is not documented in the table's repository; the values vary within codas, so
they are per-click estimates, but their error model is unknown. The public
[WhAM clips](../../SOURCES.md#s07-wham-clips) do cover part of 2 March 2015:
clips 1204–1422 (no 1390) hold S19A lines 2–219, one coda each with 0.5 s of
margin, ordered by recording in order of first appearance, then `Whale`, then
line (line 52 is clip 1257; [the S07 join](caller-audio.md#which-public-audio-can-be-joined-to-labels),
#748); I checked that under that order all 218 lengths equal `Duration` plus
one second within one sample. My click-pattern search had failed to find them and said nothing
about coverage. Thirteen of the 30 valid focal events (all in
`sw061b001_124` and `sw061b001_3872`) and line 52 are among them; the other
17 focal events have no public audio. No level or angle measurement was made
here. Nothing here shows hearing or intent, and W01's forecast score is
unchanged.

## Next decisive test

A voice cue that separates companions of the same size. The two hydrophones
of the 2 March stereo clips give each click an arrival delay that depends on
direction, not on pulse spacing ([the stereo label](stereo-caller-label.md),
#914). That check can be run now on the 13 focal events and line 52 that have
audio, marked blind to the rule. @egbred reports a first exploratory
measurement in the [#348 discussion](https://github.com/DenisSergeevitch/whales2human/pull/348),
not reproduced here: every focal tail lies within 2.1 µs of its coda's
regular clicks while 16 of 17 nearby companion codas arrive 8–25 µs away, and
line 52's tail lies at the edge of that coda's own delays. If reproduced, this
would support the caller's-own-voice reading on the 13 events and show that
direction separates the same-size companion that pulse spacing could not. It
would not settle attribution: #914 found that two animals can share a delay,
and 2.1 µs already exceeds its 2 µs bound for "same direction". The 17 focal
events without audio would still need a multichannel recording.

*Added 2026-12-24:* the shape of the clicks on both microphones agrees with
this measurement in all 16 calls ([T-2698](ending-sound.md)). It also shows
that the long gap of line 52 holds a click that nobody marked.

[Reproduce](../../experiments/README.md#closing-gap-voice-check) · [T03](endings.md) · [W01](../../discoveries/closing.md)
