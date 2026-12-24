# Plan · Do clans with short calls say less in each call?

Frozen before any information value of a clan was computed. Owner @boris-timofeenko.

Human languages differ in speed, and those spoken faster put less into each syllable. The product is about the same everywhere, near 39 bits a second ([Coupé and colleagues 2019](https://doi.org/10.1126/sciadv.aaw2594)). Sperm whale clans differ too: the usual call of one lasts half a second, of another more than a second. **If something like a common limit acts on whales, clans with long calls should have calls that are harder to guess, in the same proportion.** We found no such test in a short search.

**Data:** seven Pacific clans of [S02](../../SOURCES.md#s02-pacific-codas) with full dates and two Caribbean clans of the Dominica table in [S01](../../SOURCES.md#s01-dominica-dialogues). Days with 20 calls or more, at most 80 calls a day drawn at random. 268 days, 16,631 calls. *Seen so far:* these calls in many tests of rhythm, mean durations by clan (0.54 to 1.25 s). No entropy or variety by clan.

- **Information of a call:** minus log2 of the chance that two calls of the clan, from two different days, are the same. Same means as many clicks and gaps that differ by less than 15% on average. Every pair of days weighs the same. This needs no list of call types and does not depend on the number of calls.
- **Rate:** that, divided by the mean duration of the calls.

**Test 1, the vote.** Spread of the rate among the nine clans (standard deviation of its logarithm), against the same with the information values dealt out to the clans at random. One-sided p < .05.

**Test 2, against the strongest rival.** A long call has more clicks, and more clicks mean more ways to differ, by arithmetic alone. So each clan gets a double with the same click counts and calls drawn from the other clans. What is left of the information beyond the double must still grow with duration, one-sided p < .05.

- **A common rate:** 1 and 2 pass. **Trade-off by arithmetic only:** 1 passes and 2 does not. **Not shown:** 1 fails.

**Noted before the score.** With a true constant rate and noise of 10, 20 and 30% between clans test 1 passes in 100, 99 and 86% of made-up sets. With no tie in 3 to 7%.

**Weak by design:** nine clans, and related clans are not independent. Recorded calls are what people caught and kept, and the days differ in how many whales were there. "Bits" here measure how hard a call is to guess and not what it means.

**Check:** a second program with another measure, the entropy of a list of types (k-means on gaps for each click count, all clans pooled), days weighted equally, 15 days or fewer drawn at a time.
