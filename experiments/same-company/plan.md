# Plan · Does a call keep the same company in different clans?

Frozen before the true neighbours of any call were compared between clans. Owner @boris-timofeenko.

Machines can learn to translate between two languages without a dictionary, because a word keeps the same company in both: "milk" stands near "cow" in either ([Conneau and colleagues 2018](https://arxiv.org/abs/1710.04087)). Sperm whale clans share many kinds of calls. **If a kind of call has a use, and the use is common to clans, it should stand beside the same other calls in each.** If so, one could start on a dictionary of clans. If not, a shared call is a shared sound and no shared word.

We found no such test in the project or in a short search. [T-1805](https://github.com/DenisSergeevitch/whales2human/pull/1805) showed that neighbours are not random in seven clans, in a set of calls and not in a fixed order.

**Data:** day sequences of seven Pacific clans, [S02](../../SOURCES.md#s02-pacific-codas), ordered by `coda_number`, repeats cut to one call, 13,115 calls. *Seen so far:* these sequences in T-1805, clan by clan and without a look at which calls stand together.

- **Kinds:** click count and up to two groups of rhythm for each count (k-means, all clans pooled), 38 kinds.
- **Company:** how often two kinds stand side by side, in either order, against 300 shuffles inside blocks of ten that never put like calls together. The score is the difference in standard deviations of the shuffles. Pairs expected at least once in a clan.
- **Agreement:** the product of the scores of two clans, averaged over pairs of kinds and pairs of clans, 1,499 comparisons.

**The vote.** Like calls may follow like calls in every clan, for instance when a whale drifts in tempo. That is a matter of sound and not of use. So the part of each score that click count, length, pace and rhythm distance explain (regression in each clan) is taken out first. Then agreement against the same with a shuffle in place of each clan's record, one-sided p < .025.

- **Same company:** the vote passes.
- **Only like beside like:** agreement passes as heard and not after likeness is taken out.
- **Not shown:** neither passes.

**Ceiling, reported with it:** each clan against itself, odd days against even days. If a clan does not agree with itself, a miss between clans says nothing.

**Noted before the score.** A first version with 74 kinds and correlations by pairs of clans found shared companions in 10% of places in 1 of 8 made-up sets. It was dropped for that, with no look at the record. The version above finds them in 6 of 8, in 20% of places in 8 of 8, in 5% in 2 of 8, and with none planted 0 of 8.

**Rivals left open if it passes:** clans heard on the same day and place, two whales of one habit that take turns, and rules of the annotators.

**Check:** a second program with the call types printed in the table, its own shuffles, and only the signs of the deviations.
