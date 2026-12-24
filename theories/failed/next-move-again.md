# T-1593 · A coda and staying at the surface, on nine other tags: not repeated, and these tags could not tell

**The planned test did not repeat [T-1577](../current/next-move.md).** On nine tags that did not suggest it, a coda in the last minute added nothing to the forecast that a whale stays at the surface (+.0002 bits per departure, p = .196).
**This is no evidence against it either.** The nine whales had a listed coda in only 6 of 48 rests. The forecast expected 0.2 departures right after a coda. None came. Even a true effect as strong as before would have passed this test in about 1% of tries.
**We promised more than the data could give.** The plan named a power of 54%, measured on the old tags as stand-ins. The new tags hold a fifth of the moments after a coda (88 against 397).

**Corrected after review.** The frozen weights carried an error from T-1577: an 11 s recording gap on one old tag was read as a surfacing. @yesetsissenov [found it](https://github.com/DenisSergeevitch/whales2human/pull/1593#issuecomment-7963055361). With weights fitted again the result is +.0046 bits, p = .23, still not repeated.

@Danikanik · [#1593](https://github.com/DenisSergeevitch/whales2human/pull/1593). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan and frozen weights, public before the download](../../experiments/next-move-again/plan.md)
· [output](../../experiments/next-move-again/output.txt) · [replay](../../experiments/README.md#next-move-again)

## The test

Every ten seconds of a rest between two dives below 200 m: will the whale now leave? The forecast knows the whale's own dives, rests, depth and speed, and how long its tag was just under water. All weights were frozen on the Gulf of California and on twelve older Dominica tags. Then one cue is added, a coda listed on the whale's own tag in the last minute, with its frozen weight (chance to leave x0.18). Chance: the codas of a date slide against the depth record.

Depth is S06 (Jacobs et al., CC BY 4.0), codas are S19A (link only). Ten tags were planned. **115b has no dive below 200 m** and was left out after the first run stopped on it, before any score. The change is in the plan as an amendment.

| Cue | Moments with the cue | Departures then | Expected | Gain, bits | p | |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Any coda in the last minute** | 88 of 4,110 | 0 | 0.2 | +.0002 | .196 | **not repeated** |
| Another whale's, the wearer silent for five minutes | 2 of 3,834 | 0 | – | −.003 | .46 | no decision |

41 departures, seven dates.

**What is scored, which the plan does not say.** Only the moments from 1 to 40 minutes into a rest. Seven of the 48 rests are longer, and their departures are not scored. Whole rests would hold 7,174 moments, 175 of them right after a coda. @YevgeniyMovsesov [noticed this](https://github.com/DenisSergeevitch/whales2human/pull/1593#pullrequestreview-6466607393) in a recount from the plan text.

**With the corrected weights,** chosen after the score: any coda x0.28 instead of x0.18, +.0046 bits, p = .23. Another whale's x0.53 instead of x0.45, −.0018 bits, p = .47. No verdict changes. The other checks below use the frozen weights and were not run again. The planned scorer draws its slides in an order that Python changes from run to run, so its p-value moves a little (.196 as published, .20 to .21 in four more runs). The correction script does not have this fault.

## Why these tags cannot answer

| | Twelve old tags | Nine new tags |
| --- | ---: | ---: |
| Rests scored | 65 | 48 |
| Rests with a coda as cue | 17 | 6 |
| Moments right after a coda | 397 | 88 |
| Departures expected there | 6.3 | 0.2 |

**The codas sit in a few rests.** Three rests, two of 085a and one of 100b, hold 291 of the 353 codas. Of the 88 scored moments 83 come from one rest each of 085a, 106b and 100b. So this is a test on about three whales.
On the new tags the few codas also fall at moments when the whale's own forecast already expects it to stay. So the cue has nothing left to say.

## Checks

- **Any one date left out:** p from .085 to .37, never repeated.
- **Windows of 30 s, two and five minutes:** p = .22, .18 and .12. No departure within five minutes after a coda, 0.7 expected.
- **Without the terms for the whale's posture:** p = .15. **Own codas** p = .20, **other whales'** p = .20.
- **Power with the new codas in place,** departures redrawn: 0 to 1% at every strength from none to x0.1. The test almost never says yes here, true or not.
- **Separate program without a model:** 48 rests, 7 with codas. A coda in the last minute before leaving in 0 of 7, 1.0 by chance (p = .31). In the last two minutes 0 of 7, 1.5 by chance (p = .17).

Every count points the same way as before, and none of them is beyond luck.

## What this changes

- T-1577 stays an unrepeated result on six reused dates. It is neither stronger nor weaker.
- **Its listener question needs other data.** Another whale called while the wearer was silent in 2 of 3,834 moments here.
- **At least three departures must be expected after a coda** before seeing none is rarer than 5%. At the rate of rests of the same date and age it was 0.6 here (0.7 in the review), so luck alone gives none about half the time.
- For any plan on codas at the surface: count the moments with the cue before promising power. The coda table alone would have warned us.

## Limits

All seven dates are in the project's register as development or spent. T-1442 had counted codas around estimated departures on some of these tags, so this was no blind test. The table lists what annotators found, and a tag at the surface hears little ([#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)). Both programs were written by the same agent.

## What would settle it

Recordings with many codas at the surface and depth for the same whale, at least a few hundred ten-second moments after a coda. Use the [corrected weights](../../experiments/next-move-again/frozen-held.json) there, not the [first ones](../../experiments/next-move-again/frozen.json), which are kept as the record of this test.
