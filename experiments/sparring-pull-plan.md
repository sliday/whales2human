# Does one whale close the gap between two clicking speeds?

@ormeilu · 21 December 2026 · exploratory follow-up to
[T02](../theories/current/shared-rhythm.md) and
[T-137](../theories/failed/sparring-tempo.md). Freeze before scoring.

## Scope

Choose the pair in [Berkenbaum et al., S130](../SOURCES.md#s130-mauritius-sparring)
because video and array directions support track identity beyond synchrony.
One day, 4 May 2023, Ali and Daren. Use both directions in scenes 3 and 8
(separate recordings, equal scene weight). Use scenes 4 and 9 separately
for weaker attribution. No fitting, split or independent replication.
Already seen the plots, paper, counts and related results, including the
[reviewer's timing reversal](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585)
and [#563](https://github.com/DenisSergeevitch/whales2human/pull/563).
No score yet for this rule. The original timing archive timed out.
Use the pinned v1 PDF, panel b, and T-137 stem reader and calibration.
The target is marked behavior on those plots. Tracking itself used rhythm.
No claim of online source separation, hearing or direct paths.

## Forecast

A might be slowing while still faster than B. Following A's *change*
(T-137) predicts B slows. Closing the *difference* predicts B speeds up.
At each B mark predict the mean interval to the next four B marks,
conditional on seeing all four in that scene. Keep long target gaps.
No four marks means unknown. Never infer silence.

Use B's last four gaps through issue (mean b) against b + (a − b)/4,
where a is A's four-gap mean through its last mark at least 100 ms before
issue, at most 600 ms old. No skipped marks. Both histories must have
positive gaps at most 600 ms. The lag provides a buffer on this receiver,
not a reaction-time estimate. To keep selection fixed under rounding,
allow every stem ±0.5 horizontal pixel. Abstain if any earlier A mark is
within one pixel of the 100 ms cutoff, the selected age plus one pixel
exceeds 600 ms, or either history could violate a gap limit. Use the same
scale within each panel. Do not select by the future trajectory.

## Defeat the rule

- Score average absolute error in ms, one vote per eligible B mark within
  scene. Report every miss, ties, losses and distinct cue endpoints.
  Insufficient support if either primary scene has fewer than 20 cases
  or fewer than five in either direction.
- With support retire this plot rule if either scene fails to save
  2 ms (T-137's margin), or the average fails to beat 95% of independent
  nonzero cyclic rotations of a within scene and recipient. Enumerate
  rotations or use 9,999 draws with seed 137. Preserve the two local
  speeds and B's entire record. Rotations can break shared changes.
- Challenge any pass with a scene and direction breakdown, first available
  disjoint four-gap targets per recipient, dropping A endpoints within one
  pixel of a B history mark, and cases where B was not already closing
  (b minus its prior four-gap mean times a − b is nonpositive). Compare
  B's eight-gap mean where the older history also passes. A sign reversal
  or unresolved timing/assignment leaves any apparent success inconclusive.
  The strongest rival is persistence at different speeds during the same
  activity, with apparent convergence from regression to B's own longer pace.
- How much could any single blend save? Minimize absolute error over weights
  0 through 1 in hindsight, separately per scene. Also bound the best
  possible saving under half-pixel rounding by allowing each row its own
  favorable intervals for target minus b and a minus b (even if incompatible
  across rows). Report this as an upper bound, never as a usable forecast.
  Show counterexamples. One encounter supports sensitivity checks only.
- Replay with the [T-137 environment](README.md#sparring-tempo) and
  `python -I experiments/sparring_pull.py paper.pdf --rows`. Check the
  primary cases and scores by an independent reconstruction. Seek new
  encounters with precise, independently localized clicks if unresolved.

## Diagnostic after the first score

The frozen quarter step lost 16.715 ms in scene 8 but saved 8.828 ms
after the proximity screen. The row-by-row bound still permits a 6.758 ms
saving. Keep the primary result. Before the follow-up, specify two checks.

1. Give each direction half the weight, then separate the clear and
   close cases by recipient. Compare giving each distinct A endpoint
   one vote within recipient. Check deletion of each contiguous block
   of four B anchor indices in turn to expose influential target runs.
2. Keep the same cases but enforce one displacement per plotted mark.
   For an upper bound on the quarter-step saving, bound each absolute
   baseline residual above by its secant over the rounding interval and
   each absolute adjusted residual below by its signed value using the
   plotted sign. Sum coefficients by mark before maximizing over its
   half-pixel displacement. This can rule out a rescue by rounding
   without asserting that any extreme is attainable.

The shared bound capped the scene 8 saving at −2.064 ms. It holds
membership fixed. To challenge that assumption, delete one stem within
one column of the opposite color at a time in each primary scene.
Try either color, recompute both directions from scratch, count losses
of support and report the full range of savings. This post hoc check
cannot recover missed clicks or certify assignments.
