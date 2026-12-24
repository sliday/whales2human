# What follows a five-second pause?

T02 · @Nafarion with OpenAI Codex · [#2044](https://github.com/DenisSergeevitch/whales2human/pull/2044)
· 23 December 2026 · exploratory on reused Dominica encounters
· [Archived plan](https://github.com/Nafarion/whales2human/blob/0f9404a08f6c5703ecf7ff6e7579af5cf413578d/experiments/pause-coverage/plan.md)
· [Transfer plan before the new scores](https://github.com/Nafarion/whales2human/blob/0f9404a08f6c5703ecf7ff6e7579af5cf413578d/experiments/pause-coverage/next-plan.md)
· [Full comparison and credits](../../experiments/pause-coverage/README.md)

**Overlap fails to predict a joint return reliably.** After five
seconds with no further listed train, ask which roles have a new
listing over the next 20 seconds. In 183 windows on 14 dates we
observe both in 69, wearer only in 25, others only in 39, neither
in 50. Both returned after 54/141 overlapping histories and 15/42
other histories. Overlap added .00039 nat per window on held dates,
lost .00062 on later dates and beat just 460/999 rotations. The
constant did better overall. The [local audit](../../experiments/pause-coverage/audit-notes.md)
followed those scores.

[Giving every window equal weight](../../experiments/pause-coverage/README.md#how-much-do-small-dates-matter)
raises the overlap gain to .00392 nat, below the planned .01.
The six smallest dates supply 15 windows. Without those dates in
both training and testing, the pooled gain reverses to −.00126.
The pressure advantage for any listing persists on the main tags.

## A missing entry need not be the end of the exchange

On 31 March 2015 the 090a table has a 20 s blank after the pause.
The aligned 090b table has **three** entries, lines 2547–2549 of
[S19A](../../SOURCES.md#s19a-retagged-deployment). The same starts
appear in [S01](../../SOURCES.md#s01-dominica-dialogues), another
annotation of the same encounter. Both tags are shallower than 2 m.
A second example, 19 March, fails the stricter wear screen.
Of 34 paired windows, 31 pass that screen, ten of those are blank
on the first tag and **one of those ten** has marks on the other.
See [clock diagnostics](../../experiments/pause-coverage/README.md#two-receivers).
No independent source or direct arrival has been established.
This challenges an inference of silence from a single table. It
cannot show that the same animals kept talking, or which animal left.

A [startup fault check](../../experiments/pause-coverage/README.md#can-a-startup-fault-mimic-an-earlier-dive)
removed one of 163 windows in the stricter single-recorder subset.
It left all 183 primary cases and the paired counterexample unchanged.

## Does the pressure forecast generalise to other recorders?

When predicting **any** new listing the pressure model lowered
date-balanced log loss from .62732 to .45795 on the main recordings.
Of 32 warnings for a shallow interval, 26 already had a shallow tag
at issue. Is the forecast robust to a different set of tag views?

For this additional check we trained only on the 14 main recordings,
excluding the target date, adjacent dates and same known wearer.
Apply to alternate recorders on their own clocks. We already knew
the alternate sample size and results from other models. These are
not the exact same instants, or new encounters. Of 45 gaps with
both roles in recent history, nine fail the hole screen and eleven
the ambiguity screen. The 25 remaining cases have 15 returns of
at least one role. No feature is chosen from the alternate scores.

| Test day, alternate tag | Listing / windows | Constant | Recent calls | Warning | Pressure |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 106b | 7/9 | .55475 | .49329 | 1.01062 | 1.36480 |
| 2015-03-19 078c | 1/3 | .90512 | .91886 | 1.05190 | .78804 |
| 2015-03-31 090b | 2/4 | .78165 | .65843 | .60061 | .52820 |
| 2015-04-01 091b | 3/5 | .70424 | .95625 | .75760 | .55122 |
| 2015-04-10 100a | 2/4 | .83230 | .93327 | .82640 | .73686 |
| Equal-date log loss | 15/25 | .75561 | .79202 | .84943 | .79382 |
| Equal-date Brier | | .27753 | .28317 | .31719 | .29095 |

**Failed transfer.** Pressure improves on a constant on four of
five dates but the loss on April 16 outweighs all four improvements.
The mean gain is −.03821 nat. Dropping one date or known wearer
gives −.11113 to +.15475. Only 571/999 rotations lose to the
observed pressure alignment. Excluding tags already shallower than
2 m leaves 17 windows and +.01559 nat. Looking at 106b after scoring, all
five shallow windows have a further mark (pressure loss 1.537,
constant .391). In the remaining four, two have a mark and
pressure still loses (1.150 vs .760). This cannot separate real
behavior near the surface from annotation loss. No change to
[the existing coverage warning](../current/deaf-surface.md).

## Replay

Use the [input and analysis commands](../../experiments/pause-coverage/README.md#replay)
from the repository root and keep the same external D directory.
For the transfer alone after input preparation run

```bash
python3 -B -I experiments/pause-coverage/next.py . "$D" "$D/clall.txt"
```

Expect 25 alternate examples, the two score rows above and 571 of
999 rotations beaten. The [independent check](../../experiments/pause-coverage/check.py)
recounts coverage, both examples and the principal pressure scores.
A second timeline reconstruction and BFGS fit separately reproduced
the alternate sample, transfer losses within .000001 and the rotation
count. As a post hoc cross-check, enumerating every combination of
the five circular shifts (9 × 3 × 4 × 5 × 4 = 2,160) gave 1,202
worse alignments and two ties.
Independent, continuous annotation through surfacing on both
receivers is the next discriminating test.
