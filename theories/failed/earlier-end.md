# Does faster clicking predict an earlier end to a rise?

2026-12-24 · [T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· @sotnik000 with OpenAI Codex · exploratory · **retire the forecast**

On the only new scoring date, **all four predictions got worse** when
the model learned which gap came first. All four rises slowed underwater
within 2.04 seconds. A small gain on other tags survived hiding the
actual order of the gaps. The data are too sparse to settle whether
whales respond to acceleration.

[Previous eight rises](rise-duration.md) · [Plan frozen before scoring](https://github.com/sotnik000/whales2human/blob/0d9b2f692acff8321ce1d14bacc70cc365812879/experiments/tilt-or-travel/earlier-plan.md)
· [Full rules, dates and later checks](../../experiments/tilt-or-travel/earlier-plan.md)
· [Replay](../../experiments/README.md#earlier-end-of-a-rise)

**Correction, 24 December 2026.** [The pressure and attachment audit](tempo-magnitude.md#correction-to-the-earlier-examples)
excludes 119b line 3508 and 133b lines 3827 and 3886. The reversal on
3508 depends on two flagged pressure samples. The last 51 s on 3886
extend beyond estimated release. The signed forecast still loses in
both panels. The original results below remain for comparison.

## What was held out

The previous fit already allowed either direction. It learned that
quickening predicted less time left and lost on eight test rises. We
kept those outcomes out of training. We tested the direction on other
recordings from the same Dominica archive. Each test excludes the entire
date from its own fit, including other tags and annotations. These are
exploratory checks within one collection. No panel supplies a blind
replication in an independent population.

* **A** keeps the original 53 training rises on five dates. None of the
  three evaluation dates contributed a duration to the previous primary
  scores. Earlier screens of 106a and 119a were empty. Motion on the May
  pair helped suggest the question.
* **B** changes wearers on previously examined dates. We removed all
  four dates together and refitted on 35 rises from 114b, 061b and 085a.
  These dates cannot independently confirm a pattern chosen on their
  other tags.
* **C** uses A's fit on the second recorder from the May encounter.
  Every Focal field on 133b is blank. These are anonymous sounds only.
  Never pool the three panels.

We used marks from Sharma et al., Gero and the Dominica Sperm Whale
Project [S01](../../SOURCES.md#s01-dominica-dialogues), with Assayag
et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) on both 133
tags instead, and native pitch and pressure from Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Role above 1 is a
provisional outside caller in A and B. The potential recipient is the
tag wearer. The forecasts use the third annotated click, without waiting
for the rest of the series. They assume the labels and marks are available.

For each rise take the first eligible third click. Require an ongoing
rise from the first click through the third and no competing marked
series in the opening. Depth is the median over the preceding second.
Stop at the first whole second when depth reaches 1 m or less, or the
two-second decrease falls below 0.20 m. Fractional times below reflect
the position of click three relative to that grid. A stop can be a short
pause far from the surface.

The baseline knows depth, prior motion, pitch, elapsed rise time,
projected time to 1 m, recent call activity and the two gaps without
their order. The second ridge fit adds the first gap minus the second,
divided by their sum. Positive means quicker. The fitted coefficients
per training standard deviation were −0.832 s in A/C and −2.088 s in B.
Swapping reverses just the order at test time with the fit held fixed.
The primary outcome has no upper cap.

## Coverage and errors

Counts below follow the screens in order. All 14 planned motion files,
including the alternate 078b, verified. No candidate in these test
panels lacked a third mark or follow-up after selection.

| Panel | REC | Series | Clicks | Outside or anonymous | Gap <10 ms | Competing | No rise | Interrupted | Later in same rise | Scored |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 21 | 214 | 1,132 | 94 | 1 | 36 | 51 | 2 | 0 | 4 |
| B | 49 | 533 | 3,044 | 391 | 0 | 157 | 163 | 4 | 53 | 14 |
| C | 14 | 157 | 910 | 157 | 0 | 56 | 57 | 1 | 38 | 5 |

Mean absolute error in seconds. Each date with a score has equal weight.
The projection uses current depth and speed. The median uses training
durations alone. Wins compare the signed fit with the unordered fit.

| Panel | Wins | Projection | Median | Unordered | Signed | Swapped | Order hidden¹ |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0/4 | 73.144 | 7.243 | 27.576 | 27.744 | 27.485 | 27.425 |
| B | 7/14 | 18.205 | 52.816 | 30.603 | 29.852 | 30.474 | 29.772 |
| C | 2/5 | 74.905 | 157.618 | 69.795 | 69.962 | 69.935 | 69.999 |

| Date | Panel and tag | Quicker / scored | Unordered | Signed |
|---|---|---:|---:|---:|
| 2014-04-16 | A 106b | 0/0 | — | — |
| 2014-04-29 | A 119b | 3/4 | 27.576 | 27.744 |
| 2016-05-12 | A 133a | 0/0 | — | — |
| 2015-03-19 | B 078c | 1/1 | 4.192 | 3.004 |
| 2015-03-31 | B 090b | 10/11 | 15.005 | 14.924 |
| 2015-04-01 | B 091b | 1/1 | 70.331 | 70.158 |
| 2015-04-10 | B 100a | 1/1 | 32.883 | 31.323 |
| 2016-05-12 | C 133b | 3/5 | 69.795 | 69.962 |

On 106b the 33 outside series lost one short gap, 16 conflicts and
16 without a qualifying rise. On 133a, 13 of 21 conflicted and eight
lacked a rise. Neither empty date counts as a success or a failure.

## Four short interruptions on 119b

All times in seconds except gap difference in ms. Rise is the preceding
two-second depth decrease in metres. Lines count the S01 header as one.
The sustained column is a [later check](https://github.com/sotnik000/whales2human/blob/58649bf78e450c7fa750d167173a074e0705d11d/experiments/tilt-or-travel/earlier-plan.md#challenge-after-the-primary-readout)
on the same four predictions.

| Line | Gap 1 − 2 | Depth m | Rise m | Observed | Sustained | Unordered | Signed |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3508 | −19.17 | 6.49 | 0.43 | 0.95 | 3.95 | 56.48 | 56.77 |
| 3564 | +5.32 | 20.49 | 0.31 | 1.04 | 1.04 | 16.98 | 17.15 |
| 3565 | +15.71 | 20.22 | 0.44 | 2.03 | 2.03 | 21.35 | 21.43 |
| 3571 | +4.70 | 17.85 | 0.56 | 1.56 | 1.56 | 21.08 | 21.21 |

The only slowing opening preceded the **earliest** measured stop. The
rise resumed. Requiring three consecutive inactive checks puts that stop
**last**. The observed ranking reverses, yet both models still overshoot
every time and the signed model still loses by 0.167 s. These four
rises differ in depth and three forecasts fall within 34 seconds of
one another. They give little leverage on a biological response.

For the same unordered gaps the signed model predicts an earlier end
by 0.05–1.27 s when given quicker order. Refitting the other coefficients
also changed the predictions. Even on the three quicker openings the
signed fit predicts more time than the baseline.

All four orders survive perturbing each gap by up to 2 ms. S01 lines
3508, 3564 and 3571 have mutually unique, same-count wearer-labelled
copies on 119a at 3413, 3470 and 3477. Every corresponding gap agrees
within 2 ms, with the same opening order. The 119a minus 119b onset
offsets span 1870.1469–1870.1598 s. Line 3565 has no such copy.
Full-series matching uses later clicks only for this retrospective
check. It cannot establish the direct path, rule out echoes, locate the
source, or establish that a particular whale heard the sound.

## Can the apparent win on other tags survive a decoy?

B improved on all four dates by an average **0.750 s (2.45%)**. Three
dates have just one case each. Leaving out each date gives gains of
0.480–0.973 s. The descriptive 95% interval across all 256 ordered
date resamples is 0.127–1.374 s. Two of 16 date-wise gap reversals,
including identity, equalled or beat the gain. The 95th percentile was
0.765 s. In A and C both of two reversals equalled or beat the observed
gain. Neither single date supports a date interval or an omission test.

¹ **Order hidden**, added after seeing the imbalance. We retained the
size of the gap difference and gave every opening the training majority
sign (quicker in 36/53 or 23/35 training rises). In B, 13 of 14 already
quickened. Only line 2461 on 090b changed. The rise ended after 2.92 s.
The signed forecast was 24.06 s and the hidden-order forecast 20.51 s.
B's error fell to 29.772 s. Its apparent improvement over the baseline
can be obtained without observing the direction at test time.

| Panel and subset | Rises | Dates | Unordered | Signed |
|---|---:|---:|---:|---:|
| A quicker | 3 | 1 | 18.256 | 18.383 |
| A slower clicking | 1 | 1 | 55.537 | 55.824 |
| A surface | 0 | 0 | — | — |
| A underwater | 4 | 1 | 27.576 | 27.744 |
| B quicker | 13 | 4 | 30.484 | 29.697 |
| B slower clicking | 1 | 1 | 19.767 | 21.133 |
| B surface | 9 | 4 | 31.588 | 30.798 |
| B underwater | 5 | 1 | 10.276 | 10.384 |
| C quicker | 3 | 1 | 69.871 | 70.103 |
| C slower clicking | 2 | 1 | 69.682 | 69.750 |
| C surface | 3 | 1 | 93.886 | 94.172 |
| C underwater | 2 | 1 | 33.659 | 33.646 |

Only two B series had a wearer-labelled full match on another tag
(090b lines 2439 and 2448 with 2154 and 2163). Both rises ended
underwater. None of the nine surface cases had this source support.
Missing matches are uninformative about silence.

On 133b the [nine previously paired series](tilt-or-travel.md#did-the-nine-paired-series-fail-because-of-competing-marks)
occupy just two rises starting at file seconds 2736 and 16256. S19A
lines 3750 and 3886 supplied the forecasts and are the only two of
five C cases with a wearer-labelled match. Both quickened. Remaining
times were 223.23 s and 53.25 s.

## Challenges to the result

Gain in seconds (unordered minus signed error). Counts in parentheses
give test rises where eligibility can change. Rebuilding at other clock
offsets changes the selected series as well as the measured durations.

| Check | A | B | C |
|---|---:|---:|---:|
| Full time | −0.167 (4) | +0.750 (14) | −0.166 (5) |
| Cap at 60 s | −0.305 (4) | −1.048 (14) | −0.400 (5) |
| Motion 10 s earlier | −1.164 (3) | +0.579 (12) | +0.257 (6) |
| Motion 0.5 s earlier | −0.803 (4) | +0.533 (13) | −0.794 (5) |
| Motion 0.5 s later | −0.072 (2) | +0.372 (14) | −0.144 (6) |
| Require 0.40 m over 2 s | −2.813 (1) | −2.090 (10) | +0.534 (5) |
| Omit 061b from training | −0.007 | −0.051 | −0.011 |
| Omit repeated wearer from training | −0.262 | +1.863 | −0.304 |

Dropping 114b in A/C or 085a in B checks known repeated wearers.
Omitting 091b for clock uncertainty leaves +0.943 s in B. Substituting
078b for 078c leaves +0.604 s. All six outside series on 078b lack a
qualifying rise. Even motion ten seconds before click three retains much
of the B gain. The gain disappears when the busiest training date is
removed, with a stricter rise definition or under the minute cap.

Two extra checks were specified after the primary readout. Restricting
competing marks to the same REC changed zero selections. Requiring a
subsequent depth above 20 m before the recording cutoff removed zero
training or test rises. A later audit found a false deep
reading on 133b after estimated release. We withdraw this screen as
attachment evidence there. Raw arrival times,
masking, clock drift and caller identity remain unresolved.

**Decision.** No panel met the joint conditions. The plan required
at least ten rises, three dates and both gap orders on at least two
dates. Only one date in each panel had both. The forecast also had to
gain at least 1 s and 5%, beat both simple forecasts, survive date
omissions, improve on a majority of dates and clear the reversal check.
The failed forecast leaves the biological question open. A useful next
test needs independently assigned callers, both orders at comparable
depths on several new dates, and a stop definition that survives brief
pauses.

Codex reconstructed the marks and native motion, ran the tests and
checked them with a separate implementation that walks backwards through
the rise and fits by augmented least squares. All 23 case keys, outcomes
and both fitted predictions agreed to 10⁻⁸ s. This verifies the calculation
on the same sources.
