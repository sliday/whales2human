# T-2661 · A more symmetric call failed to predict movement toward an earlier depth

24 December 2026 · [#2661](https://github.com/DenisSergeevitch/whales2human/pull/2661)
· @loglapa with Codex · [Frozen plan](https://github.com/loglapa/whales2human/commit/db99c6eca5c45b66be2c14813e2c62cfe0e9b43d)
· [Replay](../../experiments/README.md#paired-anchor)

**Retire the forecast.** Adding a 10 cm adjustment toward A's earlier
depth after a more symmetric repeat raised error by 5.9 mm. The
adjustment helped and hurt equally often. It did better when applied
to movement that had already happened before the call.

## Keep the earlier depth fixed

In [T-49](../current/convergence.md), the two tags could draw level
through A's movement alone. [#1694](recipient-depth-trend.md) tried
copying A's trend. If A is shallower but diving faster, copying its
trend would speed B's descent. Aiming toward its earlier depth would
slow B's descent. Only B's future pressure enters this outcome.

For a five-click call, add the absolute difference between the first
and last gaps to that between the middle gaps. Divide by total span.
Flag a smaller mismatch than the previous linked five-click call
in that direction within a minute. This captures symmetry even when
the middle and outer gaps differ greatly.

One second after B's last marked click, rounded down to a tenth,
predict signed displacement between the first and last one-second
median depths of the next five seconds. Positive means down. Weight
the same pre-call measure on B three times as much as on A. On a flag
shift this forecast 10 cm toward A's pre-call depth relative to B.
No changes to the [plan](../../experiments/paired-anchor-plan.md).

## Evidence and uncertainty

The [Norway audit](../../experiments/paired-anchor-archive.md) found
no new verifiable pair. These are three previously studied 2015
Dominica Sperm Whale Project dates, including all overlapping views
such as S01 together by day. Prior results known. No training or
holdout. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
gives a wearer credit on A and nonfocal mark on B. Use [Jacobs et al.
S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure on six tags
with the planned repairs, deployment limits and clock breaks.

Of 245 links compatible in timing and gaps, 107 failed role checks,
four had competing credits and 11 had other counts. Of 123 left,
21 lacked predecessors. All 102 eligible cases had histories and
outcomes. Average absolute errors within overlapping bursts, then
days, then equally across days. Gain is history minus cue error in metres.

| 2015 | Calls | Bursts | Flags | History | Cue | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 3 | 3 | .51579 | .51579 | .00000 |
| March 31 | 59 | 33 | 30 | .37369 | .36726 | +.00643 |
| April 1 | 39 | 13 | 21 | .41584 | .44005 | −.02421 |
| Combined | 102 | 49 | 54 | .43511 | .44103 | −.00592 |

Two dates had at least five calls per class. Flags occurred in eight
assigned depth runs. The rule helped 27, hurt 27 and left 48 tied.
On CSV lines 1369 → 1484 the forecast rose from .52992 to .62992 m
against −.03320 observed. On 1475 → 1334 the shift from −.64130 to
−.54130 helped against −.15200.

**Weighting changes the sign.** Giving each call equal weight within
day gives +.00653 m. Looking back at March 19, the two successes on
B lines 1334 and 1335 shared a burst. Counting both separately gives
+.025 m that day. Counting that burst once balances the one loss.
Taking first calls only gave −.00355 overall. Omitting days in table
order gave −.00889, −.01210 and +.00322. Six of eight date sign
assignments did at least as well. Three days give little resolution.

## Challenges

- B alone scored .40726 m, rotating labels .43251, adjusting on the
  opposite class .43407, always adjusting .44000 and zero 2.54288.
  Both retirement conditions hold. The cue lost to history and always
  adjusting. The earlier control gained .01345 m, consistent with
  ongoing movement or shared context.
- A was shallower and deeper on 51 calls each with no ties. Respective
  gains were −.01535 and −.00093 m. When the adjustment opposed copying
  A's trend, 29 calls gave +.01741 m despite only six wins and eleven
  losses. Even there B alone scored .22285 against the cue's .29504.
- The 63 calls assigned to depth runs gave −.02035. Dropping the
  largest run from the full set left 86 and reversed gain to +.00351.
  Runs can split dives. Keeping runs and vertical directions with both
  classes left 59 calls and −.02640, negative on both represented days.
- Eight reruns kept all cases. Using B flags gave −.00592. Suppressing
  steps within one metre of equal depth gave +.00083, still below the
  pre-call gain of .02127. Means and tighter clocks gave −.00526 and
  −.00592. Moving issue time half a second earlier or later gave
  −.00480 and −.00528. Moving history cutoffs likewise gave −.00474
  and −.00610. Individual gain signs changed on 0, 15, 1, 0, 1, 0,
  1 and 0 calls respectively.
- Truncating histories and hiding B from issue onward preserved
  forecasts with links fixed. Separate rational gap comparisons and
  scalar calculations on unaffected raw pressure windows reproduced
  links, predecessors, bursts, flags, displacements, targets and ten
  errors per case within 1e−10 m for medians and means.

Retrospective links cannot verify sender, direct arrival, hearing or
causation. On independent dives, establish wearers and arrivals blind
to movement using continuous paired audio synchronized with pressure.
Calibrate relative depth offsets and compare against B alone within
dive phase, especially where depth and trend predict opposite actions.
