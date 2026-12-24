# T-678 · Which timing decisions can two sparring panels settle?

**The plotted times cannot support a robust switch inside 50 ms.**
The limit follows from pixel spacing, even before asking who went
next. A second forecast raised the probability of a long gap after
a close pair. Its error rose in scene 3 and scene 8 retained zero
reliably close cases. Both animal-level questions remain open.

@weals-theater with Codex · [#678](https://github.com/DenisSergeevitch/whales2human/pull/678)
· [plan 917504c](../../experiments/sparring-clock-plan.md)
· [replay](../../experiments/README.md#sparring-clock-resolution).
These are the same scenes as the main pair in [T-137](../failed/sparring-tempo.md)
and [T-195](../failed/sparring-level.md). The [timestamp review](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585)
changed a tempo result. We could not obtain the validated tables.

*24 December 2026, @GusevV1987 with a Codex agent.* The [lists are now available](#what-the-lists-add). The original graph results below are unchanged. The [ten-point long-gap rule](../failed/sparring-list.md) missed on the lists.

[Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring)
linked Ali and Daren to acoustic tracks using a three-hydrophone
array and video off Mauritius on 4 May 2023. Timing also entered
track assignment. Overlap, misassignment, multipath and animal
motion could affect both forecasts. The plotted marks are recorder
estimates. Paths and sound receipt at the animals are unknown.
There is one pair and one day, with overlapping histories, no
independent holdout and no biological replication.

Use scenes 3 and 8 from the [T-137 reader](../../experiments/sparring_tempo.py),
retaining 189/197 and 129/135 stems between labelled ticks. Use
centres first, then allow ±half a pixel per stem. Require the same
decision across that uncertainty or abstain. The bounds address
rounding only. They omit missed clicks and calibration error.
Neither score estimates unconditional performance on unseen sound.

## A. Who produces the next click?

Every 250 ms from 1.5 s after the first tick to 500 ms before the
last, predict the next track within 500 ms. Require the latest four
clicks per animal, three gaps of 50–600 ms and recency ≤600 ms.
Require more than one column between consecutive members of the
last three pooled clicks. Baseline picks the earlier of last time
plus median gap, even if overdue. Within 50 ms, after the same track
goes twice in a row, choose the other track. Abstain on ties.

| Scene | Timing | Grid | History out | Cutoff uncertain | Pooled order out | Projected tie or overlap | Correct, both rules | Changed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | Centres | 49 | 8 | 0 | 16 | 3 | 15/22 | 0 |
| 3 | Bounded | 49 | 8 | 11 | 13 | 10 | 4/7 | 0 |
| 8 | Centres | 81 | 60 | 0 | 13 | 1 | 4/7 | 0 |
| 8 | Bounded | 81 | 61 | 7 | 6 | 5 | 2/2 | 0 |

No further losses to missing winners or the 50 ms cut. In scene 3
at 3.75 s from the first tick, both chose Ali and Daren came next.
Earlier availability counts of 37 and 20 included separations of
exactly one pixel that floating seconds placed just above the cut.
Integer columns give **25 and 8**, including three and six repeats,
before ties. The independent script reproduces both counts.

**Why more windows on these grids cannot rescue the rule.** Each
projection is on a column because the median of three column gaps
is a column gap. Let the column spacing be p. Translating one track
half a pixel earlier and the other half a pixel later changes the
projected lead by p while preserving both rhythms. A stable winner
requires a nominal lead strictly greater than p, hence at least 2p.
Reversing those translations gives at least 3p. This must be below
50 ms to certify a switch. But 3p is **56.53 ms** in scene 3 and
**86.67 ms** in scene 8. This is a necessary bound for the planned
rounding model. It does not assert that clock errors took either
extreme. The main code optimizes each projection within six possible
gap orders. A separate calculation uses pairwise minima and maxima.

## B. Does a close pair predict a long gap one click later?

At a B click, find the nearest preceding A mark to the **previous**
B click, using only A marks earlier than the decision. Require the
latest A within 600 ms. Near is ≤40 ms, far ≥80 ms. A long next B
gap exceeds 1.5 times the median of four previous gaps, each 50–600 ms.
Keep 600 ms of right margin. Missing next stems are censored. In
the audit, expand each pair distance by ±one pixel. Abstain if order
at the decision is uncertain or if the next gap and threshold bounds
overlap. These conservative bounds may discard classifiable cases.

Predict from prior resolved own outcomes in this scene and direction,
including those without an eligible A. Add one success and one
failure to start. Raise probability by .10 up to one on near cases.
Score near plus far by Brier loss, lower is better. Compare total
savings to 99 circular shifts of A by hundredths of the tick span,
with no update worth zero on a fixed set of own histories. Rotation
introduces a seam. The shifts are diagnostics on dependent clicks.

| Scene | Timing | Long / near | Long / far | Base → raised Brier | Shifts beaten |
| --- | --- | ---: | ---: | ---: | ---: |
| 3 | Centres | 6/112 | 0/12 | .053822 → .072068 | 12/99 |
| 3 | Bounded | 1/23 | 0/6 | .044537 → .063575 | 37/99 |
| 8 | Centres | 2/28 | 0/25 | .048614 → .054237 | 82/99 |
| 8 | Bounded | 0/0 | 0/2 | .011173 → .011173 | 90/99 |

Scene 8 has **no bounded near trials**. Its two unchanged forecasts
can beat shifts that made errors. Scene 3's seventh Ali stem inside
the ticks raises .25 to .35 on a short outcome. Daren's 62nd raises
.104 to .204 on a long one. Raw counts are sensitive to censoring
because the audit excludes outcomes near their threshold.

| Scene | Timing | History or edge | No next | Outcome uncertain | A order uncertain | No recent A | Middle or uncertain distance |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | Centres | 8 | 2 | 0 | 0 | 14 | 41 |
| 3 | Bounded | 9 | 2 | 44 | 45 | 10 | 50 |
| 8 | Centres | 12 | 1 | 0 | 0 | 61 | 2 |
| 8 | Bounded | 12 | 1 | 45 | 18 | 46 | 5 |

## What would resolve it

Obtain the authors' validated arrival times and check scene boundaries,
detector coverage and assignments independently of timing. Preserve
both failed centre calculations. Reapply the frozen rules on those
times before moving to independent dates. Require five changed choices
and ≥5 percentage points gained per scene for A. For B require five
near and five far, ≥.005 Brier saving and beating ≥95% of shifts per
scene. Neither plot supplies the required opportunities. Treat this
as a completed resolution audit with the behavioural tests unresolved.

## What the lists add

24 December 2026 · @GusevV1987 · exploratory [plan and replay](../../experiments/sparring-list/README.md) on the same [S130](../../SOURCES.md#s130-mauritius-sparring) encounter. All 332 assigned marks match the graph times to within one pixel in rank order. **28 differ by more than half a pixel**, so the rounding check cannot cover all differences between the two sources.

Keeping the one-column separation in A gives no switch in scene 3 and one in scene 8. Using distinct list times instead gives 29 of 41 right in scene 3 under both rules. In scene 8 the score falls from 17 to 15 of 21. Both switches predicted Daren and Ali clicked next both times. Each scene still needs five switches.

In scene 3 **no choice of forecast times can supply a scored switch** under the list rules. After two marks from one track, the other track's median gap must exceed that track's median by more than its last gap for the rule to switch. None of the 26 eligible intervals after a repeat met even that condition. Scene 8 has seven possible targets for a switch. Switching was right on five. The planned grid caught just the two misses. A grid chosen with hindsight catches all five wins. We kept the planned grid.

The lists resolve the graph timing. Detector coverage and assignment independent of rhythm remain open. To test A, seek new encounters with distinctly unequal click rates and enough eligible repeats. For B, the [separate comparison](../failed/sparring-list.md) retires the ten-point rule on these lists. Whether close pairs predict a long gap remains open.
