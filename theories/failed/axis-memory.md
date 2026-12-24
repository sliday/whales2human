# T-2088 · Quick repeats did not tell us when motion would keep the same axes

[@loglapa with Codex](https://github.com/DenisSergeevitch/whales2human/pull/2088) · exploratory design, code and independent arithmetic check
· [Frozen plan](../../experiments/axis-memory-plan.md) · [Replay](../../experiments/README.md#axis-memory)

**Retire this forecast.** Raising predicted persistence after quick repeats
reduced mean absolute error from .112512 to .109933. Raising it after
every call did slightly better (.109774). Moving the labels forward one
call per receiving tag did better still (.109208). This fails the
[rule recorded before scoring](https://github.com/loglapa/whales2human/commit/2fdde3bad0965255a8abd52369dbbf9ccf63161e)
even before considering the small size of the gain (.002579 against .01).

A constant increase matched the small gain over history. On all 78
quick calls the two forecasts were identical. On the 24 slow calls
the cue won 12 times and lost 12 times. The
[independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2088#pullrequestreview-6478619727)
identified FORK as B in 55 calls, including 53 with PINCHY as A.
The cue beat a constant increase on April 1 (TBB and SAM, .06375 vs
.07017) and narrowly on March 19 (.14888 vs .14989, four calls).
On March 31 it lost (.11717 vs .10926). These repeated encounters
give little evidence that the interval distinguishes the outcomes.

## What could the next five seconds tell us?

Think of a tag moving mostly along one axis, then along a perpendicular
axis. Each period alone looks highly directional, as measured in
[#1891](motion-axis.md). Persistence across the boundary is zero.
Staying on the first axis scores one, even if the movement grows weaker.
This tests a different question from [smoothness within seconds](https://github.com/DenisSergeevitch/whales2human/pull/2079).
Gravity, tag slippage and swimming cycles can all affect this measure.

Compare the pattern of three-axis acceleration changes across adjacent
five-second windows. One second after B's final mark, predict persistence
from the window just ending to the next. Mix three parts B's latest
persistence and one part A's through its final mark. Close a fifth of
the remaining distance to one if A's five-click call began less than
five seconds after its preceding linked five-click call ended.

| Dominica 2015 | Calls / bursts | Quick | History | Quick rule | Raise always | Rotate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 3 | 2 | .152752 | .148878 | .149894 | .148878 |
| Mar 31 · 090a/b | 59 / 33 | 45 | .116116 | .117167 | .109259 | .109148 |
| Apr 1 · 091a/b | 39 / 13 | 31 | .068668 | .063754 | .070168 | .069598 |
| Equal dates | 102 / 49 | 78 | .112512 | .109933 | .109774 | .109208 |

Each burst gets equal weight within date. Issues less than five seconds
apart on B chain together. This retains all 34 quick cases excluded
by spacing in #2079. On S19A lines 1475 → 1334, raising the forecast
cut error from .06364 to .03077. Only 2.1 seconds later, 1476 → 1335
raised it from .10845 to .11808 as persistence fell from .951 to .843.
Across calls the rule helped 41 times, tied 24 and hurt 37. Rotation
changed only 32 labels, none on March 19, so it is a weak timing control.

## What survived the checks?

* Repeating B alone cost .116155 and a constant .5 cost .309407.
  B's persistence just before the first mark averaged .84952
  with equal weights for bursts within dates and for dates (.83806
  with equal weights for calls). Predicting
  one window earlier saved .00122 but includes the call in the target.
  Hiding future sensor samples preserved predictions.
* Giving each call equal weight within date saved .00404. Using only
  first cases saved .00669. Always raising beat the cue in both.
  Omitting each date in order saved .00193, .00439 and .00141.
  Two of eight date sign patterns equaled or exceeded the observed gain.
  Four calls carry a third of the weight and the same whales recur.
* The strongest counterpoint is the 63 calls in eight pressure runs
  (49 quick across all eight). The cue won there, .09694 vs .10480
  history, .09912 always and .10023 rotation. The recount
  found that raising every time won on March 31 (.1281 vs .1301 on
  24 calls). All 39 April 1 calls entered this comparison. Across both
  dates, raising every time also won half a second earlier (.09267 vs
  .09284) and with centered blocks (.1236 vs .1265).
  Removing the largest run (091a tick 150373, 16 calls) from the full
  sample left .10713 vs .10573 always. Pressure faults can split dives.
* Using centered acceleration instead of changes reversed the gain
  to −.00337 (32 individual sign changes). Shifting endpoints half a
  second earlier saved .00114 and later lost .00199 (23 and 14 sign
  changes). Neither tighter clocks nor B gap labels changed scores.
  The earlier-window gain reversed to −.00025 at −5 ticks. The sign tail changed to 3/8 earlier, 7/8 later and 8/8 with centered blocks.
  The scorer reads MAT variable `A` and shifts both endpoints together.
  The tighter clock retained all 245 links and both tags gave the same
  flags, so neither check tested a different set of predictions.
  Membership held throughout. No threshold changed.

## What the records support

The [archive screen](../../experiments/axis-memory-archive.md) found
no verified new pair. We reused Dominica Sperm Whale Project observations
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 stay together by date. Prior motion results
known, no fitting or holdout. Of 245 clock-compatible links, 107 failed
roles, four had competing wearer matches and 11 had other click counts.
Of 123 left, 21 lacked a qualifying predecessor. No histories or outcomes
missing. Both tags agreed on all 102 flags. Two dates had at least five
cases per class.

An independent CSV reconstruction compared blocks X and Y by summing
squared dot products of all pairs of rows across blocks, normalizing by
the geometric mean of the two within-block sums. Both versions matched
all current and prior links, flags, burst partitions, three persistence
values and five forecast errors per case within 1e−13.

The wearer credit on A and nonfocal mark on B are retrospective.
Matching by timing cannot verify attachment, independent identity,
direct arrival, hearing or response order. Echoes, masking and drift
remain possible. A gap in annotations cannot establish silence.
To test the pressure subset independently, compare gap classes within
dive phase on new pairs with continuous synchronized sound, depth and
acceleration, verified sources and direct arrivals over multiple dives.
