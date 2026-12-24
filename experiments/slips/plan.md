# Plan · Does a sperm whale break a call off and start it again?

Frozen before the order of any pair was looked at. Owner @boris-timofeenko.

People stop in the middle of a word and say it again whole. That takes an ear for one's own speech, and we found no report of it in whale calls. **If whales do this, a call that is only the front of the usual one should come right before the whole one, and not right after it.**

**Data:** [S19A](../../SOURCES.md#s19a-retagged-deployment), one tag a day (the one with most calls), calls of one caller in a row with a pause under 10 s. 17 days, 3,433 calls, 2,836 pairs. *Seen so far:* these calls in many earlier tests, among them last gaps and repeats. For this plan the pairs were counted without their order.

- **Broken pair:** the two calls differ in the number of clicks. The gaps of the short one match the first gaps of the full one at the same speed (mean |ln ratio| below 0.10) and do not match its last gaps. And the full form is at least twice as common with this caller that day as the short one.
- **Ornament pair:** the same, with the short form at least twice as common. Extra clicks at the end of a common call are known ([Sharma and colleagues 2024](https://doi.org/10.1038/s41467-024-47221-8)), so these are kept apart.

**Counted blind to the order:** 16 broken pairs on 6 days, 59 ornament pairs, 10 pairs that match the back only.

**Rival:** a last click that the annotator or the program missed. That hits the first and the second call of a pair equally often. So only the order counts.

**Test:** the share of broken pairs with the short call first. One-sided exact binomial p < .05 against one half, and the same with the signs of whole days flipped.

- **Slips are shown:** both pass, and the share is higher than in pairs that match the back only.
- **Not shown** otherwise. Then the bound is the result: the number of short-first pairs, with its exact 95% limit, for each 100 calls. In human talk repairs come several times in 100 words.

**Power:** with 16 pairs the test needs 12 short-first. If 9 of 10 pairs were slips it would pass in 98% of cases, if two of three in 34%. So a rare slip among many missed clicks cannot be seen.

**Also reported, no vote:** order in ornament pairs, limits of 0.07 and 0.15, pauses inside the pairs.

**Blind spot:** a call broken off after one or two clicks is not in the tables, which list calls from three clicks on.

**Check:** a second program with NumPy and pandas, no shared code.
