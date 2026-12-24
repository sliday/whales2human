# Plan: would the next-click test notice animals that time their calls on each other?

@solucas1 with Claude Code · 24 December 2026 · control of [T-429](../../theories/failed/next-click.md) by @lazarevtill · design Claude Fable 5.2, code Claude Opus 5.6 ·
**committed before any score at a true clock was computed, on frogs or on whales with the new chance**

## Question

T-429 asked if a foraging sperm whale shifts its next click to fit another whale's clicks. It said no, and more than 20 pages here link to it.
Its power rests on a shift planted in every gap of every listener. It was never run on animals known to answer each other. Two questions:

1. Does it notice animals that are known to time single calls on each other, and stay quiet when nobody answers?
2. If its chance comparison is at fault, does its answer about whales change?

**Closest results.** [T-1419](../../theories/current/human-control.md), [#2469](https://github.com/DenisSergeevitch/whales2human/pull/2469), [#2499](https://github.com/DenisSergeevitch/whales2human/pull/2499),
[#2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) ran other tests on people. [#2627](https://github.com/DenisSergeevitch/whales2human/pull/2627) by @NikitaZhidkov uses the same frogs for start times of calls, not for this test.
**Shared encounters.** The eight whale dates of T-429, all spent. The whale part is a recount of known data under another chance, so it is **exploratory** whatever it shows.
**What tells the explanations apart.** If T-429 is sound, it says yes for frogs, and stays quiet for the same frogs when each bout of the partner is swapped for another of its bouts.

## Data

- **Frogs.** Ota, Aihara and Aoyagi 2020, [doi:10.1098/rsos.191693](https://doi.org/10.1098/rsos.191693), CC BY 4.0, supplements 2 to 5 in [PMC7137965](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7137965/), [checksums](inputs.sha256).
  Start times of 46,078 calls of male Japanese tree frogs, three at a time in cages 0.5 m apart in one row, one night per file, four nights. The authors chose these of 44 trials because all frogs called much. They call between each other's calls.
  Frog 1 to 3 is a place in the row, not an animal known from night to night. Three repeated time stamps are dropped.
- **Whales.** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), `clall.txt`, SHA-256 `26606776…`, with the clocks of [next_click.py](../next_click.py). Main set: `known`, only stretches with a measured clock (11 pairs, 22 directions, 8 dates). Second: all 13 pairs as frozen.

## Mapping

A call is a click. All frog times are multiplied by one number so that the median frog has a median gap of 0.5 s like the whales (gaps under 1 s, factor about 1.656). Three pairs a night, both directions: 24 directions, 4 nights.
Only **timing** (does the next gap depend on the place in the partner's rhythm) and **position** (do the listener's calls gather at one place in it) are scored. Frogs call in bouts of about 22 s, so the measures of pace and pauses are mostly empty.
[next_click.py](../next_click.py) is imported and not edited: its filters, delays of −2 to 4 s, the minutes left out around shared clicks, minute centring and averaging all stay.

**The frozen rule:** *p* ≤ .01 at the true clock, and *p* ≤ .05 with any one date left out. The score is the mean over directions in a date, then over dates, in standard deviations of chance.

## Two kinds of chance

**Wrong clocks (T-429).** The partner's clock is off by 120 to 1,190 s either way, 216 clocks, the same error for both directions of a pair.

**Two levels (new).** Each clock, true or wrong, gets its own 100 *worlds*. In a world the partner's clicking is cut into stretches, and the span of each stretch is filled with other stretches of
**the same animal**, from their first click, one after another 1 s apart, cut where the span ends. The stretch is drawn from those that last to the end of the span, if there are any, else from all candidates.
Candidates are the three stretches before and the three after in frogs, and all others in whales, which have only 3 to 29 dives a tag. The first click of a filled-in stretch is not used as a partner click.
Moments left out for shared clicks stay left out.
The value of each direction is then given in standard deviations of the worlds **at that clock**. The second direction of a pair gets the opposite error, so both see one wrong alignment.
The true clock is ranked among the 216 wrong ones, *p* = (1 + clocks at least as high) / 217. An empty date means no. Empty clocks are left out of the ranking and counted.
A stretch is a run with gaps up to 2.5 s and at least 20 calls for frogs, up to 60 s and at least 100 clicks for whales. Clicks outside stretches are dropped here, at the true clock too.

**Small errors.** Clocks wrong by 10, 15, 20, 30, 45 and 60 s either way keep the shared bout and the shared pace and lose the single call. In whales with a very even rhythm some of a link may outlast 10 s.
*Position* must also lie above all 12 of them, because two animals that keep a like pace in the same minute gather at one position without an answer.

**How the plan came to this. All of it was seen on partners without a link, before any score at a true clock:**

- In 200 frog worlds where nobody answers, the wrong clocks said yes for *position* in **100%** and for timing in 0%, where the score was pushed down to −1.24 on average. With the silences of a trio shortened to 3 s it was 38% and 0%, −0.47.
  Bouts coincide at the true clock and not at wrong ones, about 48,000 against 7,000 calls that can be scored (37,000 with silences shortened). Sums of neighbouring calls grow with a common stretch.
- **In whales the same difference exists and is smaller:** 267,858 clicks can be scored at the true clock and 235,569 on average at wrong ones.
- A second design ranked the true clock among 2,000 worlds. A second agent, Claude Fable 5.2, found before the score that this is unfair too: with the real partner at wrong clocks, position came out too high, by +0.43 in frogs 2 to 5 minutes off and by +0.88 in whales, because pace is shared
  and because a world varies less than a real pair. So worlds only set the scale now, and wrong clocks give the rank.

## Steps

1. **Gate.** Own code, seconds as published. Each call between two calls of the other frog less than 1 s apart has a position from 0 to 1. R is the length of the mean direction, at least 200 calls. The mean R of a night must lie above all 216 wrong clocks on 3 of 4 nights. Otherwise the try is void.
2. **The test as it was**, `next_click.py` with wrong clocks, on frogs with silences as they are and with silences of the whole trio shortened to 3 s.
3. **False alarms.** How often each rule says yes when nobody answers: in 2,000 worlds at the true clock (wrong clocks only, since worlds cannot test worlds), and at the 12 small errors. For frogs and whales.
4. **Two levels on frogs.** Silences shortened **decides**, because there the overlap is nearest to that of whales. As they are is reported.
5. **Dose.** (a) *m* of 12 pairs coupled, the others taken from wrong clocks, 10,000 draws each. (b) Each bout of the partner real with probability 2, 5, 10, 25 or 50%, 2,000 worlds each.
6. **Plants.** The shift of T-429 planted in every gap, with a partner from a world, at the true clock: 3, 10, 20 and 40 ms in frogs, 1, 2, 3 and 5 ms in whales, 200 worlds each.
7. **Whales with two levels.** The 11 pairs with measured clocks decide, all 13 are reported.
8. **Other settings on frogs, without a vote:** time factor 1.4 and 2, only the true delay, neighbours apart from the ends of the row, clock wrong by 0.5 to 11 s, calls of two frogs within 1 ms.

Seeds are in the program. Shares from 2,000 worlds have an error of at most 1.1 points (one standard error), from 200 at most 3.5.

## Verdicts, fixed now

Judged for timing and position and for each chance on its own. A chance is **usable** for a measure if it says yes in at most 3% of worlds where nobody answers (wrong clocks) and at none or one of the 12 small errors (both).

| | Condition | Meaning |
| --- | --- | --- |
| **Sees** | gate passed, usable, frogs pass | The measure can notice real timing between callers. The dose says how much of it |
| **Blind** | gate passed, usable, frogs fail | Its "no" about whales loses support |
| **Not to be trusted** | not usable | A yes from it means nothing |
| **No verdict** | neither chance usable | The result of T-429 for that measure is neither supported nor weakened |

**Dose:** the smallest share that is noticed in 80% of draws is reported. It decides nothing.
**Whales.** Only **timing** gets a verdict. If it fails with two levels too, T-429 stands on better ground. If it passes, that is *exploratory* and no claim of a response: it needs new dates.
*Position* is reported without a verdict, since T-429 already found that these whales share pace at the same moment (*p* .005, tied to one date).

**We expect:** the gate passes on four nights. Timing sees frogs under both chances. Position cannot be trusted with wrong clocks and sees frogs with two levels. In whales the wrong clocks say yes for position in 3 to 30% of worlds without an answer, and under 1% for timing. Timing still fails in whales.

## Limits known now

Frogs half a metre apart in a laboratory answer nearly every call, on nights chosen for much calling. This shows what the test can do in a good case. The number of calls that can be scored is a fifth of the whale number, with four nights against eight dates.
A pass means coordination and does not say who adjusts. Frogs are not whales.

## Notes added after the plan

- **24 December, after the gate had been run once.** The first run printed "failed", because at some wrong clocks no direction of a night has 200 calls, and the highest value of that night came out as "not a number".
  Such clocks have no R and are now left out and counted. The rule is the same. In that first run each of the 24 directions already lay above all its own wrong clocks.
- **24 December, after the frog score and the whale score.** Added `part`: the planted shift in whales only in some of the partner's dives (5 ms in 25 and 50%, 10 ms in 10 and 25%, 20 and 40 ms in 5 and 10%), 200 worlds each, with the original rule. It answers how rare an answer could be and still be seen. No vote.
- **24 December, after all main scores.** With the silences as they are, some wrong clocks leave a direction with too few calls, so that its worlds had no spread and gave endless scores. Two levels then said "no" (timing score 11.30, *p* .0500; position 34.74, *p* .0721).
  A cell now counts as empty if fewer than 90 of its 100 worlds have a value or their spread is zero. That set does not decide. In the two sets that decide no cell was empty.
- **After the owner's review.** Added `near`, which repeats the 12 small errors with one error for both directions of a pair, as in T-429, and a second order of taking out close calls in `more`. No vote.
- Step 8 did not say which chance it uses. It uses the wrong clocks of T-429, which take seconds.
