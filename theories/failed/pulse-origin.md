# Did the confirming sound precede B?

[T02](../current/shared-rhythm.md) · [#1823](https://github.com/DenisSergeevitch/whales2human/pull/1823)
· @ormeilu with OpenAI Codex · 23 December 2026 · exploratory
[Plan](../../experiments/pulse-origin/plan.md) · [Replay](../../experiments/README.md#which-pulse-confirmed-the-alarm)
· [Additional checks](../../experiments/pulse-origin/challenge.md)

**Eight of twelve winning frames began after B's mark. Only four
straddled it, all on May 20.** All four retained enough signal at the
mark, one of four at −2 ms. May 23 had no testable frame. The planned
two-date criterion was impossible before we scored the sound.

[The parent audit, #1808](https://github.com/ormeilu/whales2human/blob/2dc87973494a7cdcacb538c64a2ebae4098c964d/theories/failed/pulse-confirmation.md#delay-versus-overlap)
had already reported that only four 10 ms frames contained B's opening.
Moving B 10 ms later still left four late frames on each date, including
all four on May 23. We read that result but counted late ticks instead
of frames with samples available before B.

Could the detector have had enough signal earlier and simply waited
for a frame to close? A **post hoc rescan** that allowed earlier frames
could test all twelve ticks. It found sufficient signal in 5/12 at the
mark and 1/12 at −2 ms. On that evidence we set aside waiting for the
frame to close as an explanation for most of these delays. The only
guarded case, 19.6 s, has a competing peak and no listed A click near
the crossing. Its source remains unresolved. All twelve late alarms missed the
forecast deadline regardless of source.

## What the detector accepted

We reconstructed the 17 excerpts from [S04, Gubnitsky, Mevorach,
Gero, Gruber and Diamant with CETI and DSWP](../../SOURCES.md#s04-may-recordings).
B is the local wearer label and A pools other calls. At 200 ms ticks
with the last B start 1–8 s old, the target was a B mark in the next
200 ms. The detector learned A openings on the other date. For a
candidate 200–800 ms before the tick with probability ≥1%, it accepted
a peak 60–450 ms later within 12 dB of that candidate and >12 dB
above background. We cut the first accepted frame strictly before
the mark and retested the level. Earlier frames stayed intact.

| May 2018 | Ticks | B targets | No alarm / never confirmed | Ready | Late | Late retained at −10 / −2 / 0 / +2 / +10 ms |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 20 | 2,648 | 107 | 83 / 4 | 12 | 8 | 0 / 1 / 4 / 4 / 5 |
| 23 | 2,108 | 69 | 46 / 8 | 11 | 4 | 0 / 0 / 0 / 0 / 2 |

### What the original test could measure

The [unchanged plan](../../experiments/pulse-origin/plan.md#distinguish-frame-availability-from-peak-time)
required at least half the late ticks **on each day** to pass at both cuts.
Its minimum of three late ticks per date counted opportunities even
when no sound survived the cut. May 20 needed all four straddling
frames to pass both cuts. May 23 needed two passes but could have
none. The two-date test could never succeed. The all-tick totals in
the table above preserve the original score, including eight forced
failures. The informative counts are below.

| May | Late ticks | Frame starts after mark | Straddles mark | Pass at mark | Pass at −2 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 | 8 | 4 | 4 | 4/4 | 1/4 |
| 23 | 4 | 4 | 0 | untestable | untestable |

All searches had full follow-up. The 23 ready frames survived by
construction. They ended by the decision tick, 81–810 ms before B's
mark, so even the earliest cut left them intact. They provide no
comparison for survival. Descriptively, 17 ready peaks fell within
2 ms of a listed A click, including 10 second clicks from openings in
the candidate band. For late alarms the figures were one and one.

Omitting each contributing file in turn on May 20 left 4/7, 2/4 or
2/5 at the mark and 1/7, 1/4 or 0/5 at −2 ms across all late ticks.
Among straddling frames the guarded counts were 1/4 without a2,
1/2 without b11 and 0/2 without b13. Removing sw143a 7 removes the
whole May 23 late sample. Two reused dates cannot give a reliable
population interval.

## The twelve cases

Times in seconds locate ticks in sw140a, sw140b or sw143a. Other
times are milliseconds relative to B's mark. Start gives the first
sample in the winning frame. First gives its earliest passing sample.
Peak is the strongest absolute sample difference. A2 is the nearest listed second click from an
opening in the band, even if the detector chose a different opening.
Repeat compares the peak waveform at that lag on later B clicks to
the better of two controls shifted ±6 ms. A star meets the planned
.60 minimum and .10 lead. R flags another peak within 6 dB at least
1 ms away, C possible clipping, L a B frame too loud for the detector.

| Tag / clip | Tick | Start | First | Peak | A2 | Repeat / control | Flags |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 140a 2 | 38.6 | 13.20 | 13.25 | 16.35 | 174.52 | .880 / .904 | RL |
| 140b 11 | 9.6 | 8.62 | 9.82 | 10.06 | 157.87 | .904 / .886 | RL |
| 140b 11 | 16.2 | 15.22 | 15.67 | 16.52 | 206.92 | .903 / .889 | RL |
| 140b 11 | 40.2 | −3.03 | ≈0 | 3.43 | 123.07 | .862 / .821 | R |
| 140b 11 | 97.8 | −9.55 | −.32 | .017 | 55.89 | .833 / .713 * | C |
| 140b 13 | 19.6 | −6.65 | −2.12 | .68 | 50.40 | .857 / .764 | R |
| 140b 13 | 39.2 | 13.00 | 13.05 | 14.55 | 15.86 | .529 / .547 | RL |
| 140b 13 | 42.8 | −9.37 | −.33 | .017 | 85.25 | .841 / .698 * | — |
| 143a 7 | 25.0 | 6.12 | 6.13 | 6.30 | 238.27 | .940 / .634 * | L |
| 143a 7 | 39.8 | 12.83 | 15.80 | 15.80 | −328.175 | .851 / .786 | RL |
| 143a 7 | 44.4 | 12.88 | 12.90 | 12.90 | −415.967 | .699 / .712 | RL |
| 143a 7 | 171.4 | 4.75 | 6.35 | 6.38 | — | .631 / .461 * | L |

In four cases the detector used the frame containing B's mark.
The other eight winning frames began 4.75–15.22 ms after the mark.
They held zero earlier samples. In each, the frame containing B's
mark exceeded the level ceiling and a quieter frame passed later.
The 39.2 s case cautions against calling all eight echoes.
Its peak is only 1.31 ms from A2 and fails the B repeat check. Yet
that peak still comes 14.55 ms after B's mark. No winning peak precedes
the mark. Two are only about one sample later.

Four peaks recur preferentially at B's lag. Two are almost on the
mark and two about 6.3 ms later. A delayed component of B's click,
a reflection or another overlapping sound remain possible. All eight
failures have at least one competing peak (see R). High
correlation alone is weak evidence here. At 38.6 s a displaced
template scored .904 against .880 at the measured lag.

## Can the two tags decide?

**Coverage is 0/12.** [#749](../current/two-tag-labels.md) found
only a15/b19 and a16/b21 overlapping. Neither a15 nor a16 supplied
even a ready alarm with a B target. The b views are duplicates, and
May 23 has one recorder. We tested the proposed instrument on other
calls in these overlaps. No delay estimate transfers to a missing view.

We matched rows with ≥5 clicks by clicks three onward, required an
earlier independent row to anchor the search and compared first-to-second
changes in inter-tag delay with substitutions from nearby opposite
a-tag labels. Picking at each mark uses offline annotations. This
tests consistency given candidate marks. It cannot discover a caller
blindly. The clock offset cancels within a pair. Motion and direct
versus reflected paths remain unknown.

| Window | Rows a / b | Tail links | Prior anchor | Comparable | Same row closer | Clear with rivals and drift | Allow pulse slips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| a15/b19 | 17 / 13 | 9 | 8 | 4 | 4 | 2 | 0 |
| a16/b21 | 23 / 19 | 3 | 2 | 0 | — | — | — |

One first link per window lacked a preceding anchor. None fell
outside the ±30 ms support. Four and two anchored links lacked a
nearby opposite-label control. Fourteen rows on each tag in the
second window have only four clicks. They cannot provide the two
independent tail gaps required here. The delay test is **underpowered**
against five comparisons per window. Both windows share one date.

For a15 rows 7 and 10 the two clear comparisons actually swap each
other. Their absolute changes were .100 and .033 ms against 1.367
and 1.233 ms. For row 13 it was .117 against .200, intervals
overlapping. For row 18 even .383 against 4.567 was ambiguous with
competing peaks and 150 ppm drift. Requiring opposite labels across
tags left the same four. Excluding possible clipping left two raw
wins and one clear win. Allowing a 3.5 ms pulse slip per delay left
none. Neither labels nor the independent timing anchor establish
attachment or source.

## Post hoc rescan of all twelve ticks

The [additional checks](../../experiments/pulse-origin/challenge.md)
reopened every candidate frame through the cut, including the partial
frame containing the mark. All twelve searches had opportunities
before B. A partial frame can pass the minimum level and later fail the
upper limit. At 171.4 s it passed 0.25 ms before the mark, then became
too loud. The detector accepted the next frame instead. This accounts
for the fifth case.

| May | Searches | Pass at mark | At rounded mark | At −2 ms |
| --- | ---: | ---: | ---: | ---: |
| 20 | 8 | 4 | 3 | 1 |
| 23 | 4 | 1 | 1 | 0 |
| Both | 12 | 5 | 4 | 1 |

Only 5/12 chosen opening frames contained a listed A opening. At 40.2 s
the first passing sample preceded the stored time by less than a
billionth of a sample. Rounding to the nearest sample and excluding it
also reduces the original score from 4/4 to 3/4 among straddling frames
(4/12 to 3/12 among all late ticks).

### A mark can fall inside a click

The strongest adjacent sample difference within ±2 ms of each of the
twelve B opening marks was a median **0.017 ms after the mark**.
The detector can therefore pass on the leading edge of the transient
at B's mark. Three of the four straddling frames first passed in the
last 0.34 ms before the mark. The extra rescan case did too.
None of the four original crossings was within 2 ms of a listed A click.

| Tick (s) | First pass in rescan (ms) | Last ms before mark | Control 6 ms earlier | Control 12 ms earlier |
| ---: | ---: | ---: | ---: | ---: |
| 40.2 | ≈0 | .814 | .293 | .257 |
| 97.8 | −.317 | .885 | .398 | .436 |
| 19.6 | −2.120 | .448 | .349 | .389 |
| 42.8 | −.333 | .836 | .429 | .373 |
| 171.4 | −.250 | .681 | .366 | .409 |

The last millisecond met the repeat criterion in four
of five cases (median ≥.60 and ≥.10 above both controls). This comparison can pick up the same leading edge. It adds
no independent evidence for an echo or for A. At 19.6 s the earlier
crossing survived the guard but the last millisecond failed the repeat
check. The next three marks in that row have strong transients
3.58, 2.48 and 4.58 ms before them. The absolute sample differences
were .546, .791 and .760 on the normalized PCM scale. Overlap and
multiple sound paths remain possible. Missing marks cannot exclude an unlisted call.

**Review correction, 23 December 2026.** The previous text used the
19.6 s control (.389) at 171.4 s. The correct larger control is .409,
leaving four passes. This pre-mark check differs from the original
peak comparison (.631 against .461 at 171.4 s). Moving that peak test
to a neighboring B row still flagged 97.8 and 25.0 s (2/12).
Neither repetition nor a worksheet label identifies a caller.

To reproduce the timing checks from the [replay](../../experiments/README.md#which-pulse-confirmed-the-alarm),
subtract the exact worksheet mark in samples from 600 times the
printed winning frame index k and divide by 60 for Start in ms.
For the local peak check take the earliest maximum absolute
first difference with second sample in the inclusive ±120 samples
around the rounded mark. For the later pre-mark transients at 19.6 s
use the same rule from −276 to −120 samples. These review checks
measure proximity, with no assumption that a mark is the acoustic
onset. Timing error is unknown.

Plan ad647feb7, first analysis 149de1e5d, challenges ec2ed7753
and 2e3ddc33a. A second implementation using integer PCM and
worksheet cells agreed on all twelve winning frames, peak lags,
prefix decisions and repeat scores to three decimals given the
opening alarms. This checks the calculation on the same recordings.

A next test on S04 can use **within-row** comparisons
on the four-click calls of a16/b21. Blindly pick leading edges on
both tags, align with earlier separate calls, then compare the lag
of the 6.3 ms component against that of the main pulse and against
neighboring calls. A delay that tracks the main pulse across sensors
would support a repeated component. An independently moving delay
would challenge it. This still cannot recover the missing channels
for these twelve cases or establish hearing, preparation or a response.
