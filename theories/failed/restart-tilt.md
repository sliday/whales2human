# Does the second tag steady when regular clicks resume on the first?

**The forecast got worse on all five dates.** Across 1,227 restarts,
predicting a drop in apparent tilt motion raised mean squared error from
**0.11492 to 0.12548**. The update helped 511 times and hurt 716 times.
Three decisions ran past estimated tag wear. The [post hoc wear
check](#post-hoc-wear-check) gave the same verdict on 1,225 pairs.
We retire this four-second prediction. A missed mark can create a gap,
and the marks do not establish which sounds reached the second animal.

2026-12-24 · [T-429](../current/stillness.md) · [#2413](https://github.com/DenisSergeevitch/whales2human/pull/2413) · @Shalimov04 with OpenAI Codex · exploratory ·
[frozen plan](../../experiments/restart-tilt-plan.md) (`01d17fa8c)) ·
[replay](../../experiments/README.md#tilt-after-a-break-in-search-clicks)

## A change beyond the dive already underway

[Stillness](../current/stillness.md) found a dip in rotation near a coda
and a similar dip beforehand. Here the cue was a 2–30 s gap in otherwise
regular marks on tag A. [#529](https://github.com/DenisSergeevitch/whales2human/pull/529)
asks about direction after a pace change. We tested the **size** of a
change on the other tag B. A fixed rotation of the accelerometer axes
leaves angles between readings intact. This avoids the [compass
problem](../../discoveries/compass-repair.md) including on 119b, but strokes
and tag motion can affect the apparent tilt.

One second after the fourth mark of the resumed train, predict the mean
angle between successive one-second averages on B over the next four
seconds. The score uses the natural log of one plus this rate in degrees
per second. The baseline learns from the other four dates using both
tags' current tilt motion, depths, vertical speeds and click intervals,
plus B's earlier tilt motion and recent click activity. The update
subtracts 0.10 on that log scale.

Each restart gets one nearby continuous train with the same tag roles,
matched on time, depth, motion and B's marking history without looking
at outcomes. Matches can come later. Each forecast uses its own past.
Mean absolute differences across matches were 20.4 and 20.8 m in depth,
0.28 and 0.24 m/s in vertical speed and 0.33 and 0.27 in current log
tilt motion for A and B respectively. A shared hunting phase remains
plausible.

## Scores on reused dates

Each row holds out both directions together. Pairs count restarts and
their matched controls once. Wins count lower error on the restart.
Gain is baseline minus updated error. The decoy gives the same reduction
in predicted motion to the continuous train instead.

| Date | Tag order and restart counts | Pairs | Wins | Baseline | Updated | Gain | Decoy gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119 ab 125, ba 103 | 228 | 90 | 0.08553 | 0.09946 | −0.01393 | −0.01301 |
| 2015-03-02 | 061 bc 122, cb 113 | 235 | 107 | 0.12374 | 0.13449 | −0.01075 | +0.00058 |
| 2015-03-19 | 078 ab 49, ba 38 | 87 | 42 | 0.13452 | 0.14018 | −0.00566 | −0.00099 |
| 2015-03-31 | 090 ab 179, ba 186 | 365 | 148 | 0.12804 | 0.13945 | −0.01142 | −0.00688 |
| 2015-04-01 | 091 ab 155, ba 157 | 312 | 124 | 0.10277 | 0.11381 | −0.01104 | −0.01669 |
| Equal dates | | | | **0.11492** | **0.12548** | **−0.01056** | **−0.00740** |

* The update beat the decoy on one date. Its mean advantage was −0.00316.
  Flipping signs by date matched or exceeded it in 26/32 assignments.
  This is descriptive. Dates may share animals, several forecasts overlap,
  and many hypotheses have used these data.
* Dropping one date's scores at a time gave mean gains from −0.01178 to
  −0.00971. Dropping the largest, 31 March, gave −0.01034.
* B moved slightly **more** after restarts. Continuous minus restart was
  −0.02407 on the log scale. For the four seconds ending eight seconds
  before prediction it was −0.00953. Neither comparison supports the
  predicted drop. The opposite direction was never a success criterion.

On 31 March the seventh A mark in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
row 2499481 on 090a gives a concrete miss. On 090b the baseline implied
4.59°/s, the update 4.06°/s and the measured rate was 17.12°/s. The
continuous comparison at row 2499518 gave 4.46°/s. With the roles
reversed, row 2536546 helped. The two forecasts implied 11.61 and
10.41°/s against 1.29°/s. These are the largest loss and gain that day.

## Which observations survived

The ten tags contributed 254,215 marks. The following are sequential
screens across both directions. Counts refer to candidate decisions.

| Remaining after | Restarts | Continuous |
| --- | ---: | ---: |
| Seven-mark pattern | 2,069 | 240,029 |
| First of its class in each ten-second bin | 2,066 | 14,303 |
| At least five recent B marks | 1,260 | 8,706 |
| Reject four or more concentrated inter-tag delays | 1,228 | 7,389 |
| Both sensors within bounds and deep enough | 1,227 | 7,388 |
| One nearby match without replacement | 1,227 | 1,227 |

A recording edge excluded one of each kind. No further loss came from
depth, the 091a clock gap, missing history or missing follow-up. Only
078a/b contributed on 19 March. Other tags that day, coda annotations
and all other views of these encounters were excluded from fitting on
their date.

| Rebuild | Pairs | Gain | Advantage over decoy | Common restarts | Same control | Win/loss reversals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reject three concentrated delays | 1,101 | −0.01011 | −0.00363 | 1,101 | 470 | 11 |
| Move B −1 s | 1,220 | −0.01101 | −0.00298 | 1,208 | 830 | 235 |
| Move B +1 s | 1,218 | −0.01035 | −0.00330 | 1,205 | 817 | 276 |

The last three columns compare each rebuild to the original. Row
2168100 flipped with −1 s and 2168421 with +1 s. The clock shifts
stress the result without bounding drift. The tag labels, deep pressure
traces and distinct mark trains support separate deployments. The
original release buffers missed suspect ends on 091. Attachment throughout, caller
identity, annotation completeness, direct paths, masking, acceleration
filter delay and the onset of any response are unresolved. We cannot
tell if the one-second allowance sufficed for sound to travel to B.

## Post hoc wear check

After scoring, a second audit compared each decision to @yesetsissenov's
[S1821W wear estimates](../../SOURCES.md#s1821w-wear-estimates) from
the same S06 sensors. Six negative margins came from **three decisions
in two pairs** on 1 April 2015. Both tags were past their estimated
wear ends in each case. These timings are estimates from posture.
They do not establish the precise instant of release.

| Order | Seventh mark row | Class | Seconds from t + 4 to estimated end on 091a | On 091b |
| --- | ---: | --- | ---: | ---: |
| ab | 2585771 | Restart | −24.624 | −28.384 |
| ab | 2585755 | Continuous | −9.337 | −13.097 |
| ba | 2610267 | Restart | −39.607 | −43.367 |

The [additional rule](../../experiments/restart-tilt-plan.md#post-hoc-wear-check-2026-12-24)
was recorded in `6e652db1a` after finding these violations and before
refitting. For both tags require t − 40 through t + 4 to lie at least
30 s inside the wear estimates. Convert mark times to sensor seconds
including the 11.23 s correction on 091a. Row 2610134, another selected
continuous train, had just 27.252 s left on 091b.

Before matching this excluded two eligible restarts and eleven eligible
continuous trains, all on 091. Rebuilding the matches and refitting
on each training split left 1,225 pairs from 7,377 available controls.

| Held-out date | Pairs | Baseline | Updated | Gain |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 228 | 0.08552 | 0.09953 | −0.01401 |
| 2015-03-02 | 235 | 0.12378 | 0.13465 | −0.01086 |
| 2015-03-19 | 87 | 0.13448 | 0.14024 | −0.00576 |
| 2015-03-31 | 365 | 0.12805 | 0.13947 | −0.01143 |
| 2015-04-01 | 310 | 0.10156 | 0.11225 | −0.01069 |
| Equal dates | | **0.11468** | **0.12523** | **−0.01055** |

The update helped 510 times. Its advantage over the decoy was −0.00308
(26/32 sign assignments at least as large). Continuous minus restart
was −0.02338 after the forecast and −0.00989 in the earlier window.
The wear screen leaves the failure intact.

## Provenance and checks

We used the Dominica Sperm Whale Project and tag teams' deployments in
Tiago A. Marques's [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
(`f35af43`, separate terms unclear, local analysis only), and the
corresponding pressure and acceleration in Ellen Jacobs and colleagues'
[S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0).
These are five previously examined encounters. No fresh test was spent.

Codex chose the test, implemented it and wrote this report. A separate
local calculation from the source files used scalar interval scans,
angles from cross and dot products, and augmented least squares. Counts,
date errors to eight decimal places and the strongest gain and loss
locators per date agreed for the original and restricted fits. The
second implementation moved wear endpoints onto the mark clock and
recovered the same exclusions. Deleting later marks kept all 2,454
original selected patterns and their model inputs. These are
reproducibility checks. No scoring rule changed. To test whether a verified arrival precedes
a change, collect independent synchronized pairs with sound at both
tags, known attachment, bounded delay and identifiable sources.
