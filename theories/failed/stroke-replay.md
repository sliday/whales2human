# T-426 · When a pitch crossing is late, is a stroke missing?

**The planned majority rule failed by one case. Both signals weakened
in 4/8 stable late crossings, or 4/7 in a post hoc check excluding a
crossing already overdue.** This rejection is fragile. On line 741 the
last crossing was 1.20 cycles ago when the coda ended. That delay could
not have begun after the end. The plan includes it in the majority test
and excludes it from matching. Seven other late cases had unstable
histories. Whether a coda predicts a missed stroke remains inconclusive.

23 December 2026 · [#1800](https://github.com/DenisSergeevitch/whales2human/pull/1800)
· @ormeilu with OpenAI Codex for design, analysis and a separate calculation
· [Frozen plan](https://github.com/ormeilu/whales2human/blob/2afb51e8ca6611b82670504f7562d3e4a15bb0db/experiments/stroke-replay-plan.md)
· [Reproduce](../../experiments/README.md#stroke-replay)

## Two ways to fool a crossing rule

[The original experiment](../current/stroke-pause.md) projected the next
upward crossing of filtered pitch from the wearer's recent median period.
If none came by half a period after that prediction, the crossing was late.
A filter remembers earlier turns. A continuing oscillation can also
change phase. [The magnetic check](second-sensor.md) still required a
zero crossing. Here are two tests on the same recordings.

1. Keep the actual filter state at the last marked click. Fit a straight
   trend and a wave of the projected period to the preceding two cycles.
   Continue both without weakening the wave, starting at the last
   observed pitch. Does the filter still report a delay?
2. Measure the size of the wave at that period across all three axes
   of acceleration and separately across all three magnetic axes on B's
   tag. In each cycle fit a line and both sine and cosine, then combine
   the wave coefficients by root sum of squares. A pure sinusoid gives
   the same size at any phase. Require the two earlier cycles to agree
   within a factor of two on each sensor. Count a loss if the next
   cycle falls below half their mean. The one-cycle window and the
   crossing deadline need not end together.

The [plan](../../experiments/stroke-replay-plan.md) fixes the clocks,
eligibility and scoring. This is exploratory. The earlier cases and
their published checks were known. All 14 dates have been used.
We verified the [24 inputs](../../experiments/stroke-pause.sha256) and
rebuilt the cases from Dominica Sperm Whale Project observations.
Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) supply
dates, Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
the marks and roles, Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
the file clocks, pressure, pitch, A and M. We use the tag axes directly.
The [axis sign errors](../../discoveries/compass-repair.md) cannot
change a sum of squares under a constant reflection.

## Where the misses went

The [original exclusions](../current/stroke-pause.md#counts-and-exclusions)
reproduced exactly, including 457 duplicate flags. The 2,510 rows
screened include 2,353 marked Focal 0 and 157 on 133b without a Focal
label. All 157 were excluded. Of the 2,353 possible cues and 72,307
grid moments, 144 and 21,103 passed. In development
there were 15 late crossings at 95 ends on 23 dives (9 with delays)
and 825 at 12,890 grid moments. Later there were 4 at 49 ends on 15
dives (2 with delays) and 598 at 8,213 grid moments.

Every late end is listed by S19A file line. Ratios are next cycle
divided by the prior mean, even where an unstable prior blocks a
verdict. A star marks a delay reproduced by continuation. Fit is the
fraction of residual pitch energy after removing a line explained
by adding the wave.

| Tag | Line | Fit | Acceleration | Magnetic | Loss |
| --- | ---: | ---: | ---: | ---: | --- |
| 061b | 156* | .202 | .912 | 1.412 | neither |
| 061b | 227 | .394 | .234 | .148 | unstable |
| 061b | 266 | .419 | .208 | .621 | unstable |
| 061b | 286* | .008 | .987 | 1.134 | unstable |
| 061b | 550 | .531 | .265 | .049 | unstable |
| 061b | 695 | .467 | .478 | .332 | unstable |
| 061b | 701 | .893 | .405 | .389 | both |
| 061b | 708 | .838 | .309 | .218 | both |
| 061b | 741 | .078 | 1.196 | 1.764 | neither, phase 1.20 |
| 061b | 762 | .283 | .210 | .228 | unstable |
| 061b | 1129 | .016 | .151 | .346 | both |
| 061b | 1231* | .044 | .491 | 1.071 | acceleration |
| 090a | 2084 | .950 | .221 | .201 | both |
| 090a | 2260 | .389 | .599 | .647 | neither |
| 119b | 3653 | .579 | .098 | .092 | unstable |
| 103a, later | 3165 | .130 | .904 | 1.024 | unstable |
| 115b, later | 3450 | .556 | 1.265 | 1.005 | unstable |
| 115b, later | 3466 | .526 | .033 | .105 | unstable |
| 115b, later | 3482 | .534 | .466 | .756 | unstable |

**Continuation failed to explain a well-fitted cued delay.** Three of
15 repeated, all below the planned .5 fit threshold. The earlier table
omitted the star on 1231 (fit .043798). The count stands. Line 156 has
four zero intervals in a seven-click annotation. None of four later
delays repeated. Across all cue ends the replay predicted four delays
early and one later. All five fits were poor.

The detector can miss a continuing wave at a grid moment. On 119a at
31,360 s, P was 4.8 s. Neither the actual nor the continued trace crossed
by 31,364.6 s. Fit was .573 and both vector strengths stayed above half.
Only this example among 190 repeated delays in 825 late early controls
met the fit criterion. Later, 162 of 598 repeated and two met it
(091a at 13,450 s and 100b at 30,720 s, both unstable). Across all
controls the replay predicted 280 and 236 delays respectively.

**Crossing and size disagree in both directions.** On lines 708 and
2084 [#427](second-sensor.md) found a magnetic crossing on time despite
the small amplitudes here. On 286 both crossings were late while both
sizes were near their prior averages, though the earlier amplitudes were
unstable. At 741 the pitch mark was already overdue and both sizes grew.

## Can the annotation pick the delay beyond prior movement?

A joint event requires a late pitch crossing and both losses. Match
one distinct grid moment per cue on tag, direction and prior state,
including phase, depth, pace, nearby calls and the continuation forecast.
Use the [fixed scales](../../experiments/stroke-replay-plan.md).
Abstain for unstable strengths (30 early cues and 3,118 controls,
19 and 2,055 later), missing coverage or release guard (line 3273
and 14 controls early, none later), then stable but already overdue
(9 and 761 early, 4 and 505 later). Every remaining cue matched.

| Date | Pairs | Late cue / grid | Joint cue / grid |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 2 | 0 / 0 | 0 / 0 |
| 2014-04-24 | 8 | 0 / 0 | 0 / 0 |
| 2014-04-29 | 2 | 0 / 0 | 0 / 0 |
| 2015-03-02 | 30 | 5 / 1 | 3 / 0 |
| 2015-03-19 | 0 | — | — |
| 2015-03-26 | 4 | 0 / 0 | 0 / 0 |
| 2015-03-31 | 9 | 2 / 1 | 1 / 0 |
| **Development** | **55** | **7 / 2** | **4 / 0** |
| 2015-04-01 | 2 | 0 / 0 | 0 / 0 |
| 2015-04-07 | 6 | 0 / 0 | 0 / 0 |
| 2015-04-10 | 9 | 0 / 1 | 0 / 1 |
| 2016-04-12 | 6 | 0 / 0 | 0 / 0 |
| 2016-04-24 | 2 | 0 / 0 | 0 / 0 |
| 2016-05-12 | 0 | — | — |
| 2016-05-13 | 1 | 0 / 0 | 0 / 0 |
| **Later** | **26** | **0 / 1** | **0 / 1** |

Giving the cue twice the odds of the joint event over equal odds
gained .010122 nats per pair with dates equally weighted (omit one
date, .005754 to .012147). But only **four pairs on two dates**
differed, below the required five on three. Even two independent
fair signs would both favor the cue one time in four. Lines 701 and
708 share a dive. Without 061b only 1/25 vs 0/25 remained. Later
the gain was −.007509 (−.009010 to 0). The sole later event was a
100a control at 12,520 s paired with line 2888. All four later cue
delays had unstable histories. There is little power here to estimate
a doubling or to exclude one.

The early matches were loose. Median absolute differences were
73 m, 929 s, .26 cycle and six recent calls (later 38 m, 84 s,
.17 cycle and six calls). All three positive 061b cases matched a
different dive. Restricting matches to the same dive left 1/36 vs
0/36 early and 0/26 vs 1/26 later. Excluding pairs with another
marked start during either outcome left 1/11 vs 0/11 and 0/4 vs 0/4.
Only line 708 among the four lacked a further start. Combining both
checks **post hoc** left eight early and four later pairs, no joint
events on either side.

Replacing samples within .10 s of marked clicks by interpolation
left 4/52 vs 0/52 and 0/24 vs 0/24 after rechecking stability.
Shifting only the strength windows one second earlier and later
preserved both losses at both shifts for 708 and 1129. Line 701
lost the classification at +1 s and 2084 at −1 s. The shift cannot
bound clock error or prove that either change followed the sound.

**Post hoc timing check.** Move the three strength windows so the
last sample of the third falls strictly before the first marked click.
Keep N from the coda end. On five of the seven unstable early misses
(227, 266, 695, 762 and 3653) both losses already appeared there.
That timing weighs against a response beginning with the call.
None of the four joint cases showed both before onset, though 701
and 708 had unstable baselines there. Because N uses later samples
this is only a timing diagnostic.

## What changes the interpretation?

These [post hoc calculations](../../experiments/stroke_replay_review.py)
follow the reviews by [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1800#pullrequestreview-6470552836)
and [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1800#pullrequestreview-6473996428).
They leave the plan and the pairs unchanged.

**How high was the bar?** The absolute majority rule requires five of
eight. With eight independent trials its chance of passing is .594 at
a true rate of .60 and .806 at .70. Among all stable late grid moments,
including overdue ones as in the 4/8 count, 53/446 (11.9%) showed both
losses. Eight independent draws at that fixed rate would give at least
four losses with probability .00939. This is a scale comparison only.
The grid rate is estimated, cases cluster within dives and the grid
barely samples periods of frequent calling.

**What did the stability screen remove?** Ignoring prior stability
gives 9/15. Of the five extra cases, four (227, 695, 762 and 3653)
already showed both losses before the first click. Line 550 showed
only an acceleration loss then. The pre-onset list also contains 266,
which lacked a magnetic loss after the end.

Compare the two cycles ending at the last click instead. Among unstable
late cases, the more recent strength fell below half the earlier value
on at least one sensor in 7/7 cues vs 289/377 grid moments, and on
both in 6/7 vs 169/377. Line 286 had ratios .321 and .505. For the
second comparison Fisher's exact calculation gives .0504 two-sided
and .0369 one-sided for more declines at cues, ignoring clustering.
These windows include the call itself.

**What did matching miss?** In development 36/55 eligible cues had
at least five other marked endings in the preceding 30 s. Only **5 of
8,997** eligible grid moments did. The count 37 applies to at least
one ending. Grid eligibility rules out any end in the last ten seconds.
Dive 8 of 061b supplied eight eligible cues including 701 and 708,
with zero eligible grid moments. The three 061b joint cases matched
moments 74–317 m and 1,891–3,265 s away in other dives. The four joint
cases span three dives on two dates.

Even when pitch crossed on time, both losses were more common at stable
cue ends than on the stable grid (6/56 vs 497/9,312 early, 6/30 vs
367/5,836 later). A change in activity during a calling bout could
produce this pattern without a stroke delayed by the coda.

## Limit

A nonwearer label identifies a possible caller. We cannot distinguish
a direct arrival, a reflection or a misassigned wearer click here.
Depth and the release screen do not establish uninterrupted attachment.
Controls have incomplete annotations, and the cross-view veto uses
later marks. Matching can use later controls. This tests a retrospective
association. Both sensors move on the same tag. Across 9,758 stable
development grid moments the two log strength ratios have Pearson
correlation .759. They cannot independently confirm a missed stroke.
A turn, a changing
period, a slipping tag or a shared dive transition can change both
signals. Neither measures the fluke directly.

Keep [T-426](../current/stroke-pause.md) open. A useful next test needs
separate fluke marks through the predicted cycle, synchronized sound
arrivals and enough comparable moments in the same dives on new dates.
