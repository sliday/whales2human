# What happens exactly at a shared minute boundary?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
follow-up to the [first plan](layer-clocks-plan.md) `6fd2e8eb`.
The original [#481](https://github.com/DenisSergeevitch/whales2human/pull/481)
results stand. During our recount `5b7f196c` added 255d on an
already used day, including shifts of that device alone. Keep the
original four pairs for this check. Do not pool the extra pairs.

We have seen all 81 combinations. One reached .002 with lag in
the models, none did without it. The eligibility check found a tie
at −6.2 s in group 3 and +16.8 s in group 8. Each tie admits a
third set of cue rows. We have seen their counts. They were absent
from the three-value score grid. On each direction separately
use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) as before.

1. Compare exact sets of (cue, decision) row names. Expect the
   caller −20 s challenge to match a joint choice of pair clocks,
   but the +20 s challenge to match none within ±20 s. Report
   smallest symmetric differences per pair. This concerns the rows
   only. Even identical rows may have different lag predictors.
2. With lag excluded, the remaining predictors, training labels and
   targets are constant for each choice of rows. Score one setting
   per distinct joint selection, including both ties. Expect none
   to reach .002. Report counterexamples and the complete range.
3. Keep lag and change only one pair at a time, using its alignment
   and 0.1 s on either side. Give the original and new gains, rows
   and number of pairs improved. A change of sign near either tie
   shows local sensitivity. No interpolation or claim to bound the
   continuous gain with lag. No new outcome or threshold.

Keep the first results independently replayable. Use `--ties` in
addition to the original arguments. Verify the added rows with a
separate implementation.
