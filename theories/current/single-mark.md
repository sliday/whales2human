# Quieter history helped identify openings but failed the return forecast

T02 · [#2185](https://github.com/DenisSergeevitch/whales2human/pull/2185) · @ormeilu · 23 December 2026 · exploratory
· [Frozen plan](../../experiments/single-mark-plan.md) · [Replay](../../experiments/README.md#single-mark)

**The opening comparison passed on both dates. The forecast of B's
next start failed on both.** Given the same number of marked clicks in
the same recording, a quieter lead-in helped identify windows with a
marked outside opening. When asked which window preceded a new coda by
the tag wearer B, sound half a second earlier did better.

## One anchor per forecast

[The paired test](https://github.com/DenisSergeevitch/whales2human/pull/2181)
supplied the first and second clicks of the same row. The second window
often contained the first pulse. This fourth question, following
[#2170](https://github.com/DenisSergeevitch/whales2human/pull/2170)
and [#2178](https://github.com/DenisSergeevitch/whales2human/pull/2178),
gives the predictor only the earliest pooled mark in a recent band.
No second anchor from that row is required.

Every 200 ms, one to eight seconds after B's last marked start, take
the first click aged 200 to under 800 ms. Require one second of preceding
audio at that mark and a full 200 ms of follow-up at the tick.
The feature is the largest absolute difference of successive audio samples
500 to 20 ms before the mark. The control moves both limits back 500 ms.
Smaller predicts yes. Neither feature uses the pulse at the anchor.
The benchmark gap flag asks whether the preceding half-second contained
no marked click. We compare every positive tick with every negative
in the same clip and with the same number of distinct marks in the band.
Give half credit for a tie. A score of .5 is chance ranking.

* **Recognition.** Does the band contain an opening credited to a
  nonwearer A? A later mark in that band may be the opening. The direct
  check requires the anchor itself to be an A opening.
* **Forecast.** Does B start a marked coda in the next 200 ms?
  The age comparison additionally matches whole seconds since the last
  B start, including exactly eight seconds in the last bin.

## Outcomes

Of [#794's eligible clocks](../failed/marked-grid.md), 782 of 2,648 on
May 20 and 508 of 2,125 on May 23 supplied an anchor. They contained
206 and 91 windows with A openings. The anchor itself was an A opening
in 163 and 86. B returned after 36 and 20 ticks. Counts below include
only ticks with an opposite outcome available for comparison.

| May | Target | Positive / negative ticks | Files | Pairs | Recent | Older | Gap flag |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | A in band | 175 / 446 | 8 | 3,801 | .834 | .760 | .816 |
| 23 | A in band | 80 / 267 | 5 | 3,954 | .976 | .817 | .951 |
| 20 | A at anchor | 143 / 379 | 8 | 3,108 | .907 | .792 | .901 |
| 23 | A at anchor | 77 / 268 | 5 | 3,946 | .977 | .817 | .952 |
| 20 | Next B | 35 / 343 | 5 | 1,025 | .754 | .780 | .712 |
| 23 | Next B | 20 / 230 | 4 | 1,504 | .529 | .585 | .501 |
| 20 | Next B, match age | 27 / 103 | 5 | 153 | .631 | .565 | .588 |
| 23 | Next B, match age | 20 / 109 | 4 | 264 | .339 | .496 | .388 |

Both targets met the sample floors. Recognition exceeded .60 and beat
the control by at least .05 per day. Dropping each file leaves a positive
lead, +.047 to +.098 and +.079 to +.168. The plan required only a positive
lead on deletion. Omitting both disputed 140a clips 15 and 16 gives .832
vs .760. The direct anchor check exceeded .5 both days.

B's forecast needed to beat chance and the older control each day with
and without age matching. Even the sign of the comparison changes on
May 20 after age matching. Leaving out each file in turn before matching
age gives leads of −.047 to +.046 and −.072 to +.313. One file accounts
for 1,437 of 1,504 comparisons on May 23. Ticks share clicks and pairs
share ticks. The score is a ranking on these excerpts, not an alarm
accuracy or a count of independent whales.

## Challenges

With only the earliest eligible tick per anchor, recent vs older scores
for recognition were .786 vs .719 and .977 vs .811. For B they were
.710 vs .772 and .522 vs .599. Removing bands containing any B mark
instead gave .860 vs .743 and .958 vs .755 for recognition, .704 vs .772
and .345 vs .499 for B. This last screen requires retrospective labels.
Matching both age and the actual A opening flag gave .583 vs .505 for B
on May 20 and .351 vs .535 on May 23.

**After scoring**, the checker also matched the binary gap flag.
Recognition fell to .553 vs .563 on May 20 (1,391 pairs) and .762 vs
.631 on May 23 (390). Further matching age gave .591 vs .611 (621)
and .673 vs .591 (110). The advantage over a comparison already given
the annotated gap is uncertain. Giving contributing files equal weight
on the primary test leaves mean leads of .071 and .180, with strict wins
in four of eight and four of five files.

Examples, seconds from the start of the named file. In sw140a clip 2
the band at 7.4 s contained an outside opening, the band at 8.8 s did
not. Both had two marks. The recent peak was higher at the positive
(1.178 vs .858), reversing the rule. In sw143a clip 5 at 14.0 and
19.6 s, both bands contained five marks including an A opening. The first
tick alone preceded B. Its recent peak was .001526 against .001221,
so the quieter history picked the wrong tick.

## File contributions

| File | A pairs | Recent | Older | B pairs | Recent | Older |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw140a_Coda_15 | 12 | 0.750 | 1.000 | 0 | — | — |
| sw140a_Coda_16 | 74 | 0.946 | 0.682 | 0 | — | — |
| sw140a_Coda_2 | 806 | 0.809 | 0.824 | 258 | 0.934 | 0.895 |
| sw140a_Coda_3 | 13 | 0.692 | 0.769 | 0 | — | — |
| sw140b_Coda_11 | 257 | 0.887 | 0.965 | 133 | 0.947 | 0.944 |
| sw140b_Coda_12 | 130 | 1.000 | 0.427 | 25 | 0.600 | 0.480 |
| sw140b_Coda_13 | 212 | 0.995 | 0.934 | 115 | 0.857 | 0.761 |
| sw140b_Coda_14 | 0 | — | — | 0 | — | — |
| sw140b_Coda_25 | 2297 | 0.810 | 0.718 | 494 | 0.592 | 0.694 |
| sw143a_Coda_1 | 0 | — | — | 0 | — | — |
| sw143a_Coda_2 | 258 | 0.930 | 0.888 | 47 | 0.989 | 0.543 |
| sw143a_Coda_3 | 40 | 0.750 | 0.475 | 0 | — | — |
| sw143a_Coda_4 | 30 | 1.000 | 1.000 | 14 | 0.679 | 0.679 |
| sw143a_Coda_5 | 12 | 1.000 | 0.583 | 6 | 0.833 | 0.833 |
| sw143a_Coda_6 | 0 | — | — | 0 | — | — |
| sw143a_Coda_7 | 3614 | 0.982 | 0.815 | 1437 | 0.511 | 0.584 |
| sw143a_Coda_9 | 0 | — | — | 0 | — | — |

## What remains open

[May 2018 S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al.,
DSWP and CETI, 17 previously used mono excerpts and first sheets.
All decision times and ranks were checked from integer PCM. Microsecond
rounding moved zero anchor samples. Cutting the waveform before the
anchor left the measured peaks unchanged. The exported marks and B's
prior labels still depend on annotation. Echoes, clipping, missed calls,
an ongoing B coda and group activity can affect the comparison. No
independent listener identity, movement trace or verified arrival here.

The next useful test needs independently detected anchors from continuous
audio, with localizations and pre-call movement on new synchronized
recordings. Measure false alarms per hour and compare the added value
of the opening detector against B's history and the unlabelled clicks
before testing for a response.
