# T-2650 · A quicker finish failed to predict a rise in vertical speed

24 December 2026 · [#2650](https://github.com/DenisSergeevitch/whales2human/pull/2650)
· @loglapa with Codex · [Frozen plan](https://github.com/loglapa/whales2human/commit/aaff1d82f9155741eb667e87dab757fce94e3293)
· [Replay](../../experiments/README.md#paired-rise)

**Retire the forecast.** Predicting an extra 0.03 m/s increase after
a relatively quicker finish raised error on each date. Predicting
no change gave the lowest average error.

## What counts as a quicker finish?

In a five-click call, the third click divides the call into two
parts. If the second part takes a smaller share of the total time
than on the previous linked call in the same direction within a
minute, predict that B will speed up vertically. Shortening every
gap proportionally leaves the prediction alone. A whale could speed
up while climbing or diving. This differs from copying A's signed
change in [#2096](paired-speed-change.md) and measuring departure
from a straight path in [#2645](https://github.com/DenisSergeevitch/whales2human/pull/2645).

Start the five-second window one second after B's final marked click,
rounded down to a tenth. Use one-second median depths. Compare the
absolute vertical speed from second one to three with that from three
to five, taking later minus earlier. This is net travel within each
interval and can miss reversals. History takes one eighth of A's
pre-call change and three eighths of B's, leaving half weight on no
change. Add 0.03 m/s on quicker finishes only. No changes to the
[plan](../../experiments/paired-rise-plan.md) after scoring.

## Evidence

The [release audit](../../experiments/paired-rise-archive.md) found
four 2024 tags with repeated dives and movement summaries but no
verifiable pairs. This exploratory test reuses three 2015 Dominica
dates. All views including S01 are grouped by day. Previous outcomes
known, no training or holdout. Dominica Sperm Whale Project data via
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
give a wearer credit on A and nonfocal mark on B. [Jacobs et al.
S06 v2](../../SOURCES.md#s06-depth-and-posture) supplies 10 Hz pressure
on six tags with the planned fault, end and deployment masks.

Of 245 links compatible in timing and gaps, 107 failed the role screen,
four had competing credits and 11 had other counts. Of 123 left, 21
lacked predecessors. All 102 eligible cases had histories and outcomes.
Average absolute errors within overlapping bursts, then within date,
then equally over dates. Gain is history error minus cue error in m/s.

| 2015 | Calls | Bursts | Quicker | History | Cue | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 3 | 1 | .08718 | .09718 | −.01000 |
| March 31 | 59 | 33 | 30 | .08519 | .09013 | −.00493 |
| April 1 | 39 | 13 | 17 | .07954 | .08058 | −.00104 |
| Combined | 102 | 49 | 48 | .08397 | .08930 | −.00533 |

Two dates had five or more calls per class. Quicker finishes appeared
in seven assigned depth runs. The rule helped 20 times, hurt 28 and
left 54 forecasts unchanged. On CSV lines 2036 → 2321 the forecast
rose from −.01463 to .01537 against .08194 observed. On 2046 → 2331
it rose from .01501 to .04501 while B slowed by .05419.

## Challenges

- No change scored .07413 m/s, raising on the other class .07977,
  rotating labels .08225, always raising .08510 and copying B's
  prior change .10329. Both retirement conditions held. The rule
  lost to history and always raising. Applying it before the call
  also lost .00010 m/s to the corresponding history.
- Omit each date in table order and gain is −.00299, −.00552 and
  −.00747. All eight date sign assignments did at least as well
  as observed. Three days give little resolution and the smallest
  has only one quicker finish. Equal cases within day gave −.00432
  and first per burst −.00415.
- On 63 cases in depth runs gain was −.00052. Dropping the largest
  run from all cases left 86 with −.00643. Within runs and directions
  containing both classes, 59 cases remained. March 31 tied and
  April 1 lost, combined gain −.00056. Runs can split dives and
  these coarse groups leave shared activity and pressure noise open.
- All reruns retained all cases. Using B labels, means and a tighter
  clock gave −.00533, −.00513 and −.00533. Moving issue time half a
  second earlier and later gave −.00641 and −.00645. Moving histories
  likewise gave −.00676 and −.00480. Individual gain signs changed
  on 0, 1, 0, 3, 13, 2 and 5 calls respectively.
- With links fixed, truncating histories and hiding B from issue
  onward preserved forecasts. Separate rational gap comparisons
  and scalar calculations on unaffected raw pressure windows matched
  all links, predecessors, bursts, flags, histories, targets and
  ten errors per case within 1e−10 m/s for medians and means.

Retrospective matches cannot verify the sender, direct arrival,
hearing or causal order. For a decisive test, identify both wearers
and direct arrivals blind to movement on continuous paired audio
aligned with depth across independent dives. Compare against no
change and matched prior behavior within dive phase.
