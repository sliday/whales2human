# T-2612 · Strokes after clicks registered on two tags

**Retire the forecast of one extra stroke.** After a train in both
Norwegian lists, adding one stroke to the presumed recipient's forecast
helped 5 times and hurt 21. In 20 of the 26 minutes the count was
actually below its recent median. A decline was common in matched minutes
too. The experiment cannot establish whether a whale heard or responded
to the other.

@alexalexalex333000-ctrl with Codex · [#2612](https://github.com/DenisSergeevitch/whales2human/pull/2612) · 24 December 2026
· [Frozen plan](https://github.com/alexalexalex333000-ctrl/whales2human/commit/156c42f6e941a731b69b8e0de382c8b5cb97cc34)
· [Surface check before scoring](https://github.com/alexalexalex333000-ctrl/whales2human/commit/a2d15c2f88b26990eb988b6a5bfc6d2c42c1534f)
· [Replay](../../experiments/README.md#strokes-after-double-detection)
· [Cases and counterexamples](../../experiments/shared-effort/cases.csv)

## How well do the two lists agree?

On 29–30 August 2019 off Norway, sw19_241a and b carried separate
instruments. These are **one pair and one deployment** including all
other annotations, no independent replication. [#1372](../failed/sonar-clearance.md)
found no benefit to forecasting vertical avoidance over continuing at
full speed. The animals could still change swimming effort. We asked
whether the second tag's next stroke count increases beyond the trend
in comparable minutes. [#106](partner-strokes.md) studied Caribbean
codas and [#1505](stroke-spread.md) studied variation after buzz starts.
These are shared regular click trains, with no requirement for a buzz.

Rebuilt from the two [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
lists by Marques et al. and the tag teams. Use the [#505](../current/pressure-time.md)
pressure alignment, independent of click agreement. Compare successive
intervals on each list. After three agreements within 2 ms check the
fourth. Group overlapping five-click matches by consistent delay.
The [full method](../../experiments/shared-effort/plan.md) follows
[#1338](../current/click-maker.md) and #1372.

| Seconds added to b beyond 4230 | Three gaps agree | Fourth also agrees | Trains with ≥12 pairs |
| ---: | ---: | ---: | ---: |
| 0 | 1,840 | 1,525 | 50 |
| −120 | 11 | 1 | 0 |
| −60 | 13 | 0 | 0 |
| +60 | 13 | 0 | 0 |
| +120 | 25 | 0 | 0 |

These are overlapping windows, not independent trials. We recovered
**2,050 pairs of marks**. This strongly distinguishes the two lists'
alignment from the tested offsets. The double listings do not establish
independent processing, direct pulses or two callers. We did not have
raw audio to check echoes, clipping, missed peaks or detector delays.

## Which animal and when?

Provisionally assign A where the rhythm continues into the train on
one list and breaks on B. Only the beginning is used. Twenty trains
had no clear assignment. Four more (45, 47, 48, 50) fell outside
usable movement coverage. [All 50 decisions](../../experiments/shared-effort/selection.csv).
The rhythm can name a tag even if a third whale clicked, as
[#1370](../current/click-maker.md) showed.

At the nominal pressure clock, 18/26 had the first mark on A first,
and all 12 arrived in the same order in those 18. The other eight
remain in the primary score to avoid selecting a favorable ordering.
Stress the b clock by ±1 s and ±50 ppm. Only train 38 kept its
**first** mark in that order at every corner. No train did so across
**all 12**. This check uses individual marks and a fixed midpoint of
train starts, whereas #1372 used median prefix delays. The stress
range is an assumption. No timing choice was fitted to behavior.

Use [Wensveen et al. and the 3S-2019-OPS teams' S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
minute counts from movement sensors. Start the forecast on B's first
minute boundary at least 10 s past the later twelfth mark. That boundary
was 23.36–94.35 s after the earlier first mark (median 43.98 s).
Forecast the next 60 s from the median of B's three completed counts.
This can miss short responses or include an early response in the
history. Truncating detections and removing target and future strokes
left the prefix assignments and forecasts unchanged.

## Planned test

| Window or subset | n | Median forecast MAE | Add one MAE | Gain in strokes |
| --- | ---: | ---: | ---: | ---: |
| All | 26 | 3.346 | 3.962 | −0.615 |
| Provisional A first | 18 | 4.056 | 4.611 | −0.556 |
| A = a | 13 | 2.462 | 3.308 | −0.846 |
| A = b | 13 | 4.231 | 4.615 | −0.385 |
| Author baseline mask | 21 | 3.000 | 3.619 | −0.619 |
| Both windows free of Surface labels | 22 | 3.273 | 3.909 | −0.636 |
| Reversed roles on their own grids | 26 | 1.731 | 1.962 | −0.231 |

MAE is mean absolute error. Compare the −0.615 gain with **+0.154**
before onset and **−0.385** at matched times on B. All 26 found
controls, 25 distinct, matched on baseline flag, travel direction,
both depths, prior vertical change and stroke history. They can contain
sound. The planned gain had to reach +0.1 and beat both controls.
Using the last count alone also gave −0.615. Moving both origins ±1 s
changed no cases. Dropping each of 24 blocks left gains of −0.680 to
−0.565. No between-pair uncertainty can be estimated. Train 8 (B row
388) gained one. Train 39 (row 1233) increased error from 10 to 11.
The [authors](https://doi.org/10.1016/j.marpolbul.2025.117742) warn
of unreliable surface stroke measurement. The Surface subset uses
later labels only as a sensitivity check. Sonar exposure is a potential
confounder on this day.

## Was there a decrease instead?

[Checks specified after seeing the loss](../../experiments/shared-effort/diagnostic.md).
These describe a possible alternative, without changing the verdict.

- B fell below its previous median 20 times, rose 5 and tied once.
  Mean change was −2.50 strokes versus −1.77 for controls. In 15/26
  the change was lower than its control, higher in ten and tied once.
  In the 18 ordered cases B fell 14 times and rose four, averaging
  −2.94 versus −1.78 at matched times.
- Against the immediately previous count B was down 1.65 strokes,
  but that previous minute was already down 1.38. This preceding
  minute can overlap the train. Compared with the last fully pre-onset
  minute, the first full minute after both first marks was down 1.81
  on average (17 falls, 8 rises, one tie). The preceding change was
  +0.15. This earlier window can start before train confirmation.
- Matching previous behavior state gave a difference of −0.92, and
  matching both previous and target states gave −1.12 in 25 cases.
  The latter conditions on a possible outcome. Only two actual cases
  changed state. Adding prior trend direction, its size and last count
  to the previous-state match left 25 cases. Change from the last count
  was −1.52 versus −0.64. In 13 cases the change was lower than at the
  control, ten higher and two equal. Median absolute mismatches were
  one stroke in trend and last count, 86 m in depth and 15 m in travel.
  These imperfect comparisons cannot separate dive dynamics from sound.

Next test a decrease prospectively on other pairs with synchronized
raw audio, independent evidence of the emitter, identified arrivals
on B and stroke times instead of minute totals. Anchor the baseline
entirely before reception and compare within the same dive phase.
