# Does a whale turn back toward a call?

**The fixed turn-back forecast lost. The contact hypothesis remains open.**
A coda is a short pattern of clicks. If a coda helps maintain contact, a
whale moving away might turn back toward the caller. A useful forecast
should change direction when the caller switches sides. It must also
beat the ordinary tendency to reverse a turn and the tendency to follow
a neighbour without any call information.

[T-2480](https://github.com/DenisSergeevitch/whales2human/pull/2480) ·
23–24 December 2026 UTC · @khakhulin with OpenAI Codex · exploratory ·
[plan](PLAN.md) · [decision history](IMPLEMENTATION.md) ·
[additional controls](STRESS.md) · [prospective design](FIELD.md) ·
[replay and credit](REPLAY.md)

**How much could direction errors explain?** The
[additional check](DIRECTION.md) found that 9 of 62 measurable calls
labelled as the wearer's own passed the outside-source screen, compared
with 12 of 54 labelled other. The cause of these disagreements is
unknown. Changing even the two most favourable side labels could not
rescue the rule on the eight scored starts. Keeping the measured sides,
every fixed correction toward the call above 0° through 45° lost.

| Evidence | What can be tested | What is missing |
| --- | --- | --- |
| [Dominica](REPLAY.md#dominica) | A possible sound side and subsequent heading of the tag wearer on one date | Distance, directed caller identity, whether B heard it |
| [Bahamas](REPLAY.md#bahamas) | Whether the estimated tracks separate and how B's course changes | A social coda assigned to a known A at a known arrival time |
| [ADEON](REPLAY.md#adeon) | A measurement artifact using two sets of bearings from fixed recorders | Animal heading, verified distance change, coda exposure |

There are **zero joint trials** in these analyses. They cannot be pooled.
All biological recordings have prior uses in this project. No causal,
recipient, vocabulary or translation claim follows.

## Test on stereo audio

Following [#914](https://github.com/DenisSergeevitch/whales2human/pull/914)
and [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474), we
used stereo arrival differences and tag orientation. We asked a different
question from an unconditional side prediction. At the 10 Hz sensor tick
at or immediately before the first annotated click, advance one second.
Predict the next five seconds of heading change from B's own preceding
turns, depth, pitch and roll, including movement during that first second.
Add **5° toward the acoustic side** only when the previous five seconds
before the click showed a turn of at least 3° away from that side. A turn
away is a proxy. It does not tell us whether two animals are separating.

The model uses annotated onsets and assignments. The alignment of a short
clip to its annotation uses full duration for matching. The forecasts
use the prefix. This is an offline test conditional on those matches,
with unknown annotation dependence on the rest of each call. Earlier
movement could include an early response. A missing mark never establishes
silence. Attachment, signal path, arrival time and tag calibration remain
uncertain. No original investigators verified these assignments.

### A very small denominator

2 March 2015, sw061b. [S06](REPLAY.md#dominica), S07 and S19A are views
of one deployment. This is also a development date in S01. No view
of this date, including the other tag sw15_061c, entered the movement
fit. Of 219 numbered stereo clips, 218 matched the assigned
durations, with 1390 skipped as planned. Of those 218 starts, 108 were
labelled wearer and 110 were labelled other. Among the 110, successive
exclusions removed 44 for motion, 3 for too few prefix marks, 3 for too
few clear clicks, 6 for unstable delay, 6 outside physical bounds, 35 for
uncertain horizontal side after allowing for tag tilt, one near the expected
wearer delay and 4 for spacing. No additional follow-up loss. This leaves
**8 in three recording chunks**, six assigned left and two right. Those
eight are correlated opportunities, with no independent evaluation day.

Using 103 measurable wearer examples as a diagnostic gave six usable
recording medians, slope 19.39 µs, offset −0.93 µs and residual RMS 1.26 µs.
We kept the prior pilot's 18.50 and −0.99 µs. A good fit for the wearer
does not establish the side of another animal. Multipath and missed or
duplicated clicks could survive all screens.

### Same eight starts in every row

| Forecast | Mean squared wrapped angular error, deg² ↓ |
| --- | ---: |
| Own movement history | **74.94** |
| Continue prior turn | 78.14 |
| Shift the acoustic side by one call within each chunk | 96.12 |
| Reverse the side labels | 97.10 |
| Automatic return after any qualifying turn, without a side | 101.69 |
| Always add 5° toward the assigned side | 111.87 |
| Straight | 112.81 |
| **Proposed turn-back rule** | **115.67** |

The automatic correction of 2.5° opposite the preceding turn is exactly
the mean of the proposed left and right corrections. This matters because
a simple reversal already points toward the source if we select only
turns away. We scored **all** cases. RMS error increased from 8.66° to
10.75°. Gain relative to history was **−40.72 deg²** and relative to
automatic return **−13.97 deg²**. Four changes left and one right fell
short of the planned five per side and the total fell short of twenty.

[Individual errors](results/errors.csv) give public annotation line
numbers and paired improvements. Line 94 worsened by 161.04 deg².
Line 110 improved by 14.50 deg². Three other corrections hurt and three
forecasts did not change. Line 110 also has a zero interval later than
the usable prefix. The denser-opening diagnostic alone scored 73.13
versus 74.94 deg², with just two dense openings and one active correction.
**All** its apparent advantage came from line 110. Removing that one
opportunity leaves no density advantage. The complementary correction
scored 117.48. Neither contrast establishes a cue.

The gain stayed negative on either side (−45.16 left, −27.41 right)
and after dropping each recording chunk (−56.94 to −25.82).
Seven of ten within-chunk rotations scored at least as well. Only two
chunks had both sides. This is a weak displacement control, with no
population significance test. Ending the same forecast ten seconds
earlier gave −28.90 on the same eight, also better than the proposed rule.

| Sensitivity, reselecting when necessary | Retained | Gain vs own history, deg² ↑ |
| --- | ---: | ---: |
| Motion clock −0.5 s | 8 | −36.95 |
| Motion clock +0.5 s | 8 | −45.57 |
| Body axis without horizontal correction | 17 | −29.02 |
| Zero extra allowance on the side cone | 11 | −27.46 |
| No spacing exclusion | 12 | −55.49 |
| Nearby wearer prefix with distinct delay required | 3 | −92.35 |

See [all errors and exclusions](results/social.json). Comparing totals
between rows can be misleading as eligibility changes.

## How easily could the method miss a real response?

The motion model used 351 spaced starts on nine **other** dates. S06 tag
sw097a (29 pitch exclusions) contributed none. Tags sw106a and sw133a
contributed one each. Repeated individuals remain possible. Leaving out each date in turn,
history scored 170.14 deg² versus 191.30 straight and 173.31 continuing
the turn when dates count equally. Weighting by opportunity instead gave
123.36 versus 119.03 and 116.99. History is a fallible baseline, and the
advantage depends on weighting. [Per-date results](results/movement.csv)
and [exclusions and original simulations](results/training.json).

**A failed design check.** We originally required nine date wins. After the
empty fold was handled, one further date had no qualifying pre-turn, making
nine wins impossible. All six original simulation scenarios recorded zero
passes. This is a flaw in that gate and tells us nothing about the animals.

The [later calibration](STRESS.md) used 201 eligible pre-turns on eight
dates with independently randomized sides. We added a known 10° change
toward the assigned side on some or all qualifying away turns. Each cell
is the fraction detected across 2,000 simulations using an exact date sign
flip of the bounded residual about automatic return. This test is calibrated
only for randomized sides. We did not apply it to the stereo result.

| Synthetic intervention | Correct sides | 20% reversed |
| --- | ---: | ---: |
| No response | 4.85% | 4.15% |
| Respond on half of away opportunities | 36.30% | 25.40% |
| Respond on every away opportunity | **49.20%** | **41.60%** |
| Ordinary 10° reversal independent of side | 4.45% | — |

Even a strong planted effect was missed about half the time under the
best of these assumptions. These rates describe a simulation on selected
trajectories. They do not measure biological power for a future archive.

## Two ways to mistake movement for communication

**1. Geometry can help with no sound input.** On five estimated
[Bahamas tracks](REPLAY.md#bahamas) from one encounter, 368 anchors
lost 19 for no prior neighbour, 20 for slow motion, 30 for uncertain
side and 9 for later position or movement. Of 290, 76 were separating
by ≥5 m over ten seconds, 22 on the positive and 54 on the negative
side. Steering 5° toward the nearest neighbour only while separating
improved damped momentum from 996.75 to 977.27 deg². Straight ahead
still won at 762.09. On the 76 separating cases, adding the same correction
to straight improved 1151.67 to 1103.57 deg², a gain of 48.10 **without
using any sound label**. Planting a 10° turn raised that gain to 148.10.
No inference that the animals were silent. Interpolated, retrospectively
linked tracks can already contain information about later movement.

Reflecting the horizontal coordinates preserved the scores. Applying a
hypothetical 2 m uncertainty radius per position to the history gates
left 88 usable windows and **16 separating**. This affects several
gates together. It is an illustration, not a measured precision.
[Rehearsal and omissions](results/tracks.json) · [additional controls](results/stress.json).

**2. The same measurement can select and score the turn.** A noisy
position that makes B appear farther from A can help a window qualify
as moving away. Subtracting that same noisy position from B's next
position can make its next step look directed back toward A.

[Two ADEON panels](REPLAY.md#adeon) use reconstructed bearings at a
recorder, in degrees per window. Positive is toward the other bearing.
These angles do not measure the whales' headings or change of distance.

| Panel | Unperturbed windows / dates | Immediate / next disjoint step | Added shared-error effect, deg (95% date bootstrap) |
| --- | --- | --- | --- |
| 60 s | 269 / 9 | −1.270 / −0.737 | +0.0219 (+0.0091 to +0.0343) |
| 30 s | 663 / 16 | −0.793 / −0.667 | +0.0748 (+0.0447 to +0.1090) |

The last column is a **separate artificial perturbation** on a stricter
geometric subset. At the selection point inject both signs of 0.25°
of bearing error into B. Hold the selected windows and actual movement
fixed. Reuse that error for scoring, or independently remeasure at the
same instant with either sign equally likely. The shared versus independent
scores were −1.102 versus −1.124 (528 admitted sign copies on 8 dates)
and −0.644 versus −0.719 (1,373 copies on 15 dates). Both stayed negative.
The numerical bias is constructed. Its size in real instruments is unknown.
It cannot explain the unperturbed lag difference by itself. The [counts by
day](results/bearing-days.csv) reproduce the shift as 0.25 times the fraction
of admitted copies from cases with only one eligible sign, averaged by day.

Related tests of [neighbour spacing](https://github.com/DenisSergeevitch/whales2human/pull/1999)
and [changes in search pace](https://github.com/DenisSergeevitch/whales2human/pull/2444)
also use acoustic bearings. Here the comparison deliberately introduces
a known error to isolate a measurement bias. It cannot estimate the
actual bias in those studies.

## Decision

Retire this five-degree turn-back forecast on these data. Keep the
question of contact maintenance open. The next observation needs both
animals tracked, a timed and independently assigned social coda, and a
way to measure the turn independently of the separation estimate.
Compare denser and sparser openings on both sides among separating
and nonseparating pairs against course, prior behaviour, geometry alone
and displaced cues. The [field protocol](FIELD.md) and [outcome-blind
inventory](SCREEN.md) are ready for a feasibility check. A single pair
on a single night would support a measurement rehearsal only. No archive
request, playback or new recording took place.
