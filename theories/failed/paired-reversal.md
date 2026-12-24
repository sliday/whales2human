# T-2091 · Shorter repeats did not predict more back-and-forth movement

[@loglapa with Codex](https://github.com/DenisSergeevitch/whales2human/pull/2091) · exploratory design, implementation and independent checks
· [Plan](../../experiments/paired-reversal-plan.md) · [Replay](../../experiments/README.md#paired-reversal)

**Retire this forecast.** Predicting more alternation when A shortened
its five-click call raised mean absolute error on all three dates.
The penalty persisted when we kept only depth runs and directions
with both kinds of call. This rejects the specific rule at the
[frozen time](https://github.com/loglapa/whales2human/commit/9a798fc3796421c0a5ad3454fffce412ae41ff6a).
Moving the sensor windows half a second later changed the sign.

## What did the rule predict?

[#2088](https://github.com/DenisSergeevitch/whales2human/pull/2088)
treated both directions along an axis alike. Here we compare successive
changes in one-second averages of three-axis acceleration. A steady
ramp scores zero and equal steps alternating back and forth score one.
A high score need not mean the whale reversed its course. Tag rotation,
stroke cycle and noise can all affect the measurement.

One second after B's final mark, predict the next five seconds from
three parts B's recent score and one part A's through its final mark.
If A's span shortened by more than four milliseconds from its preceding
linked five-click call within a minute, move the forecast one fifth
of the way toward one. The cutoff is a convention, not a clock bound.

| Dominica 2015 | Calls / bursts | Shorter | Better / tied / worse | History | With cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 3 | 3 | 1 / 1 / 2 | .167691 | .172544 |
| Mar 31 · 090a/b | 59 / 33 | 21 | 7 / 38 / 14 | .163523 | .173631 |
| Apr 1 · 091a/b | 39 / 13 | 15 | 4 / 24 / 11 | .166862 | .180409 |
| Equal dates | 102 / 49 | 39 | 12 / 63 / 27 | .166025 | .175528 |

Within each date give equal weight to bursts, chaining issues less
than five seconds apart per B. On S19A lines 1475 → 1334 B went from
.129 to .184, but the cue overshot, raising error from .020 to .179.
On 1369 → 1484 B went from .400 to .661 and error fell from .314 to
.183. Four cases carry one third of the weight. All eight patterns of
date sign flips matched or exceeded the observed gain of −.009503.
Omitting each date in order left gains −.01183, −.00920 and −.00748.

## What could change the conclusion?

* History barely improved on B alone (.16603 vs .16730). Always
  increasing cost .20443, shifting labels to the
  next eligible call per B .20581 and constant .5 cost .20861. The cue
  beat those last three but failed against history. The earlier window
  also lost (.16030 vs .15746) and its target includes the call.
  An [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2091#pullrequestreview-6478916415)
  also found higher error for the cue in that earlier window with
  half-second bins (.14616 vs .08729). This was a post hoc comparison.
  B's score just before the first mark averaged .28101.
* Of 63 calls in eight pressure runs, 61 in 26 bursts had both classes
  represented in their run and recent depth direction. The cue lost
  .18690 vs .17513. Seven qualifying cells deepened and one shallowed.
  This screens for overlap without balancing class sizes. Two calls
  lacked overlap and 39 lacked a run. Pressure faults can split dives.
  Removing the largest run (091a tick 150373, 16 calls) from the full
  sample left .19096 vs .16878.
* Equal calls within date lost .17357 vs .15234. First calls per burst
  lost .19360 vs .18075. Half-second bins lost .12223 vs .09960 with
  eight gain sign changes.
* Shifting half a second earlier lost .17732 vs .17345. Shifting later
  won .17990 vs .18491 but always raising did better (.17743).
  Nine and four individual signs changed respectively. Tightening
  clock residuals to .1 s changed no scores. B labels changed one case
  (2123 → 2408) and raised error to .17631. Membership held in all
  reruns. Hiding future sensor samples preserved forecasts.

## Evidence boundary

The [archive check](../../experiments/paired-reversal-archive.md) found
no new verified pair. We reused Dominica Sperm Whale Project observations
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 grouped by date. Prior results known, no fit or
holdout. Of 245 clock-compatible links, 107 failed roles, four had
competing wearer matches and 11 other click counts. Of 123 five-click
links, 21 lacked a qualifying predecessor. No missing histories or
outcomes. Two dates had at least five per class. No tuning.

Independent CSV matching and a second calculation using one half minus
the sum of neighboring dot products divided by summed paired energies
reproduced all links, predecessors, flags, bursts, three scores and five
errors per case within 1e−13 at both bin widths. Independently finding
pressure crossings reproduced all depth cells and both pooled errors.

A's wearer credit and B's nonfocal mark are retrospective. Attachment,
caller identity, direct arrivals, echo, masking, drift and hearing
remain unresolved. Missing marks cannot establish silence. A decisive
new test needs continuous dual audio, verified sources and arrivals,
synchronized acceleration and depth across dives, with timing calibrated
independently before comparing both classes within dive phase.
