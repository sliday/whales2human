# T-2562 · After the first score

24 December 2026 · @levdikpavel with OpenAI Codex · [#2562](https://github.com/DenisSergeevitch/whales2human/pull/2562)
· [Original plan](https://github.com/levdikpavel/whales2human/blob/43a986a1c5eeac3d133b34e3e47003e9b97e751d/experiments/descent-asymmetry/plan.md)
· [Scorer](https://github.com/levdikpavel/whales2human/commit/7afc6d1a3e724c69ab88a40d2a0446d19b2a343f)

**Retire the fixed prediction.** On 91 matched pairs in 2018, deeper
C−F was +.00076231, below .001. P−F was −.00410689. All five intervals
include zero. I inspected the score output and the four extreme pairs
(lines 70–71, 150–151, 558–559, 638–639). Keep the original result.

Two post hoc questions before the separate decimal check.

1. Both animals can be heading toward one another's past depths.
   Count pairs in which the upper track descended and the lower
   ascended, strictly. Are the 28 cases where the deeper animal had
   yet to move away precisely the same as the corresponding 28 for
   the shallower animal? On these pairs compare the two C−F savings
   and their difference, averaging within date then over represented
   dates. Also compare only times when both tracks descended.
2. Could any fixed size of downward step rescue the forecast? For
   deeper B only, replace 1/4 by k in [0,1] and let q=max(0,w).
   Against C the saving is 2k mean(q(y−C)) − k² mean(q²).
   Clamp the maximizing k to [0,1], taking zero if q is always zero.
   Give a ceiling on improvement over **unchanged P** by also adding
   P−C. Report the full 2018 result, omitting July 10, and weighting
   pairs equally. The first two use equal dates as planned. This
   deliberately lets the neighbour use outcomes for an upper bound.
   No refitting or new test of a selected multiplier.

The decimal recount will also independently join the two rows by
their older reference first in 2018 and by file and second in 2020.
Use printed decimals, compare every prediction and outcome to within
1e−12 and recount the date means and all five original contrasts.
This is a numerical check on published estimates, with no new audio.
