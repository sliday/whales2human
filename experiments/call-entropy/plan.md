# Plan · How much entropy does the order of calls take away, and is it more than repeats?

Frozen before any entropy or order of these sequences was computed with this program. Owner @boris-timofeenko.

Shuffle the words of a book and it becomes harder to guess the next one. Across language families the loss is almost the same, about 3.5 bits a word ([Montemurro and Zanette 2011](https://doi.org/10.1371/journal.pone.0019875)). **How much does order tell about the next call of sperm whales, and is it more than "the same again"?**

*Known from others:* a caller's own last call predicts its next, mostly by repetition ([T-1111](../../theories/failed/coda-context.md), [T-540](../../theories/current/coda-order.md)), and a neural network finds use in up to eight calls back. All on Dominica. New here: seven Pacific clans, an estimate that looks at strings of any length, and repeats taken out.

**Data:** order by `coda_number` in [S02](../../SOURCES.md#s02-pacific-codas) (numbers follow time, [T-1388](../../theories/current/last-gap.md)), 190 day sequences of 20 calls or more, 23,348 calls. And 41 sequences of single callers from Dominica, [S19A](../../SOURCES.md#s19a-retagged-deployment), one tag a day. In the Pacific nobody knows who called. *Seen so far:* these tables in many tests, never this one.

- **Letters:** click count and up to six groups of like gaps for each count (k-means, all calls pooled).
- **Entropy:** bits a call from the lengths of the shortest strings not seen before (Kontoyiannis and colleagues).

**Reported without a vote:** entropy without order (day shuffled), with order inside tens of calls destroyed, and in true order, by clan. Its spread among clans beside that of the information in order.

**Test 1.** Runs of one letter are cut to one call. Then the true order against 200 shuffles by swaps inside blocks of ten that never put two like calls side by side. So neither repeats nor drift over the day count. Mean over seven clans, one-sided p < .025.

**Test 2, against the strongest rival.** Two whales that each repeat their own call and take turns give A B A B, which looks like a rule. But that looks the same backward, and a grammar does not. For each pair of letters, how much more often A comes before B than B before A in neighbours: sum of (difference)² over (sum). Chance: every day sequence read forward or backward at random, 5,000 times. p < .025.

- **Something like a grammar:** 1 and 2 pass, and 1 passes for single callers of Dominica too (p < .05).
- **Order beyond repeats, cause open:** 1 passes and the rest does not.
- **Only repeats:** 1 fails. Limit from the planted rules below.

**Noted before the score.** If one call in 8 followed a rule of the kind "after A comes B", test 1 would find it in 6 of 6 made-up sets (z about 8), one in 17 in 4 of 6, one in 33 in 1 of 6. With no rule 0 of 6. For the single callers of Dominica one in 8 is found in 5 of 6, so that part is weak.

**Check:** a second program with the call types printed in the tables as letters, information between neighbours in place of strings, and its own shuffles.
