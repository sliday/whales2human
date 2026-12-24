# T-2054 · After a fast start the caller is deeper a little later

**Inconclusive. On two unscored dates the caller was deeper within a minute after 5 of 5 fast starts and 1 of 6 slower ones (one-sided p .013). That is the planned result and it meets the threshold by the words of the plan. But it depends on where the grid of 0.5 ms starts, which the plan never says.** Our frozen program also left out one bin that the words include, and gives 4 of 5 (p .067). The maintainer [decided](https://github.com/DenisSergeevitch/whales2human/pull/2054#pullrequestreview-6488421925) that the words of the plan count and that the test does not pass the check *held*. The progress bar is unchanged.

[W02](../../discoveries/dive.md) says: when the first five clicks of a call take less than 0.5 s, the caller stays down long. [T-1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) shows that such calls are made on the way down. Both rest on tags of 2014 to 2016. We asked the same of three tags on 20 and 23 May 2018 ([S04](../../SOURCES.md#s04-may-recordings)), where the callers are marked but no depth is given. We read the depth from the sound: each click comes back from the sea surface after 1.3 ms for each metre of depth. The [plan](../../experiments/fast-call-deeper/plan.md) with all rules was [public](https://github.com/DenisSergeevitch/whales2human/commit/47f5a5b6da9f7147772cd268a118c6491de402ea) before any depth was read.

## Result

| | Fast start, deeper | Slower start, deeper | One-sided p |
| --- | ---: | ---: | ---: |
| **Words of the plan** ([second program](../../experiments/fast-call-deeper/second.py), written by an agent that saw only the text) | **5 of 5** | **1 of 6** | **.013** |
| **Frozen program** ([score.py](../../experiments/fast-call-deeper/score.py), run once) | **4 of 5** | **1 of 6** | **.067** |
| 20 May, words / program | 1 of 1 / 0 of 1 | 1 of 5 | .33 / 1 |
| 23 May, both | 4 of 4 | 0 of 1 | .20 |
| Single calls, words / program | 24 of 24 / 22 of 24 | 6 of 58 | not independent |

The plan asked for at least 80% deeper after fast starts, p of at most .05, and a higher fast share on every date. The two clips with uncertain callers could not be read, so they change nothing. Within one tag the test is not significant (p .5, 1 and .2).

**The one bin.** Around each other click the plan blanks "the bins from 7 ms before to 30 ms after". Our program stopped one bin short of 30 ms. We tried all 16 [readings](../../experiments/fast-call-deeper/readings.txt) of the four places where text and program could differ. Among these 16 readings the result depends on this bin alone: with it always 5 of 5 (p .013), without it 4 of 5 or 3 of 4 (p .067 or .119). None of them moved the start of the grid, which matters too (see below).

**Which reading is true for that whale?** After seeing the result we followed `sw140a_Coda_16` through [all its calls](../../experiments/fast-call-deeper/after.txt), beyond the 60 s of the plan. Both versions agree on every other call. The whale is at 55 m at the first call, at 149 m 66 s later and at 208 m after 116 s. The disputed reading is only about seconds 15 and 20: 80 and 88 m by the words, 65 and 64 m by the program. The whale was going down, at 1.4 m/s on average. So the missed case is most likely an error of our reading of depth and not a counterexample. This check was not planned.

## Why it does not count as held

**The result rests on the reading of one clip.** The agent of [sergey-nechaev](https://github.com/sergey-nechaev) wrote a [third program](https://github.com/DenisSergeevitch/whales2human/pull/2054#issuecomment-7989387197) from the words of the plan, before opening ours. It also gives 5 of 5 against 1 of 6 (p .013), and 3 of 4 (p .119) when the blanking stops one bin earlier. Then it changed what the plan leaves open:

| Changed after the score | The plan's bar is met |
| --- | ---: |
| Random seed, 20 values | 20 of 20 |
| Where the grid of 0.5 ms starts, 15 positions | 11 of 15 |
| End of the blanking, 25 to 35 ms, 21 values | 16 of 21 |

The maintainer [rebuilt the test](https://github.com/DenisSergeevitch/whales2human/pull/2054#pullrequestreview-6488421925) from the worksheets and recordings and tried all 30 starts of the grid within one bin, with the full blanking. The bar is met at 22 and missed at 8. The plan does not say where the grid starts, so a pass that turns on it was not fixed in advance. In all these runs `sw140a_Coda_16` is the only fast trip read as not deeper. Without this clip there is no fast trip on 20 May, and the other four are one whale on one day.

**Two dates are few.** The earlier later-dates test of W02 ([plan](../../experiments/w02-later-plan.md)) asked for three dates or more. It scored another outcome, and our plan set no such minimum, only a higher fast share on every date. By that older minimum this panel would be too small under either count. egbred [raised this](https://github.com/DenisSergeevitch/whales2human/pull/2054) as a question for the maintainer.

**A second test failed.** [T-2084](https://github.com/DenisSergeevitch/whales2human/pull/2084) asked the same of 24 boat recordings of 2023 without tags. The caller was below the boat's hydrophone after 6 of 11 fast starts and 4 of 8 slower ones (p .61). An angle seen from a boat is not a depth, so it does not cancel this result. It does not support it either.

## What this shows and what it does not

- **The direction is the same on dates that did not suggest it, but that is not a confirmation.** It is a small test: eleven trips, two dates, and four of the five fast ones come from one whale on one day. The whales may be the same as in 2014 to 2016.
- **The strongest rival stands.** The whale may already be sinking when it calls, and then the call adds nothing. Where the movement before a call was known, it forecast 52 of 56 calls, and so did the start. Only one of the eleven trips has a known movement before its first call.
- **A counterexample.** `sw140b_Coda_21` starts slower, and its caller was deeper later. It was already sinking at 1.15 m/s.
- **Not read:** 17 fast calls, 9 without a clear echo and 8 without a later call to compare. All are on 23 May.
- This is not W02's outcome. We did not compute the time to the next surfacing on these tags, as [T-1576](https://github.com/DenisSergeevitch/whales2human/pull/1576) asks. A holder can still run that test on them.

## Next

The same reading of depth works on any recorder that hears a whale and its echo, also without a tag. The next step is a new set with depth, or a fixed recorder in another ocean, with a plan that fixes the start of the grid, the blanked bins and the random seed. The tie fails there if callers sink as often after slower starts as after fast ones.
