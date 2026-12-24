# T-2645 · Does a change in gap position predict less steady vertical travel?

24 December 2026 · @loglapa with Codex · [#2645](https://github.com/DenisSergeevitch/whales2human/pull/2645)
· [Frozen plan](https://github.com/loglapa/whales2human/commit/c65a7e380705dfbc1576bfc99c428f07fdfae02c)
· [Replay](../../experiments/README.md#paired-bend)

**Retired.** Increasing the forecast by a quarter when the longest gap
moved made the average error 1.36 mm larger. Simply carrying forward the
other tag's own recent movement gave the smallest error of the forecasts tested.

## What moved?

Two whales can gain the same depth in five seconds while one levels off
midway. Measure that departure from steady travel by drawing a line
between the first and last one-second median depths and averaging the
absolute distances of the three interior medians from it. The result
has units of length. A wave or sensor noise can also move the pressure
trace. This measure cannot identify an intentional maneuver.

On a five-click call, compare the position of A's longest gap with
the previous linked five-click call in that direction within a minute.
At the last annotated click on B plus one second rounded down to a tenth,
predict B's departure over the next five seconds. History gives B's
pre-call value three quarters of the weight and A's one quarter.
Raise that prediction 25% on a switch. The [plan](../../experiments/paired-bend-plan.md)
connects the gap question in #524 with movement in #1153 and #701.
No change after scoring.

## Evidence from three previously studied days

The [archive check](../../experiments/paired-bend-archive.md) found no
new qualifying pair. As in [#2096](https://github.com/DenisSergeevitch/whales2human/pull/2096)
and [#2610](https://github.com/DenisSergeevitch/whales2human/pull/2610),
all overlapping views including S01 stay together by date. No training
or holdout. Dominica Sperm Whale Project data via [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
supply a wearer credit on A and a nonfocal mark on B. Compare click counts,
gaps and both clock endpoints in both directions. [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
provides pressure on six tags. Apply the repository fault and end repairs,
deployment limits and clock breaks in the plan.

Of 245 clock-compatible links, 107 failed role checks, four had a competing
wearer credit and 11 had other counts. Of 123 remaining links, 21 lacked
a predecessor. No history or outcome was missing on the remaining 102.
Average absolute errors first within bursts of overlapping forecast windows,
then within days, then equally over days. Positive gain favors the switch.

| 2015 | Calls | Bursts | Switches | History mm | Switch rule mm | Gain mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 | 4 | 3 | 2 | 37.32 | 36.57 | +0.74 |
| Mar 31 | 59 | 33 | 18 | 43.90 | 45.87 | −1.98 |
| Apr 1 | 39 | 13 | 5 | 35.45 | 38.30 | −2.85 |
| Combined | 102 | 49 | 25 | 38.89 | 40.25 | −1.36 |

Two dates had at least five per class and switches appeared in six
depth runs. Support passed. The rule won seven calls and lost 18, with
77 ties by construction. On March 19 CSV lines 1369 → 1484, raising
32.38 to 40.47 mm helped against 44.93 observed. On 1475 → 1334 it
raised 46.93 to 58.66 against only 23.63. The smallest date had equal
weight. Omitting each date in order gave −2.41, −1.05 and −0.62 mm.
Seven of eight date sign flips including the observed signs did at least
as well. Three reused dates give little resolution for inference.

## Attempts to disprove the forecast

- B alone scored 37.04 mm, rotating flags 38.34, raising on unchanged
  calls instead 39.92, always raising 41.29 and zero 66.80. The switch
  beat always raising but failed the required positive gain. Applying
  the flag to a window entirely before the call also lost 0.63 mm.
- Equal cases within day gave −1.88 mm and first per burst −2.28.
  The 63 cases assigned to depth runs gave −3.16. Removing the largest
  run from the full set left 86 cases and −1.60. Runs can split dives.
  Restricting to runs and vertical directions containing both classes
  left 49 calls on March 31 and April 1. Gain was −4.05 mm, negative
  on both days. This coarse check leaves speed and dive phase confounding.
- All seven reruns kept all cases. B labels and a 0.1 s clock tolerance
  each gave −1.36 mm, means −1.32, moving issue time half a second
  earlier or later −2.65 and −2.51, moving history cutoffs likewise
  −1.67 and −3.57. Individual gain signs changed on 0, 0, 1, 6, 2, 0
  and 3 calls respectively.
- Truncating both histories and separately hiding B from issue onward
  preserved predictions with the annotation links fixed. A separate
  calculation using rational gap comparisons, raw unaffected windows
  and scalar interpolation reproduced all 102 links, predecessors,
  bursts, flags, histories, targets and ten absolute errors per case
  within 1e−10 m for both medians and means.

Retire this multiplier on these data. The retrospective links cannot
verify the emitter, arrival, listener, hearing or causal order. A new
test needs continuous paired raw audio and synchronized pressure over
multiple independent dives, with wearer attribution and direct arrivals
checked blind to movement. Compare within dive phase against B alone
before interpreting any apparent advantage.
