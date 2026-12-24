# T-49 · The other tag's prior depth trend did not improve the recipient forecast

On 53 linked openings across three spent Dominica encounters, the
possible recipient's own prior trend gave **0.322412 m** mean absolute
error, with dates weighted equally. Moving a quarter of the way toward
the possible sender's prior trend raised error to **0.332288 m**.
The fixed blend failed on these encounters. On the busiest date it
helped at the cue and also in windows ending before the cue.

@SeiOkami with OpenAI Codex · [#1694](https://github.com/DenisSergeevitch/whales2human/pull/1694)
· [Frozen plan](../../experiments/recipient-depth-trend-plan.md) at
`acab1e2a23e9f8320ec70a1629f4cd1290ad9950` ·
[Replay](../../experiments/README.md#recipient-depth-trend).

## Whose movement is measured?

[T-49's previous result](../current/convergence.md) predicted the gap
between the two tag depths. The apparent improvement hinged on an
opening at which almost all the gap closure came from the possible
sender. This test measures the possible recipient's signed displacement
alone. Both tags must show the opening. Their retrospective focal
labels must credit exactly one wearer, with one matching annotation per
tag in the [S19A](../../SOURCES.md#s19a-retagged-deployment) export.
Agreement between annotations of the same audio offers limited support
for who made the clicks. We lack an independently calibrated clock
and raw direct-arrival or hearing checks. The depth records do not
measure horizontal separation.

The decision is 2 s after the first mark, with the first five marks
already present. Predict five more seconds of depth change using
each tag's own clock and its five-second movement ending before the
first mark. Both forecasts see the recipient's depth at decision.
Faster and slower openings share the same rule. The earlier comparison
moves all sensor origins back 10 s, so its outcome ends well before
the opening. Similar improvements there are compatible with shared
trajectories or widening and narrowing of depth during a dive.

## Errors by encounter

Each row represents one date and both directions for its tag pair.
The gain is own-history error minus blend error. Units are metres.

| Date and two tags | Openings (fast) | Own history | Blend | Hold depth | Gain before opening | Gain at opening |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a/b | 13 (0) | .174504 | .183442 | .672475 | −.001210 | −.008938 |
| 19 Mar 2015 · 078a/c | 2 (1) | .389484 | .474150 | .221240 | −.194324 | −.084665 |
| 31 Mar 2015 · 090a/b | 38 (14) | .403248 | .339271 | 3.709394 | +.041723 | +.063977 |
| **Equal date** | **53 (15)** | **.322412** | **.332288** | **1.534370** | **−.051270** | **−.009875** |

**23 December 2026 · Comparison added after scoring.** [T-227](vertical-pace.md)
([#227](https://github.com/DenisSergeevitch/whales2human/pull/227))
used these same 53 openings, decision time, five-second horizon and
target. Its quarter-A blend scored .297715 m against **.281186 m**
for continuing B's own movement through the decision point. Here we
ask what A adds when the trend of B ends before the opening, two
seconds earlier. That older baseline scores **.322412 m**. On 31 March,
the apparent .063977 m gain shrinks to .011163 m against B's trend
at the decision (.350434 m). The surviving planning notes do not
establish whether T-227's scores had been seen when the plan was
written. Treat them as prior evidence and this comparison as exploratory.

The earlier comparison had equal-date errors .387893 m and .439163 m.
The difference in gains between the two timings was +.041395 m,
below the planned +.05 m margin. Omitting each date in chronological
order gave gains −.010344, +.027519 and −.046802 m. Six of eight date
sign flips yielded at least the observed gain. The three reused dates
set the resolution of this descriptive comparison. Offsetting the
possible sender's pressure indices by −0.2 and +0.2 s gave equal-date gains
of −.008465 and −.010387 m. These shifts are sensitivity checks.

The blend helped 32 openings, tied one and hurt 20. Pooling rows gave
a better blend for each tempo stratum (fast .392009 → .352796 m, slower
.328705 → .287721 m), with 38 of 53 openings drawn from the positive
date. For the 25 openings where the two prior displacements differed
by at least .25 m, pooled error went from .446915 to .369470 m. These
pooled estimates weight the busiest date more heavily than the planned
score. For the largest improvement, S01 rows 2229 (A) and 2517 (B),
B descended 1.412 m. The blend shifted a forecast of −.089 m to +.431 m.
For the largest loss, rows 2214 and 2502, B descended 1.857 m while the
blend shifted a forecast of +1.323 m down to +1.083 m. The opening
1350/1501 singled out in T-49 ties here because both forecasts hit
the zero-depth floor.

## Coverage and replay

On the three documented tag pairs, 263 opening matches fell in their
modal clock bins. Compared with the bins ten seconds to either side,
there were no displaced matches. Twenty-eight matches failed the
competing-mark check, 12 lacked historical coverage, and 96 failed
spacing. Of the 127 retained, 73 lacked a sole S01 focal label and
one lacked unique S19A agreement. All 53 final openings had complete
sensor coverage. The source annotations are partial. No silence
is inferred. The largest pair contributes 30 A-to-B and eight
B-to-A forecasts, using alphabetical tag order. Each of the other
pairs also contributes both directions.

A separate calculation used S01's decimal timestamps and S06 pressure
arrays to reproduce the 53 signed outcomes and all four sets of
forecasts to printed precision. This checks measurements and arithmetic
on the same linked rows. The next test needs independent pairs with
calibrated clocks, verified direct arrivals and an earlier-motion
control on both tags. To discriminate cue timing from ongoing motion,
sample pairs where pre-cue trends differ and the recipient can change
after the cue, and compare against matched earlier windows from those
encounters.

## 2026-12-22 · Screening and replay note after scoring

The scorer reused the published [T-49 screen](../../experiments/convergence.py)
on the three predeclared pairs. An eligible four-interval prefix uses
gaps of at least 15 ms and spans up to 2 s. All four corresponding gaps
must agree within 1 ms. Take the unique most populated rounded-second
bin of the difference between tag onsets, with at least five links.
Compare the 20 bins displaced by one to ten seconds on either side.
Reject links sharing an annotation row, differing in tempo class, or
having a competing mark within 2 ms of a prefix mark. An equal four-gap
pattern within 2 ms on the same tag, starting within 1 s and complete
by decision, causes a copy rejection. The scorer considers marks through
decision for those checks. Thinning keeps the earlier eligible link
first and requires at least 6 s between retained openings on both
tags. The later sole-focal screen does not refill discarded openings.

The inherited coverage check requires finite pressure and pitch from
2,011 ticks before each local decision index through 60 ticks after
it. This includes the original study's longer control history. The
10 Hz decision index is the floored first-arrival tick plus 20.
Pressure at sample zero uses sample one. On 119a, 119b, 078a and
090b, truncate 30 s before the inherited possible releases at
33470, 31620, 35600 and 32485 local seconds, respectively. The
parent screen applies no release cutoff to 078c or 090a. The primary
features end strictly before the first mark. The +0.2 s sensitivity
can cross that mark for the sender's shifted features and still ends
before decision. The old timestamps are used as provided. The bin
selection and shifts supply no calibrated bounds on true arrival.

The scoring rule stayed fixed. A scalar conversion fixed an error
while printing win/tie counts and preserved all scores. For the
sole focal pair excluded by the cross-check (S01 rows 2288 and
2576), S19A has no exact matching entry on 090a and one non-focal
entry on 090b. Relaxing agreement for that case after scoring would
give 54 forecasts and an equal-date gain of −.012673 m. This
diagnostic keeps the source uncertainty visible outside the primary
selection.
