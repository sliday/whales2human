# T-2668 · A change in rhythm failed to predict a later departure from pace

24 December 2026 · [#2668](https://github.com/DenisSergeevitch/whales2human/pull/2668)
· @loglapa with Codex · [Frozen plan](https://github.com/loglapa/whales2human/commit/5a9c0f264ecf53b0684e8c6169c0fb224f1b20a8)
· [Replay](../../experiments/README.md#paired-horizon)

**Retire the warning.** Predicting an extra 10 cm of departure from
prior pace in the second five seconds raised error on every date.
The best forecast tested gave the two windows equal departures. That
forecast allows movement in either direction and at any speed.

## Why compare two windows?

[#2667](https://github.com/DenisSergeevitch/whales2human/pull/2667)
tested the first five seconds. A maneuver might take longer to develop.
Here the same rhythm flag predicts whether B's displacement will
depart further from its pre-call value in seconds 6–10 than 1–5.
A brief disturbance followed by recovery would give a negative value.
Both forecasts are made together, before either window.
[#2665](https://github.com/DenisSergeevitch/whales2human/pull/2665)
instead changed which part of A's past movement was used.

Measure signed displacement between the first and last one-second
median depths of each five-second window. For example, with a prior
descent of 3 m, then descents of 2.8 and 2.3 m, the target is
0.7 − 0.2 = +0.5 m. Start one second after B's final annotated click
rounded down to a tenth. Predict the contrast from the same calculation
on three preceding windows per tag, weighting B three times as much
as A. Add .10 m if at least 2% of A's call duration shifted among
its four gaps relative to the preceding linked five-click call in
that direction within a minute. First-window outcomes and cue known.
No changes to the [plan](../../experiments/paired-horizon-plan.md).

## Evidence

The [archive search](../../experiments/paired-horizon-archive.md)
found no new verified pair. These three 2015 Dominica Sperm Whale
Project dates are exploratory reuse. Keep all overlapping views
including S01 together by day. No training or holdout. [Assayag et al.
S19A](../../SOURCES.md#s19a-retagged-deployment) gives a wearer credit
on A and a nonfocal mark on B. Use [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
pressure on six tags with the planned repairs, deployment limits and clock breaks.

Of 245 links compatible in timing and gaps, 107 failed role checks,
four had competing credits and 11 had other counts. Of 123 left, 21
lacked predecessors. All 102 eligible cases had histories and outcomes.
Chain overlapping ten-second windows on each B into bursts. The longer
follow-up leaves 29 bursts compared with 49 in #2667. Average absolute
errors within bursts, then within days, then equally across days.
Gain is history error minus cue error in metres.

| 2015 | Calls | Bursts | Warnings | History | Warning | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 3 | 3 | .44551 | .51217 | −.06667 |
| March 31 | 59 | 16 | 26 | .23912 | .24375 | −.00463 |
| April 1 | 39 | 10 | 13 | .39607 | .42237 | −.02631 |
| Combined | 102 | 29 | 42 | .36023 | .39277 | −.03254 |

Two dates had at least five calls per class and warnings occurred in
eight assigned depth runs. The rule helped 13, hurt 29 and left 60
unchanged. On CSV lines 2121 → 2406 the forecast rose from .13046
to .23046 m against .24603 observed. On 1369 → 1484 it rose from
.36124 to .46124 against −.01469.

**Later calls complicate attribution.** Another B-side annotation
began in 86 follow-up windows, including 39 warnings. Gain was −.04353 m.
Among the other 16 windows all three warnings hurt and gain was −.02698.
These groups were formed after scoring. Missing annotations cannot establish silence.

## Challenges

- Zero contrast scored .18441 m, raising on the opposite class .34865,
  rotating labels .36259, always raising .38119 and B's prior contrast
  .42032. Both retirement conditions held. The rule lost to history
  and always raising. The strictly pre-call control lost .00864 m.
- Omitting days in table order gave −.01547, −.04649 and −.03565.
  All eight date sign assignments did at least as well. Three days
  give little resolution. Equal cases within day gave −.03489 and
  first calls per burst −.01573.
- All 63 cases assigned to depth runs fell in run and vertical direction
  groups containing both classes. Gain was −.01547, negative on both
  represented days. Dropping the largest run from the full set left
  86 and −.03178. Runs may split dives. Prior motion and shared
  activity remain rivals.
- All eight reruns retained every case. B flags, means and tighter
  clocks gave −.03358, −.03121 and −.03254. Moving issue time half a
  second earlier or later gave −.03307 and −.03335. Moving histories
  likewise gave −.03341 and −.02414. A 5 cm warning gave −.01599.
  Individual gain signs changed on 1, 0, 0, 2, 1, 6, 4 and 0 calls.
- Truncating histories and hiding B from issue onward preserved
  predictions with links fixed. Separate rational gap comparisons
  and scalar calculations on unaffected raw depth windows matched
  links, predecessors, bursts, flags, ten histories, both future
  displacements, targets and ten errors per case within 1e−10 m for
  medians and means. All 102 main later-mark classifications matched.

Retrospective links cannot verify sender, arrival, hearing or causation.
On independent dives, establish wearers and direct arrivals blind to
movement from continuous paired sound synchronized to pressure. Track
intervening calls and compare against equal departure within dive phase.
