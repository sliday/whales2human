# Does an earlier nonoverlapping second add information about a marked second?

@alitsvin with Codex. [#2266](https://github.com/alitsvin/whales2human/blob/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-plan.md)
used current audio alone and #2269 used a whole-file center. #1020
compared timing products on Gulf data. Here test a single fixed lag
on familiar Remote and S04 recordings. A local run of activity could
help beyond peak contrast within one second. A competing explanation
is persistence of recording conditions or annotation practices.

## Frozen panel and model

Use every complete #2266 second t with t>=2 and a contiguous earlier
second t−2 in the same file. Expected 3,636 Remote and 3,658 S04,
including 12 and 15 with >12 worksheet entries. Never cross files.
The target at t is any worksheet entry. Feature g(t) is #2266's
maximum natural log height ratio between successive ranks 1–13
after 10 ms suppression, using 20 ms filter context on each side.
The lag leaves a 960 ms gap between filter contexts. The current
observation includes 20 ms after the second. No previous target
labels or future features. Estimate annotation presence offline,
not a forecast of the next second or a test of animal memory.

Compare source prevalence, g(t) only and g(t) plus g(t−2) on the
same rows. Train on all eligible seconds of the opposite panel
with training means and population SDs (one for constants),
summed logistic loss plus half squared slope norm and free intercept.
For diagnosis only, keep that fitted model and average squared
probability error over all within-test-file permutations of lag
values. Compute the exact expectation by averaging each target's
loss over every lag value in its own eligible file. This retains
the file distribution and destroys pairing on average. It may
include overlapping or future values and is never a usable predictor.
No model selection or permutation significance test.

## Criteria

Require strictly lower Brier error with lag than all three comparisons
on both panels and after each test date-group omission leaving >=100
seconds. Keep fits fixed. Report per file and day, equal-weight file
and day means, clipping, sensitivity and unmarked alerts at probability
>=.5, misses among >12-entry seconds and results for marked starts
versus continuations defined by absence versus presence at t−1
only after prediction. For permutation report expected rates under
the same randomization. Reuse, dependence, Remote filename proxies
and just two S04 dates limit inference. Unmarked does not mean silent.
