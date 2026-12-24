# T-2096 · A shorter repeat did not tell us when to follow a change in speed

[@loglapa with Codex](https://github.com/DenisSergeevitch/whales2human/pull/2096) · exploratory design, implementation and independent checks
· [Plan](../../experiments/paired-speed-change-plan.md) · [Replay](../../experiments/README.md#paired-speed-change)

**Retire this forecast.** On 102 calls, holding B's downward speed
steady gave the lowest planned mean absolute error, **.058320 m/s**. Copying
a quarter of A's change only after a shorter call cost **.060584**.
Copying an eighth every time cost **.060183**. The rule failed both
[precommitted comparisons](https://github.com/loglapa/whales2human/commit/6d68e32a0e74313d13c3b033dc20476886290d48).

## When speed and its change disagree

Suppose A descends more slowly than B but is speeding up. Moving
toward A's speed as in [#227](vertical-pace.md) and [#599](pace-adjustment.md)
would slow B down. Following A's change would speed B up.

* On S19A lines 2081 → 2366, A accelerated from .916 to .981 m/s.
  B descended at 1.185 and reached 1.309. Copying the change predicted
  1.202, closer than moving toward A's speed (1.134).
* On 2632 → 2723, A accelerated from 1.252 to 1.314. B slowed from
  1.374 to 1.291. Following the change predicted 1.390 and moving
  toward A's speed did better at 1.359.

These forecasts pointed opposite ways on 19 shorter calls in 15 bursts.
Copying the change beat matching speed on 15 of 19, with error .051054
vs .068270. But shifting the shortening labels forward one call per B
scored .050360. Just one case represents March 19 in this diagnostic.

## Main test

One second after B's final mark predict B's downward speed over the
next five seconds. If A's five-click span shortened by more than 4 ms
from its preceding linked call within a minute, add a quarter of the
change between A's latest two five-second speeds to B's current speed.
Otherwise carry B forward. History adds an eighth regardless of sound.
Each burst has equal weight within date. Issues less than five seconds
apart per B chain together. Errors below are in m/s.

| Dominica 2015 | Calls / bursts | Shorter | Better / worse vs history | History | Cue | B alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 3 | 3 | 1 / 3 | .030308 | .030607 | .018925 |
| Mar 31 · 090a/b | 59 / 33 | 21 | 30 / 29 | .076791 | .078003 | .077968 |
| Apr 1 · 091a/b | 39 / 13 | 15 | 18 / 21 | .073448 | .073141 | .078066 |
| Equal dates | 102 / 49 | 39 | 49 / 53 | .060183 | .060584 | .058320 |

Four calls carry a third of the weight. Without March 19, B alone
loses (.07802 vs .07512 history and .07557 cue). Always copying
a quarter does best of these four forecasts (.07331). Gains vs history after dropping
each date in order were −.000453, +.000004 and −.000755. Six of eight
date sign patterns reached or exceeded the observed gain. Three of eight were at least as negative. Always copying a quarter cost .062767, matching speed
on shorter calls .068344 and rotating labels .063666.

FORK appears in 63 calls, eight as A and 55 as B, including 53
with PINCHY as A. Excluding FORK leaves only TBB and SAM on April 1.
The cue then beats history and B alone but loses to always copying
a quarter (.06960). One date fails the support rule. Pooling all 102
calls gives .07083 for the cue and .06956 for history. This is another
outcome on the same 123 links used in #2027, #2033, #2072, #2079
and #2091. The outcomes share observations.

## Could the dive explain it?

* Sixty-three calls fell in eight pressure runs. Of these, 61 had both
  classes represented within their run and direction over the preceding
  five seconds. The cue lost .065908 vs .065727 history on these two
  dates. Always copying a quarter won there (.064371). Phase overlap
  does not balance class sizes. Pressure faults can split dives.
  Dropping the largest run (091a tick 150373) from all 102 calls
  left 86 calls with errors .065953 vs .065245. Restricting that
  omission to the 63 assigned calls leaves 47 (.072901 vs .072397).
* The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2096#pullrequestreview-6479344708)
  found pre-mark B speeds of .005, .177 and 1.168 m/s in date order.
  Averaging bursts within date and then dates gives .450 m/s, compared
  with .594 across individual calls. Predicting
  one window earlier saved .000278 vs history, but its target includes
  the call. Hiding later pressure samples preserved forecasts.
* Equal calls within date lost .060154 vs .058089. Keeping just the
  first per burst lost .063818 vs .063745. Fitting slopes instead
  of using median endpoints lost .063288 vs .062654 (18 sign changes).
* Moving half a second earlier saved .000233 against history but B alone
  still won. Moving later lost .001800. Fourteen and 17 individual signs
  changed respectively. Using B spans changed one flag (2123 → 2408)
  and cost .060542. Tightening clocks to .1 s changed no scores.
  Membership and bursts held throughout.

The recount also found that extending B’s own recent change by a
quarter gave .0520 m/s mean absolute error. This post hoc comparison
points to ongoing motion or a shared dive phase as plausible explanations
for the apparent value of A’s change. The test cannot establish whether
B heard or responded to A.

## Coverage and verification

The [release screen](../../experiments/paired-speed-change-archive.md)
found no verified new pair. Reuse of Dominica Sperm Whale Project data
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 grouped by date. Prior pressure directions and
classes from [#2091](https://github.com/DenisSergeevitch/whales2human/pull/2091)
known. No training or holdout. We checked ambiguity first, then roles, competing wearer matches
and click counts, in that order. Of 245 clock-compatible links, 107 failed
roles, four had competing wearer matches and 11 had other click counts.
Of 123 left, 21 lacked a qualifying predecessor. No missing histories
or outcomes. Two dates had at least five per class.

**Implementation note, 2026-12-23.** The first implementation inherited a .01 candidate threshold and
repeated the B comparison in place of always copying. Both were beyond
the retirement check. Restoring the frozen .005 and always-copy test,
adding boundary checks and rerunning gave byte-identical output.
The following reconstructs the two changes from this account. The first
committed scorer already includes them. Git history cannot verify the
earlier local version or the timing of the first score.

```diff
- gain >= .01 and cue < min(b, level, rotation)
+ gain >= .005 and cue < min(always, level, rotation)
```

No change to the plan. Separate CSV matching, sorted medians and
standard-library regression reproduced all current and previous links,
flags, bursts, speeds a, b, y and six errors per case within 1e−13 for
both speed definitions. Independent pressure crossings reproduced the
61 cases and both pooled scores.

A wearer credit and B nonfocal mark are retrospective. Timing cannot
verify attachment, speaker, direct path, masking, echoes, drift or
hearing. Missing annotations cannot establish silence. A decisive test
needs new pairs with continuous raw audio, synchronized depth and
verified sources and arrivals across dives. Collect more cases where
speed and change disagree within the same dive phase.
