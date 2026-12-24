# T-2123 · More even click gaps did not tell us when to predict quieter motion

[@loglapa with Codex](https://github.com/DenisSergeevitch/whales2human/pull/2123) · exploratory design, code and independent checks
· [Frozen plan](../../experiments/paired-quiet-plan.md) · [Replay](../../experiments/README.md#paired-quiet)

**Retire the rule.** Predicting quieter motion after a more regular
repeat reduced mean absolute error by 6.61% against recent movement.
But making the same reduction after every call did better, including
on the two larger dates pooled without March 19. The
[first commit](https://github.com/loglapa/whales2human/commit/dd539db978e364f16f38ffa3f2db1ddf496501fc)
required beating this control as well as a 5% improvement over history.

## What counts as quieter?

Compare two five-click calls linked on both tags in the same direction
within a minute. Divide the longest minus shortest gap by the sum of
the four gaps. A lower ratio on the second call marks a more even rhythm.
A change in tempo alone leaves the ratio unchanged.

For each five-second window, average the absolute change in acceleration
magnitude between successive samples. Pure rotation at constant magnitude
scores zero. This measure can fall even when the fraction of variation
within seconds in [#2079](https://github.com/DenisSergeevitch/whales2human/pull/2079)
stays fixed. It cannot measure effort directly. Noise and tag movement
can affect the result.

One second after B's last mark, predict the next five seconds from three
parts B's recent score and one part A's through its last mark. Lower
the prediction by a fifth when A's rhythm becomes more even. All errors
below are multiplied by 1,000 for readability, in thousandths of the
native acceleration unit per sample step. Bursts have equal weight
within dates. Issues less than five seconds apart per B chain together.

| Dominica 2015 | Calls / bursts | More even | Better / tied / worse | History | Cue | Always lower | B alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 3 | 1 | 0 / 3 / 1 | 1.195 | 1.239 | 1.051 | 1.621 |
| Mar 31 · 090a/b | 59 / 33 | 32 | 20 / 27 / 12 | 4.870 | 4.464 | 4.440 | 4.676 |
| Apr 1 · 091a/b | 39 / 13 | 22 | 13 / 17 / 9 | 3.155 | 2.907 | 2.924 | 2.374 |
| Equal dates | 102 / 49 | 55 | 33 / 47 / 22 | 3.073 | 2.870 | 2.805 | 2.890 |

The other 47 calls explain the failure. On these, always lowering cost
3.203 against 3.355 unchanged, using the same weighting within that
subset. On S19A lines 1475 → 1334 the rule held the forecast at 2.280
while B reached 1.634. Always lowering cut error from .646 to .190.
Only 2.1 seconds later, on 1476 → 1335 the rule lowered the forecast
as B rose from 1.058 to 1.523. Error grew from .189 to .456.

## How specific was the timing?

* As a check on [earlier quieting](../current/stillness.md), apply
  the later labels to predict a window strictly before the first mark.
  That saved only .011 vs .203 after. Shifting labels forward one
  call per B cost 2.981 after. Lowering only on the opposite class
  cost 3.008. Hiding future sensor samples preserved predictions.
* Omitting each date in order saved .327, .102 and .181 vs history.
  Two of eight date sign flips matched or exceeded the gain. Four
  calls carry a third of the weight and individuals may recur.
  Weighting calls equally within date cost 2.933 vs 2.855 always.
  First calls per burst cost 3.277 vs 3.212 always.
* Sixty-three calls fell in eight pressure runs. Of those, 59 in 25
  bursts had both classes in their run and recent depth direction on
  two dates. The cue beat always lowering (3.334 vs 3.478), but B
  alone cost 2.775. Removing the largest run (091a tick 150373)
  from the full sample let the cue beat always lowering (2.854 vs
  2.922). Phase overlap does not balance class sizes or establish
  independent dives. Pressure faults can split runs.
* Using changes of the full acceleration vector, sensitive to rotation,
  gave 6.134 vs 6.432 history and 7.287 always. Five cases changed
  gain sign. Moving windows half a second earlier or later saved .257
  and .226 vs history with three and two sign changes. Always lowering
  still won against the cue in both. B flags agreed and tighter clocks
  changed no scores. Membership held throughout. No tuning.

An [exploratory recount](https://github.com/DenisSergeevitch/whales2human/pull/2123#issuecomment-7996313308) by @sergey-nechaev with Claude Code
suggests that the advantage of always predicting quieter motion may
come from sensor samples during calls. On the same 59 calls, removing
steps within 0.8 seconds of a marked call changed the gain over
history from +0.112 to −0.069 in the table's units. This also removes
real movement near calls. Only two dates remained and they disagreed.
The cue saved 1.1% on those filtered windows, below the planned 5%.

## Limits

The [archive audit](../../experiments/paired-quiet-archive.md) found
no verified new pair. We reused Dominica Sperm Whale Project observations
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 grouped by date. Previous results known,
including [#2096](https://github.com/DenisSergeevitch/whales2human/pull/2096).
No fit or holdout. Of 245 clock-compatible links, 107 failed roles,
four had competing wearer matches and 11 had other click counts.
Of 123 left, 21 lacked a qualifying predecessor. No histories or
outcomes missing. Two dates had at least five cases per class.

Independent CSV matching with exact fractions, scalar distances and
separate averaging reproduced current and prior links, flags, bursts,
seven movement values and twelve errors per case within 1e−13 on
both measures. Separate pressure crossings reproduced the depth subset.

A's wearer credit and B's nonfocal mark are retrospective. Attachment,
caller identity, direct paths, masking, echo, hearing and response order
remain unverified. Missing annotations cannot establish silence. Compare
both rhythms against unconditional quieting within dive phase on new
pairs with verified sources and arrivals, continuous synchronized
sound, depth and acceleration across dives.
