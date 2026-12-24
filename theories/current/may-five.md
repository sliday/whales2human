# T-1822 · Can the May recordings separate five-click shape from duration?

**No primary clip offered both shapes when a prediction was possible.**
Ten opportunities survived on two dates. Even perfect follow-up on
all ten would give zero within-clip comparisons. We stopped before
looking up returns. Whether a compressed ending helps predict that B
will keep making five clicks remains open.

2026-12-23 · @ormeilu with OpenAI Codex · [#1822](https://github.com/DenisSergeevitch/whales2human/pull/1822)
· [Plan](../../experiments/may-five/plan.md) · [Replay](../../experiments/README.md#t-1822)
· [Shared rhythm](shared-rhythm.md) · exploratory

## Why the apparent overlap vanishes

In [#1801](https://github.com/ormeilu/whales2human/blob/308fbee6c50f9429e198c7c841c50fa7cc68372d/theories/current/keep-five.md),
after B and A each made five clicks, B changed count on 15/158 marked
returns after a compressed A ending and 1/53 after other endings.
That went against the prediction. The compressed calls also lasted
longer in every mixed local group scored.
[#1809](https://github.com/ormeilu/whales2human/blob/9e0b05c5ab052b1a83f43ce71d5d0f166ba21f7d/theories/failed/five-brackets.md)
found no overall advantage for stronger compression within a class.
Those 2014–16 studies suggested checking May 2018 before attributing
any difference to shape.

Call an ending compressed (C) if the first two gaps span at least
60% of the four gaps. Other five-click calls are O. A is the pooled
nonfocal label, B the focal label in [S04](../../SOURCES.md#s04-may-recordings).
We sought a C and O of equal duration in the same clip, or one
between two of the other class in duration. Interpolating between
the two would remove a linear trend with duration in expectation.
Even within a clip A may pool several animals.

| Tag and date | Five-click A, C / O | Within-clip C × O pairs | C shorter | At issue, C / O | Within-clip pairs at issue |
|---|---:|---:|---:|---:|---:|
| 140b · 20 May | 33 / 16 | 128 | 20 | 3 / 0 | 0 |
| 143a · 23 May | 4 / 9 | 0 | 0 | 1 / 6 | 0 |
| 140a · 20 May, separate check | 23 / 6 | 18 | 1 | 7 / 2 | 2 |

Pairs reuse calls. None tie. On 140b, clip 11 contributes eight pairs,
with C longer by at least 474.087 ms. Clip 25 contributes 120. **All
20 inversions use the same O, row 49** (header 1). Row 58 is shorter
by 298.515 ms. None of the six O calls there has a five-click B
starting earlier and ending in the required ten seconds before A ends.
The three possible forecasts in this clip all use C (rows 55, 66, 69).
Dropping row 49 alone removes every inversion even before that screen.

On 143a, C forecasts occur in clip 2 and O forecasts in clips 3 and 5.
Pooling these clips would create six pairs. The C is at least 1,109.567 ms
longer than each O. Across all ten primary opportunities, simply knowing
the clip reproduces the class exactly. Any fitted class effect could be
absorbed in a separate intercept per clip. The data cannot separate
those explanations even with an unlimited number of repeated outcome
measurements on the same calls.

## What was available

In 13 primary clips, 311 marks contain 1,774 clicks. Of 189 B marks,
87 have five clicks. Take the earliest A ending after B ends within
10 s, requiring A to start after B starts. Allow overlap. Require five
A clicks and issue 250 ms after A ends. Another B start since B began
or another nonfocal start since A began through issue blocks the forecast.
The intended direction was fewer departures from five on B's next mark
within 10 s after C. We never reached that step.

| Tag | B fives | No A | Wrong A count | Another B started | Issued |
|---|---:|---:|---:|---:|---:|
| 140b | 16 | 1 | 8 | 4 | 3 |
| 143a | 71 | 47 | 13 | 4 | 7 |
| 140a separately | 26 | 4 | 8 | 5 | 9 |

No sheet, end, tie or competing A exclusion. No primary issue lost to
the [2 ms copy masks](../../experiments/may-five/plan.md). Removing
later starts and pending ends preserves the issues. Dates overlap
[#1741](count-repeat-transfer.md) and [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808).
Dropping either date, including 23 May with 7/10, leaves zero pairs.
Even two independent fair signs would agree in the predicted direction
one time in four. These dates may share animals. No training or inference
about the absence of a behavioral effect.

## Could timing error change the answer?

A second calculation from A back to B found all ten primary issues
and the nine separate 140a issues (88 marks, 469 clicks there).
After seeing the empty comparison, we also [allowed each click to
move by up to 1 ms](../../experiments/may-five/plan.md). Keep counts
and labels fixed. Allow every time comparison to move independently
by 2 ms in favor of eligibility, even if the implied shifts conflict.
No new issue becomes possible even in this larger set.

At fixed rows, the margin 5t₃ − 2t₁ − 3t₅ moves by at most ten times
the largest click displacement. The closest issued class boundary
therefore requires at least 13.400 ms on 140b and 3.0499 ms on 143a.
No eligible primary clip could mix classes under the 1 ms challenge.
That scale comes from the audio window. Actual timing errors are unknown.

There is a counterexample to robust separation on the **alternative**
20 May tag. On 140a clip 3, C row 16 lasts only 2.630 ms longer than
O row 8. Four endpoints can close a gap by at most four times the
per-click error. Moving each endpoint inward for C and outward for O
by exactly **0.6575 ms** creates a tie while preserving both classes
and eligibility. This post hoc construction on rounded marks gives a
sharp limit. It supplies no evidence that the actual calls tied.
The only inversion before screening on this tag uses row 2, outside
the issued set. Never add this tag to the primary counts.

## What the waveforms support

Require an absolute peak within 1 ms at least five times local
background RMS, as in [#1741](../../experiments/count-surprise/transfer-plan.md#post-hoc-acoustic-challenge).
Move all windows 30 ms later for a decoy. Check all five A marks.

| Tag | Peaks / marks | Decoy peaks | Near full scale | All five pass / A fives | All five pass / issued |
|---|---:|---:|---:|---:|---:|
| 140b | 52/245 | 5 | 5 | 4/49 | 0/3 |
| 143a | 65/65 | 0 | 8 | 13/13 | 7/7 |
| 140a separately | 95/145 | 0 | 0 | 15/29 | 5/9 |

No decoy passes all five. Scalar recount agrees. On 140b clip 25
row 49 passes four. The alternative near-tie passes five for C and
three for O. All five surviving 140a issues are C. Loudness, masking,
clipping, echoes or an offset could affect this screen. A peak cannot
identify a caller, establish a direct path or show who heard the call.
No aligned motion, attachment evidence or delay bounds here.

**Next check on existing audio.** Independently remark all arrivals
in 140b clip 25 around row 49, including the preceding ten seconds
and overlapping calls, blind to the worksheet and later returns.
[Missing codas](missing-codas.md) make a missed prior B plausible.
Check for an independently supported earlier B five and check the
A mark that failed the peak screen. Rebuild the same
eligibility and duration comparisons with any corrections reported
separately. A behavioral test still needs independently assigned
callers, comparable B histories, movement and continuous coverage on
several separate dates.

Codex wrote the plan (`4f9aba017`), audit (`76a992392`), post hoc
timing plan (`6cca1ebb8`), reverse enumeration and tie specification
(`82f3c08b9`) and report. Both implementations use the same files,
analyst and decoding libraries. Gubnitsky, Mevorach, Gero, Gruber and
Diamant (2025), DSWP crews and CETI supplied the recordings and
annotations credited in [S04](../../SOURCES.md#s04-may-recordings).
