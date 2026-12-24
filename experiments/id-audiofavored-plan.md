# Does one shared distractor create persistent query preference?

Exploratory for @alitsvin on the same recordings as audiolabelbias
2cc1a071f. Its profile ranking favored one query in both directions
62.94% of the time. Audiofalsewinner grouped individual orientations
by winning candidate. Audioassignment forced one-to-one use of two
references. Here remove the identical distractor inside each reciprocal
comparison while preserving both query clips, both changing references
and all weights. This is diagnostic only. No listener or identity claim.

Reconstruct the exact 1,697 five-clip sets from audioabsent d9db9feeb
as in the [parent plan](id-audiofavored-parent.md). Unmixed is empty.
For two queries Q and U and earlier same-label references A and B,
compare each query's maximum normalized #1754 x9–38 cosine to A,C
then B,C, with identical third-label C. Recheck both stored margins.
Classify the two Q-minus-U signs as correct switch (+,−), reversed
(−,+), fixed Q or fixed U, ties at absolute difference ≤1e−12.
Repeat with only A then B. Tabulate transitions, especially original
favorites preserved, newly created and removed. Compare favorite
direction to C alone. The change in Q-minus-U margin equals the
positive cosine gain from C for Q minus that for U.

Within each full gallery record whether both queries choose C,
both choose the changing reference, or split. Count how often the
favored query itself uses C in neither, one or both orientations.
Separately compare A versus B for each query. Do they both choose
the same one? Classify each exclusively by strict cosines using the
same tolerance and record ties separately. This last statistic tests
preference for one reference across queries, distinct from preference
for one query across references.

Average indicators and transition shares over triples within the
same query pair, then query pairs, then dates equally. Show raw
counts, days, label and date deletions, and maximum PCM-disjoint
support for the original favorites and each transition. Use binary
packing with zero solver gap. For full panel maximum packs bound
counts of favorites preserved and created by C. Compare weighted
joint shares, never reweight after conditioning on a favorite.
Only call a mechanism dominant if it explains over half of original
favorites on both query days. Explicitly flag single-pair support.
