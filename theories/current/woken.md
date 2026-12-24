# T-1493 · Does a silent listener swim harder after a call breaks the silence?

**Undecided.** When another whale called after 10 s of silence and the listener did not call itself, its effort rose by 6 rank points against quiet moments (−3 to +16, p = .20), above zero on 4 of 10 dates. When the listener did reply, its effort nearly doubled, on 8 of 8 dates. That second rise includes the listener's own calling, so it is not evidence of a reaction.

2026-12-22 · exploratory · @boris-timofeenko · [#1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) · [Plan](../../experiments/woken/plan.md) frozen in [403eb2c](https://github.com/boris-timofeenko/whales2human/commit/403eb2cba20d0e1876a50ba99b71a1dae86ae2dc) before the calls with a silent listener were scored · [Output](../../experiments/woken/results/)

## Why this question

A call after a silence is the clearest cue a listener can get: nothing else was said just before. In [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) the effort of the tagged whale stood above quiet moments for about 45 s after such calls, and not in the 9 s before. We had seen that before this plan. The listener often replied, so we asked for the cases in which it kept silent.

*Effort* is the change of body acceleration over 0.2 s. The score compares 1 to 33 s after the call with the 16 s before it, and ranks this change among quiet moments of the same tag within 5 minutes, at a like depth and after a like silence. The tag had to be at 2 m or deeper all the time, since [a tag at the surface misses calls](https://github.com/DenisSergeevitch/whales2human/pull/1487).

## Result

| Starts by another whale | Starts | Rank against quiet moments | Effort | Dates above zero |
| --- | ---: | --- | ---: | ---: |
| **Listener silent, planned test** | 34 | +6.3 (−3.3 to +15.9), p = .20 | × 1.25 | 4 of 10 |
| Listener silent, without sw061b | 24 | +10.6, one-sided p = .035 | | |
| Listener replies | 25 | +29.3 (+18.0 to +40.5), p = .0001 | × 2.10 | 8 of 8 |

The plan called for p < .05 and two thirds of the dates. Neither was reached. To rule a rise out, the interval had to exclude half of the 29 points seen with a reply. It reaches 15.9, so that was not reached either.

**Corrected after [review](https://github.com/DenisSergeevitch/whales2human/pull/1493).** The plan asks for 10 s without any listed coda. The first run looked only at codas that had ended, so a start inside a coda still in progress got through. That was 2 of 36 silent starts, 7 of 32 with a reply, and some quiet moments. The rule is now applied to both. The first run gave +6.3 with p = .19 and +27.0 ([superseded output](../../experiments/woken/results/first/)). The verdict is the same.

A second program with plain ratios and dates as units gives × 1.27 on 10 dates, 6 above one, p = .39. It scores 28 starts and not 34. It takes a quiet moment every 5 s and not every second, needs only 5 of them, and asks for each window by itself to be under water.

**Sensitivity, corrected.** We write a rise into quiet moments that meet every condition of a real start, 29 places in all.

| Rise of effort after every call | Average rank | Found |
| --- | ---: | ---: |
| 10% | +2 | 8% of tries |
| 20% | +7 | 20% |
| 40% | +13 | 74% |

**So this test could only have seen a large rise.** Our interval reaches +15.9 and holds even one of 40%. The first version said that 10% was found in 83 to 90% of tries and that 20% lay outside the interval. That was wrong. It compared a planted moment with a set that held the moment itself and the seconds next to it, which are nearly the same, so a small rise jumped over all of them. @yesetsissenov [found this](https://github.com/DenisSergeevitch/whales2human/pull/1493).

## A lead: movement before the whale's own call

Looked at after the score. Effort by second, against the time 60 to 20 s before the call, mean of dates:

| Second | −12 | −9 | −6 | −5 | −4 | −3 | −2 | −1 | 0 | +2 | +5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The wearer breaks a silence, 96 calls, 11 dates | .60 | .64 | .72 | .69 | .77 | .72 | .81 | .91 | 1.26 | .95 | 1.05 |
| The wearer joins another whale, 74 calls, 7 dates | .65 | .66 | .66 | .78 | .78 | .80 | .87 | .87 | 1.42 | .88 | 1.20 |
| Another whale breaks a silence, 124 calls, 8 dates | .69 | .64 | .67 | .72 | .68 | .71 | .65 | .82 | 1.02 | .80 | .88 |

Effort climbs over the last five or six seconds before a whale's own call. If this is real, movement tells that a whale is about to speak. **There are plain reasons to doubt it.** The peak at second 0 looks like the sound of the clicks shaking the sensor, and clicks that are not in the table could shake it earlier. [T-1341](../failed/own-start.md) tried to forecast a wearer's call from its last second of movement and failed.

## The lead tested with slow movement

We froze [a second plan](../../experiments/before-speaking/plan.md) in [2b768f3](https://github.com/boris-timofeenko/whales2human/commit/2b768f306300dd3b8bb06a49d88cdb454c376053) before looking. Acceleration was averaged over 1 s, which damps anything as fast as clicks. The score compares 6 to 1 s before a call with 30 to 10 s before it, for 57 calls of the wearer with none of its own in the 32 s before.

| Before the wearer's own call | Rank against quiet moments | Dates above zero | Second program |
| --- | --- | ---: | --- |
| Tilt of the body | +2.5 (−4.9 to +10.0), p = .50 | 7 of 13 | × 1.38, p = .19 |
| Slow push | +4.9 (−2.5 to +12.4), p = .20 | 8 of 13 | × 1.86, p = .038 |

*Corrected on 2026-12-23 ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)):* two of the 57 calls, and five of the calls of others, come after the tag of sw14_106a came off at 30,625 s (T-298). Without them tilt is +3.4 (−4.3 to +11.1), p = .38, and slow push +6.2 (−1.3 to +13.7), p = .11. The answer stays the same. With all sixteen tags that came off at depth [cut where they came off](../../experiments/tag-off/README.md), quiet moments included, it is +3.4, p = .38, and +6.4, p = .099. The silent listener gives +8.0 on 33 starts, p = .11.

**The climb is not seen in slow movement.** The limit was p < .025 and two thirds of the dates. The second program leans the same way for the slow push but misses that limit too. Before 586 calls of other whales there is nothing either (p = .49 and .23). Fast shaking by clicks or short jerks stay the simplest reading of the table above. The test finds a roll of 20 degrees before every call in 74% of tries and one of 40 degrees in all, by tilt (48 places, planted anew after the correction above, 60% before). Slow push does not see rolls at all. So small slow movements are not excluded.

## What to test next

1. The sound of one tag in the seconds before a call, to see whether unlisted clicks fill them.
2. A tag on the caller too, to see whether both whales start to move together.

## Limits

These dates have served many tests. sw061b holds 10 of the 34 starts. Three calls are counted from two tags, two on sw090a/b and one on sw091a/b. Silences are those of the table. @yesetsissenov counts only 10 of 34 starts whose 10 s before lie wholly inside an annotated stretch. For 8 starts a second tag was active nearby, and one of those silences holds a call listed there. Which whale called, and how far away, is unknown.
