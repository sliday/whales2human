# T-2665 · Repeating the longest gap position failed to predict delayed following

24 December 2026 · [#2665](https://github.com/DenisSergeevitch/whales2human/pull/2665)
· @loglapa with Codex · [Frozen plan](https://github.com/loglapa/whales2human/commit/4b1374f1904f6002880912347b1d3f73f2dd841a)
· [Replay](../../experiments/README.md#paired-delay)

**Retire the forecast.** Using A's earlier movement on repeats saved
5.9 mm against using its latest movement. Using the earlier window
every time saved 8.4 mm. B's own recent movement alone saved 27.9 mm.
The call gave no reliable reason to switch windows.

## Which movement should B follow?

Suppose B is descending steadily. A was descending faster than B
and is now descending more slowly. Following A with a delay would
predict a faster descent than continuing B's pace. Following A's
latest movement would predict a slower one. On 29 calls where the
two forecasts pulled in opposite directions like this, the rule
helped four times, hurt 16 and left nine unchanged. Error rose
from .36414 to .39079 m. The other 73 calls gained .00796 m.

Compare each linked five-click call with the preceding one in that
direction within a minute. Flag a repeat if A's longest gap occupies
the same position. At B's last marked click plus one second rounded
down to a tenth, predict B's signed displacement between the first and
last one-second median depths of the next five seconds. Positive means
down. Weight B's pre-call displacement three times as heavily as A's.
On repeats alone, take A's measure five seconds earlier. Keep B's
history and the forecast time fixed.

[#1694](recipient-depth-trend.md) tested copying a trend.
[#2645](https://github.com/DenisSergeevitch/whales2human/pull/2645)
used the gap positions for a different outcome. The baseline and
target were already seen in [#2661](https://github.com/DenisSergeevitch/whales2human/pull/2661).
No changes to the [plan](../../experiments/paired-delay-plan.md).

## One small date changes the answer

The [archive search](../../experiments/paired-delay-archive.md)
found no new verifiable pair. These three 2015 Dominica Sperm Whale
Project dates are exploratory reuse. Group all views including S01
by day. No training or holdout. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
gives a wearer credit on A and a nonfocal mark on B. Use [Jacobs et al.
S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure on six tags
with the planned repairs, deployment limits and clock breaks.

Of 245 links compatible in timing and gaps, 107 failed role checks,
four had competing credits and 11 had other counts. Of 123 remaining,
21 lacked predecessors. All 102 eligible calls had histories and outcomes.
Average absolute errors within overlapping bursts, then within days,
then equally across days. Gain is latest minus repeat-rule error in metres.

| 2015 | Calls | Bursts | Repeats | Latest | Repeat rule | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 3 | 2 | .51579 | .44670 | +.06909 |
| March 31 | 59 | 33 | 41 | .37369 | .39376 | −.02007 |
| April 1 | 39 | 13 | 34 | .41584 | .44730 | −.03145 |
| Combined | 102 | 49 | 77 | .43511 | .42925 | +.00586 |

Two dates had five or more calls per class. Repeats occurred in eight
assigned depth runs. The rule helped 27, hurt 50 and tied 25. On CSV
lines 1356 → 1482, predicting .04734 instead of .18471 m helped
against −.37651 observed. On 2038 → 2323, the forecast rose from
.38786 to .44938 against .10052.

Dropping March 19 removes both wins on that day and turns the gain
into a loss of .02576 m. Omitting March 31 or April 1 gives +.01882
or +.02451. Four of eight date sign assignments did at least as well
as observed. Three dates give little resolution.

## Challenges

- B alone scored .40726 m, always using earlier A .42675, shifting
  on the opposite class .43261, rotating flags .44196 and zero 2.54288.
  The rule failed the required advantage over unconditional delay.
  Applying the flag to a window entirely before the call lost .00911 m.
- Equal calls within day gave +.00323 m. First calls per burst gave
  −.00677. On 63 calls assigned to depth runs gain was −.01719.
  Removing the largest run from the full set left 86 and +.00824.
  Keeping only runs and vertical directions with both classes left
  49 calls and −.02286, negative on both represented dates. Runs may
  split dives and shared activity remains a rival.
- Eight reruns retained every case. Using B flags, means and a tighter
  clock gave +.00586, +.00457 and +.00586. Moving issue time half a
  second earlier or later gave +.00565 and +.00463. Moving histories
  likewise gave +.00258 and +.00282. Averaging the two A windows
  on repeats gave +.00305. Individual gain signs changed on 0, 4,
  0, 3, 4, 8, 4 and 0 calls respectively.
- Truncating histories and hiding B from issue onward preserved
  forecasts with links fixed. Separate rational gap comparisons and
  scalar calculations on unaffected raw pressure windows reproduced
  links, predecessors, bursts, flags, displacements, targets and ten
  errors per case within 1e−10 m for medians and means.

Retrospective matches cannot verify sender, direct arrival, hearing
or causation. Verify wearers and arrivals blind to movement using
continuous paired sound synchronized with depth across independent
dives. Compare both lags against B alone within dive phase, especially
when the predicted changes disagree.
