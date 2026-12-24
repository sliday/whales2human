# Does an eighth mark help decide whether to retain a seven-mark split?

Exploratory after [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
and [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172).
[#1561](id-stitch.md) assembled a new six-mark partition from constrained
four-mark orders. [#2179](https://github.com/DenisSergeevitch/whales2human/pull/2179)
perturbed a gallery and query for naming fixed tracks. Here delay a
decision on an existing unnamed split. Original outcomes are familiar.
Only [support](id-trackrepeat-support.txt) checked for eighth marks.

## Frozen support

Keep every original unclipped seven with a next isolated mark in the
same component or recording, total span through mark eight at most two
seconds, eight complete distinct unclipped 10 ms cuts. No replacement
for unavailable cases. This retains 53/67 S07 including every double
and only 17/31 singles. With so few singles and previously few errors,
also test Remote (293/391, 30 singles) and S04 (97/146, 20 singles).
Keep 3+ rows. Source targets always refer to marks 1–7. The eighth
may introduce a new row. Do not select by that fact.

## Decision and controls

Reproduce original spectral masks, probabilities and #2167 gates on
each supported subset. Both frozen fits separately on S07 and opposite
corpus only on Remote and S04. Recompute the same spectral minimum
on marks 2–8, using no labels. Retain the original gate only if both
splits are unique and the six shared positions give identical partitions
up to swapping sides with both sides represented. All six together
never qualify. Do not require a second confidence threshold.

Compare to original confidence alone at exactly the retained count
globally and within each date or recording block. Fractional boundary
ties. Also compare requiring only that marks 2–7 have both groups
in the first split, ranked by first confidence at the same count.
This checks for gains obtainable before mark eight. Show first gate,
veto losses, row counts, all error types and delay. Report each block
omission with global reranking, plus a greedy restriction to disjoint
eight-cut hashes in file/start order and one example per file on the
worksheet panels. Count eighth-mark new rows separately.

Require in each comparison at least 20 retained proposals, at least
one extra exact result over both matched controls globally and within
blocks, fewer single-row errors than confidence globally and positive
gain over confidence after every block omission. Shared marks can
preserve a wrong split. This is retrospective annotation agreement,
without identity claims or independent replication across fits.
