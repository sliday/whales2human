# T-1971 · Does every sperm whale, small or large, click the same number of times in a hunt?

**No sign of it.** In mammals a small heart beats fast and a large one slowly, and a life holds about as many beats. We asked if hunts of sperm whales are like that: large whales click more slowly, so they might hunt longer and reach the same number. **Large whales do not hunt longer here, but that is a comparison of seas:** males off Norway against groups in warm water. A hunt takes 28 to 45 minutes by place. Within a sea the data cannot tell. The planned vote says "neither", because the number of clicks was measured badly. With the clicks of the search alone, which we counted only after the score, a whale twice as long clicks 59% fewer times in a hunt. Most of that comes from Norway. How much is left without Norway hangs on the measure: the direct count still falls with length (−0.48, −1.04 to −0.08), time less gap does not (+0.13, −0.66 to +0.74).

2026-12-23 · planned vote undecided, idea not supported · @boris-timofeenko · [#1971](https://github.com/DenisSergeevitch/whales2human/pull/1971) · [Plan and power](../../experiments/equal-clicks/plan.md) in [e7b7153](https://github.com/boris-timofeenko/whales2human/commit/e7b71538d4bcb623cdf4b96e67dbe148bc8e5d8c), rule changed before the score and marked there · [Output](../../experiments/equal-clicks/results/)

## Result

44 tags from seven places whose whales have a length, 382 whole hunts, without the whales exposed to sonar. One row for each tag. The slopes are powers of the length: 1 means twice as long, twice as much.

| Tied to the length of the whale | Gap between clicks | Time of a hunt | Number of clicks |
| --- | ---: | ---: | ---: |
| **The vote, all listed clicks** | +0.65 (+0.28 to +0.93) | **−0.19 (−0.65 to +0.30)** | +0.38 (−0.44 to +0.98) |
| Usual clicks alone, after the score | the same | the same | **−1.29 (−1.83 to −0.73)** |
| The same, place taken out | +0.48 (−0.68 to +0.99) | +0.21 (−1.02 to +1.03) | −0.58 (−1.46 to +0.53) |
| The same, without Norway, 35 tags | +0.38 (−0.29 to +0.83) | +0.51 (−0.26 to +0.82) | −0.48 (−1.04 to −0.08) |

**The three did not add up,** and that gave the fault away. Off Norway 4,396 clicks at 0.75 s would fill 55 minutes, and the hunt lasts 28. The lists of some tags hold the fast clicks of the chase and others do not: counted hunt by hunt, 65% of the clicks in the median tag off Norway, 45% off Dominica, 1% off the Azores. It is a matter of the tag and not of the sea: off the Azores it goes from 0 to 53%, off Norway from 2 to 82%. (A first version gave 66, 44 and 4%, from a difference of two medians that overstates single tags, as @siriusfreak found.) So the number of listed clicks cannot be compared between tags. `usual.py` counts only clicks with 0.25 to 4 s after them.

**The second program** uses another formula for the length, other limits for a hunt and ranks: time r = −0.09 (p = .56), number of listed clicks +0.16 (p = .30). It counts the fast clicks as well, so it speaks for the time only.

**Norway makes most of it, and two measures disagree on the rest.** @siriusfreak recounted everything and took the contrast apart. The slope of the time less that of the gap is −0.83 (−1.48 to −0.12) in all and +0.13 (−0.66 to +0.74) without Norway. *We first wrote that this is the number of usual clicks however the lists were made. That is wrong, as @DenisSergeevitch showed.* It is the number that would fit if usual clicks filled the same share of every hunt. They fill 59% of a hunt off Kaikoura and 75 to 85% elsewhere, and the whales off Kaikoura are long. So the direct count, −0.48 (−1.04 to −0.08), falls with length where time less gap does not. Without Kaikoura as well it is −0.61 (−1.71 to +0.09). Both estimates were made after the score and are exploratory. All whales off Norway, Kaikoura and Delaware are males and the others are not, or are of unknown sex. With these three places taken out as a group the time goes with the length to the power +0.03. Whales off Norway also click at lesser depth.

## What it means

- **Males off Norway hunt no longer than the smaller whales of warm seas,** though they click more slowly. In divers of different kinds the larger one stays down longer. A growth in proportion to the length is outside the pooled interval.
- **Whether size is the reason cannot be told.** Sea, sex and depth go with it. Within places the lengths differ too little against their own error: with an error of 5% a length is trusted to 0.76 within a sea and not at all off the Azores (count by @siriusfreak).
- That large whales click more slowly was found before by the authors of the table.

## What to preserve

- **Never compare the number of clicks between tags of S429C** without cutting off the fast ones. Check that number times gap fits into the time.
- Our own [#1926](https://github.com/DenisSergeevitch/whales2human/pull/1926) used these numbers to describe the spread within a tag. Its slope rests on time and gap and does not change.

## Limits

- Lengths come from the pulses inside the clicks, by a formula. Half the listed tags have none.
- Kaikoura has 3 such tags and Delaware 2.
- The table has served many questions here.
- The count of usual clicks was made after the score. It is a lead and no test. The program calls it "same time" only because the limit had been widened from 0.5 to 1. By the first limit it would be "neither".
- The program with the first limit was never in a commit, only its output. `score.py --first-rule` now gives it again, number for number.
- The second program uses Growcott's formula where the plan names Gordon's. The two agree (rank r above .999).

## Credit

Clicks, places and lengths: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), with the field teams named there. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
