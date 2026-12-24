# Plan: how alike are the click paces of whales of one day, when few days set the usual pace?

Owner @cheack, with Claude Code. An audit of the ranges of [shared pace](../../discoveries/shared-pace.md) (T-1978) by @abarsegov. Exploratory, no new whales. It can pass no check of the progress bar.

## Question

The score of T-1978 is 1 if whales of one day always share a pace and 0 if they are as different as whales of different days. The usual pace of a season is the mean of its days, and in tests 2 and 3 a season has as few as 2 days. A day then pulls the usual pace towards itself, and whales look less alike than they are. The page saw this: whales of other days score −0.34 and −0.21 there, not 0. Its 95% ranges draw days again and know neither of this pull nor of the small number of days. **Do the two confirmed tests stay above zero with a range that allows for both, and how alike are the whales then?**

**Closest:** the page itself, which compares with whales of other days. That guards the verdict against zero, not the size or the range. [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716) and [#2718](https://github.com/DenisSergeevitch/whales2human/pull/2718) asked about ranges for course and depth at Blake Escarpment, where nothing is subtracted that few days set. We found no such check for pace.

**Seen before this plan:** all published scores and ranges, and the made-up whales below. Not seen: any range by this method. From the made-up scores we already expect both lower ends to lie above 0.

## Method

[`days.py`](days.py). Tables of T-1978, SHA-256 pinned. Pairs, usual pace, the cut at ±0.5 and the score are written again as in `pace.py`, and give the published counts and scores.

- **Made-up whales.** The real recordings, days, seasons and pairs stay. The logarithm of the pace is √s · (part of the day) + √(1 − s) · (part of the whale), times the spread of the real paces of the set. **s is what the score should be.** 4,000 worlds for each s from 0 to 0.95 in steps of 0.05.
- **Five kinds of worlds.** Bell. Long tails (t with 5 degrees of freedom). Days in a row: half of the part of the day belongs to a run of days at most 2 dates apart in one season. Uneven days: both parts of a day are multiplied by exp(0.5 · bell), scaled to a mean square of 1. Very uneven: the same with 0.8.
- **Allowed s.** Every s for which the published score lies in the middle 95% of the made-up scores, read off straight lines between the steps.
- **A kind counts for a set** only if at least 10% of its worlds, at s = 0, 0.3 or 0.6, give a range from drawn days as wide as the real one. A kind that never spreads like the real days would give too narrow a range.
- **The range of a set** runs from the lowest to the highest s allowed by any kind that counts.

## What the check shows

[Output](check.txt).

| Set | Drawn 95% range holds the true s | Middle score at true s = 0.6 | Kinds that count |
| --- | ---: | ---: | --- |
| First set, 113 days | 88 to 93% | 0.58 to 0.59 | all |
| **Test 1**, 31 days | 83 to 91% | 0.56 to 0.58 | **none** |
| Test 2, 15 days | 78 to 87% | 0.49 to 0.53 | all |
| Test 3, 30 days | 80 to 88% | 0.52 to 0.53 | all |
| Tests together, 76 days | 75 to 90% | 0.53 to 0.55 | uneven and very uneven |

**Test 1 gets no range.** Its real days differ more than those of any made-up world. The bell alone would have given it a lower end above zero. That would be wrong to use, so the rule was set before the score.

## What we will read

1. Test 2 and test 3 **stay confirmed** if the lowest allowed s is above 0.
2. The likeness is **understated** if the middle s of a set, by the bell, is higher than its score.
3. The verdict of test 1 stays "not confirmed" whatever else comes out.

## Limits known now

- Noise, loudness and gaps are not taken out. Without them only test 3 stayed above zero on the page.
- The same whale may be in several recordings of a day. The worlds draw it anew each time.

## Note after the score, 24 December 2026

One cell of the table above was read wrongly from the check: for the tests together, long tails count too, beside uneven and very uneven. The program applied the rule as written, and the range is the same with or without it.

The words "its real days differ more than those of any made-up world" about test 1 said too much. Drawn ranges as wide as its own are rare, in at most 9.4% of worlds of any kind, so none passes the cut of 10%. The cause is unknown. A direct measure of how uneven the days are does not set test 1 apart.
