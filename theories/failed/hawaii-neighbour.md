# T-2574 · Which click train helps predict the next ten seconds?

**Retire the 10% adjustment toward the track with the closer array delay.**
Across three Hawaiian encounters, that forecast beat repeating the latest ten
seconds. Averaging the target's own last two measurements did better in July and
October and across the three dates. The nearer track beat this baseline in
September, when the farther one did even better. A separate set of encounters supplied only **one** measurable outcome.

[@karasunokami · #2574](https://github.com/DenisSergeevitch/whales2human/pull/2574)
· [T02](../current/shared-rhythm.md) · [Plan as committed before scoring](https://github.com/karasunokami/whales2human/blob/a4a842b08bba9ba0730d2f145f452d1667213a03/experiments/hawaii-neighbour/plan.md)
· [Replay and every miss](../../experiments/README.md#hawaiian-three-track-forecast) · 24 December 2026

## What the array can tell us

Imagine three trains of clicks arriving from different directions. One train, B,
has just become less regular. Should we predict what happens next from its own
recent rhythm, or also use another train? If the choice of train matters, the
one closer in delay should improve on treating both other trains alike.

We reused [NOAA PIFSC HICEAS 2017, prepared for DCLDE 2022](https://doi.org/10.25921/e12p-gj65)
([S08](../../SOURCES.md#s08-hawaiian-array)). The direction measure is the
difference in arrival time between ends of the array. We rank the absolute
differences from B in that measure. The terms **near** and **far** refer only
to that ranking. Tracks may switch or split. Array geometry, left/right
ambiguity and unknown distances prevent identifying the nearest animal or what
reached it. A click recorded at the array need not have reached B by the cutoff.

[Earlier tag work](https://github.com/DenisSergeevitch/whales2human/pull/2446)
found a stronger simultaneous than forward signal. [Removing clicks on both tags](https://github.com/DenisSergeevitch/whales2human/pull/2458)
can produce that contrast. Here each track keeps its own measurements.
The Hawaiian encounters are separate from those tags, [T-568](search-jitter.md)
and the [Gulf of Maine test](https://github.com/DenisSergeevitch/whales2human/pull/2570).
This exploratory comparison reuses all three scored encounters of
[T-1171](../current/side-by-side.md) and separate detections previously studied
by [T-1415](../current/hawaii-coda-effect.md). It adds no new audio.

## How the forecasts fared

At a ten-second boundary, we measure irregularity by the middle half's width
in log seconds between consecutive clicks. Each of the last two bins must
contain at least eight qualifying gaps per track. We move B's latest value
10% toward the near track, the far track, or the mean of those two values
(the **scene** forecast). We also try B's last value and the average of B's
last two values. No fitted parameters. We score the absolute difference from
B's spread in the next ten seconds. Lower is better.

| 2017 UTC | Attempts | Scored | B last | B two-bin mean | Near | Far | Scene | Near wins / losses vs scene |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 16 | 359 | 201 | .147171 | .132295 | .139923 | .144559 | .141580 | 110 / 91 |
| September 18 | 463 | 246 | .185506 | .184252 | .180081 | .178543 | .178484 | 108 / 138 |
| October 28 | 966 | 456 | .173027 | .163333 | .169094 | .169092 | .168227 | 218 / 238 |
| **Equal date weight** (counts summed) | **1,788** | **903** | **.168568** | **.159960** | **.163032** | **.164064** | **.162764** | **436 / 467** |

The forecast must beat the scene by at least 1% and beat all comparisons
overall and after each one-date omission. We score the midpoint prediction
before averaging errors. Omitting October, which supplied 456 outcomes,
leaves a +0.019% gain over scene. Omitting July gives −0.710% and
omitting September gives +0.255%.
Only three encounters inform these ranges. Multiple roles can share the same
instant and adjacent windows share history. There were no ties.

| Near gain, positive is better | All | Range omitting one date |
| --- | ---: | ---: |
| Against B last | +3.284% | +2.610 to +3.809% |
| Against B two-bin mean | −1.921% | −4.529 to −0.457% |
| Against far | +0.629% | −0.443 to +1.477% |
| Against scene | **−0.165%** | −0.710 to +0.255% |

**Largest miss relative to the scene.** On October 28, 12,450 seconds into
the table, B (1602) went from .210 to .279. The nearer track (1582) was at
.948 and the farther one (1576) at .050. B's next spread fell to .062.
Near predicted .346 and scene .301, giving errors .284 and .239.
A decline had already begun in a July 16 miss at 1,460 seconds.
B (85) fell from .690 to .370 and then to .111 while the nearer track (86)
was at .827. A donor can pull a forecast away from an ongoing change.

## Attempts to disprove the result

* At ≥2 ms pairwise separation and stable ordering, 86, 131 and 235 windows
  remained. Near **did** edge out scene, .156956 against .157248 (+0.186%).
  The sign is sensitive to which triples qualify.
* For 29, 41 and 74 windows the same donors were measurable ten to twenty
  seconds after the cutoff. Ordinary near versus scene gave .190836 against
  .190697 (−0.073%). Substituting the later donor values gave .193172 against
  .192498 (−0.350%). Neither contrast supports a directional interpretation.
* The independent [standard-library recount](../../experiments/hawaii-neighbour/recount.py)
  reproduced every primary date's attempts, scores, wins and losses with
  hand-computed quantiles and an exhaustive comparison of gap sequences.
  [Truncating tracks](../../experiments/hawaii-neighbour/check.py) at each cutoff
  preserved all 1,788 primary forecasts. Tracking the September 4 detection
  again on its prefix preserved all three forecasts. These checks start from
  derived tables. They cannot verify the original detector or caller identities.

## What went missing

The [plan](../../experiments/hawaii-neighbour/plan.md) lists every table and
screen. A starting opportunity below is a B track with an eight-gap latest bin
at t ≥ 20 s. Track and click counts are after upstream selection and repeat
removal. The challenge starts from all tracks returned by the tracker, while
the primary file retains only T-1171's published tracks.

| Stage | Primary | Separate challenge |
| --- | ---: | ---: |
| Tracks / retained arrivals | 3,562 / 207,420 | 733 / 29,511 |
| Starting opportunities | 9,788 | 682 |
| Missing second qualifying bin or delay | 4,663 | 457 |
| Could not establish track availability from the past | 41 | 3 |
| B histories left | 5,084 | 222 |
| Fewer than two eligible donors | 2,859 | 217 |
| Ambiguous rank or insufficient separation | 437 | 2 |
| Excluded by copy check | 0 | 0 |
| Forecasts issued | 1,788 | 3 |
| B follow-up unavailable | 885 | 2 |
| Scored | 903 | 1 |

Follow-up was missing in 423/871 primary cases when the nearer spread exceeded
the farther one and 462/917 otherwise (challenge 1/1 and 1/2). A train could
turn, become masked, fall outside the gap screen or run out of coverage.
We cannot infer silence or assume random loss. [Changing reflections](moving-search-copy.md)
can pass the copy check, and [tracking choices](../current/past-phase.md)
can change the sign of a small effect.

**Separate challenge, inconclusive.** We excluded six of 42 tables on July 15
and September 19 to avoid sharing primary encounters. The remaining 36 tables
span 24 dates and 21 groups. Only September 4, detection 98 at 5,060 s,
supplied forecasts. Three roles shared that instant. Only B=256 continued
with a measurable spread. Near (265) gave error .019216, far (259) .030416,
scene .005600, B last .029026 and B two-bin mean .018463.
No group reached 20 outcomes, against three groups required. All tables count
as examined.

**Clarification after scoring.** The plan calls for joining dates by the CSV
encounter key. Its examples omitted August 23–24, also linked by 1706-187.
The program used the key throughout. Keeping those two dates separate gives
22 groups and the same one outcome, since neither date contributed a track.
No thresholds, forecasts or decision changed.

Codex implemented and checked the analysis for @karasunokami. Astra 6.3 Max
suggested the scene comparison and reviewed the interpretation. A second Codex
agent wrote the primary recount independently from the plan.

The result concerns a particular rule for continuing recorded trains.
A stronger test needs new dense encounters with three independently localized
sources, verified direct arrivals at the recipient and continuous coverage of
its own clicks, including times when it disappears from the array.
