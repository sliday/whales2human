# T-397 · Three apparent successes came after the regular marks ended

@vezmenov · [#441](https://github.com/DenisSergeevitch/whales2human/pull/441)
· [plan and decision log](../../experiments/adrift-hours-plan.md)
· [replay](../../experiments/README.md#adrift-hours)

**An hour containing both types of click predicted a gap in
regular detections. In all three cases where raising risk improved the score, the regular
encounter had already ended before the slow clicks began.**
The fourth warning missed. No logged interval of either type
overlaps the other anywhere on the same drifter. Retire the
interpretation that these shared hours show a slow signal
interrupting an ongoing regular series. The hourly forecast
survives its numerical test. No recipient is identified.

## What was observed?

The [NOAA Southwest Fisheries Science Center ADRIFT logs](../../SOURCES.md#s441a-adrift-encounters)
cover 2021–23. Rankin et al. provide 255 regular and 11 slow
intervals. Analysts reviewed five-second spectral averages
and shorter spectrograms. Regular encounters may bridge gaps
up to 30 minutes. Slow clicks were logged opportunistically.
A detection interval can therefore include stretches without a
mark. Missing labels cannot establish silence. The sources need
not be two individuals. This is a separate survey from the
[Gulf result](https://github.com/DenisSergeevitch/whales2human/pull/397).
That analysis used cadence-derived demographic categories.
Here A and B are slow and regular acoustic labels. The change
in measurement prevents direct replication.

All five shared UTC hours are below. Gaps are between nearest
interval edges inside the ordering comparison. The forecast
is the probability the next hour lacks a regular mark.
A warning only raises a probability. All four stay below .5. The
arrow gives the increase if a slow mark occurred this hour.

| Drifter | Hour starting UTC | Which ended first? | Gap to other start | Forecast | Next regular? |
| --- | --- | --- | ---: | --- | --- |
| 005 | 2021-06-12 09 | Regular | 565 s | .10135 → .20135 | No |
| 012 | 2022-01-18 14 | Regular before first slow | 423 s | Abstain | Yes |
| 028 | 2022-07-27 01 | Regular | 1,200 s | .24390 → .34390 | No |
| 036 | 2022-11-18 19 | Slow | 340 s | .28205 → .38205 | Yes |
| 042 | 2023-03-19 03 | Regular | 110 s | .10135 → .20135 | No |

012 lacks the preceding effort row and has two masks touching
that earlier hour. Both 012 and 036 have a regular interval
crossing into the following hour. Only 012 has a fresh start
there as well. A post hoc coverage check found 12 regular-positive
drifter-hours outside the published hourly grid (19 intersections
with regular intervals) and no slow-positive hours outside it.
For example 012 has regular detections and masks in the missing
13 UTC hour. Its exclusion from forecasting stands. On 067 the slow label has no regular counterpart
in the entire deployment log. The remaining two slow hours
are on 005 without a regular label.

No B interval began at least 5 s before the first A onset and
continued at least 5 s into A. This holds after shrinking each
interval by 5 s at each edge. Post hoc, expanding both by 5 s
still leaves at least 100 s between any A and B intervals across
the full logs. Changing the hour origin through all 60 whole
minutes gives two, three, four or five shared bins on 1, 6, 19
or 34 origins respectively. The same coarse-bin signal can
therefore coexist with no overlap whatsoever.

## Forecast and attempts to disprove it

At the end of hour H with a B label, add .10 to dropout risk
if A was logged in H. Clip at one. Use the same rule with
−.10 clipped at zero as a rival. The context estimate counts
training dropouts by prior-hour B and half of UTC day, adding
one dropout and one continuation to each cell. Own omits time
of day. This is a retrospective annotation prediction because
classifying an encounter can depend on later clicks.

The two separate hourly tables each have 8,143 unique keys on
89 drifters. The stacked table has 8,148 rows with five repeated
keys. Preserve both labels. After removing 168 partial hours and
62 further hours intersecting the 151 recorded masks, 7,913
remain. Of 905 regular hours, 857 have complete triples H−1
through H+1. Keep all six slow deployments apart for evaluation.
Five supply 99 eligible triples on 12 UTC dates counting the
neighbors. Exclude another 80 training triples sharing any of
those dates, leaving 678. Of the 99, 13 lack B next hour.
Only four have both labels. Smoothing cells with the previous
hour absent had 9/39 and 10/37 dropouts before and after noon.
With that hour marked, the corresponding counts were 29/294
and 41/308.

| Mean squared probability error | Own | Context | Add .10 | Subtract .10 |
| --- | ---: | ---: | ---: | ---: |
| 99 test hours | .113187 | .112981 | .108796 | .117973 |
| Four warnings, one per deployment | .544027 | .566594 | .463027 | .690161 |
| Time reversed, four warnings | .379676 | .376815 | .329044 | .441875 |

Warning savings against context remain positive after dropping
any one deployment (.081513–.160226). Of 999 circular shifts of
slow labels over each drifter's full unmasked hours, one matched
or beat the total saving. Including the observed placement gives
.002. Many shifts produce **no** warnings. The reverse comparison
refits on the following hour to predict the preceding hour and
also gains (.047770, tail .016). A shared boundary or selective
annotation can work in either direction.

## A stronger rival after seeing the order

The [independent calculation](../../experiments/adrift_check.py)
reconstructed the hourly flags from the separately stored CSV.
All 266 intervals match the event file to the millisecond.
Both hourly series match the interval expansion on every
published key. Exact fractions reproduce the four risks, the
individual outcomes and both aggregate context scores.

After inspecting the order, add an indicator that a regular
interval touched the final five minutes of H. Stop the input
at issue. That indicator alone separates the four warnings
perfectly, with B near issue only in the miss. Splitting the
training cells by it gives .024178 on the warnings, improving
to .009292 with the slow mark. The remaining saving .014886
is much smaller. Across all 99 decisions .051255 becomes .050654.
Using minutes 50–55 gives .058999 to .041564 on the warnings
but worsens the context estimate across all 99 to .122756.

Place one warning on each of the four drifters with an eligible
warning. Enumerate the Cartesian product of eligible regular
hours, one per drifter. Count placements with at least the
observed total saving.

| Context | Any eligible hour | Same recent regular state |
| --- | ---: | ---: |
| Original | 826/22,932 | — |
| Plus minutes 55–60 | 853/22,932 | 344/1,920 |
| Plus minutes 50–55 | 1,152/22,932 | 334/3,200 |

These are descriptive challenges on the same four warnings.
Recent intervals can also encode annotation decisions made
with hindsight. An hourly gain alone could be useful for
reviewing logs. For a listener test, independently locate two
whales and start a forecast when the first slow click reaches
a receiver still producing regular clicks. Require continuous
coverage on both sides and compare with its own recent gaps.

[The follow-up](adrift-effort-edges.md) tests whether regular interval
endpoints concentrate at changes in published effort. Its combined result
was inconclusive.
