# Plan: after a fast start the caller is deeper a little later, on two dates nobody has scored

> **Result, added after scoring: inconclusive.** By these words the threshold is met: 5 of 5 fast trips deeper, 1 of 6 slower ones, p .013. The frozen program blanks up to, but not including, the bin 30 ms after a click (step 2). It gives 4 of 5 against 1 of 6, p .067, and misses. The text does not say where the grid of 0.5 ms starts, and that also moves one fast trip: the threshold is met at 22 of 30 starts and missed at 8. So the test does not count as held. See the [result page](../../theories/current/fast-call-deeper.md). The text below is unchanged.

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Written and pushed before any depth was read for a labelled clip of May 2018. The programs were written by Claude Code (Opus 5.6), which also chose the question and the rules.

## Question

[W02](../../discoveries/dive.md) says that a call whose first five clicks take less than half a second comes from a whale that will stay down long. [T-1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) shows why: such calls are made on the way down. Both rest on the tags of 2014 to 2016, and the later dates of W02 had already been scored. New calls of a known caller with its depth were missing.

The May 2018 clips ([S04](../../SOURCES.md#s04-may-recordings)) are sound from tags, with the calls of the wearer marked, on two other dates. They come without depth. **But the sound holds the depth.** Every click of the wearer returns from the surface of the sea after a delay, and the delay is twice the depth divided by the speed of sound: 1.3 ms for each metre. So we can ask:

**When the first five clicks of a call take less than 0.5 s, is the caller deeper at its last call 10 to 60 s later, and is it not when they take longer?** This is about the caller only. No listener is involved.

**Expected.** Fast start: deeper. Slower start: not deeper. On the old tags, first call of each exchange, that was 32 of 32 against 5 of 37.

**Strongest rival.** The whale is already on its way down when it calls, and the call adds nothing. On the old tags the movement in the 20 s before the call forecasts 68 of 69, the start 64 of 69. We expect the same here. This test cannot rule the rival out, and passing it would not show that the call tells more than the movement. It asks whether the tie between call and caller exists on recordings that did not suggest it.

**Closest results.** W02 and T-1947 (same tie, dates of 2014 to 2016), [F04](../../theories/failed/dive-state.md) (type of call and dive state, missed its threshold), [T-1572](../../theories/current/caller-depth.md) (depth class from one call). None used the depth of a caller in S04 calls. [T-1712](../../theories/current/course-error.md) used click times and depths of the tags sw18_140a and sw18_140b on 20 May for another question.

## Data

| Part | Recordings | Use |
| --- | --- | --- |
| Rule | Calls of 22 tags, 2014 to 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment)), with pressure ([S06](../../SOURCES.md#s06-depth-and-posture)) | Seen. The question, the 15 m, the 0.5 m/s and the 10 to 60 s were set here. [develop.py](develop.py) |
| Reading of depth | Tag sw15_061b, 2 March 2015: sound ([S07](../../SOURCES.md#s07-wham-clips), clips 1204 to 1422) and pressure (S06) | Seen. The tracker was built here. [rehearse.py](rehearse.py) |
| Reading of depth | Eight clips of S04 without caller labels: `sw140b_Coda_7`, `8`, `28`, `30`, `31`, `33`, `36`, `38` | Seen, with their echoes. Not in the test. |
| **Test** | The other 22 clips of S04: `sw140a` 2, 3, 15, 16 and `sw140b` 11 to 14, 19, 21, 25 to 27 (20 May 2018), `sw143a` 1 to 9 (23 May 2018) | Worksheets and sound as in the manifests [inputs](../inputs.sha256), [sensor-shape](../sensor-shape.sha256) and [may-audio](../may-audio.sha256) |

**What we already know of the test clips:** the marked times, sizes and roles, so also which clips hold fast calls (`sw140a` 16, `sw143a` 1, 3, 4, 5, 6) and that 10 s of later calls exist in all six. We ran a detector for loud clicks between the calls and tried to place the clips on the clocks of the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) click tables. That failed for all of them, and we printed no depth. No echo of any of these clips was looked at or computed.

**What we do not have.** Two dates, three tags, and five of the six clips with fast calls come from one whale on one day. The clips are short pieces that others chose. The whales may be the same animals as in 2014 to 2016, so new here are the dates and dives, not the population.

**Not used for the main count:** `sw140b_Coda_27` and `sw143a_Coda_8`, whose callers are [in doubt](https://github.com/DenisSergeevitch/whales2human/pull/33). They are counted in a second line.

## Rules

Programs: [echo_depth.py](echo_depth.py) (steps 2 to 5), [score.py](score.py) (steps 1, 6 and 7).

**1. Calls.** Rows of the first sheet with `Focal` = 1, at least three marked times, and the last mark at least 0.4 s before the end of the clip. The call starts at its first mark. A call can be judged if it has at least five marks. **Fast** means that the fifth mark comes less than 0.5 s after the first, **slower** is all else.

**2. Echo row of a call.** The sound is filtered forwards and backwards with a Butterworth filter of order 4, 5 to 14 kHz. Its strength is the base-10 logarithm of the root mean square in bins of 0.5 ms (plus 1e-7). Each mark is moved to the strongest bin within 12 ms. For each click we take the strength in the 800 bins (400 ms) from there. Around every other marked click of any whale that comes 30 to 400 ms after it, the bins from 7 ms before to 30 ms after are blanked. The row is the median over the clicks of the call, minus the median of its bins from 200 to 400 ms, limited to −1 to 2, with 0 where all is blank. **Contrast** at a bin is the mean of this bin and the next two, minus the median of the 15 bins from 10 to 3 ms before it. It is high where an echo sets in.

**3. Path.** Through the rows of successive calls we look for the one path of delays between 20 and 390 ms with the highest mean contrast (dynamic programming). Between two calls the depth may change by at most 2.5 m/s, with at least 0.5 s counted as the time between, plus one bin. Depth is 0.77 m for each millisecond (1,540 m/s).

**4. Is it an echo?** For the call to be judged we use all calls of the wearer from 30 s before to 60 s after its start. There must be at least four, and one of them must start 10 to 60 s after it. The mean contrast on the path must be at least 0.7. It must also exceed the best path of 100 copies in which each row was turned round by a random delay within 20 to 390 ms (numpy `default_rng(1)`). If not, the call has **no echo** and no depth. This is what happens near the surface: the echo then falls into the click itself.

**5. Outcome.** The depth at the call must be at least 15 m, otherwise it is **shallow**. The change from this call to the last call within 60 s, divided by the time between, decides: **deeper** if at least 0.5 m/s, otherwise **not deeper**.

**6. One case per clip, one per trip.** As in W02 the first call that can be read speaks for its clip. Its start is the forecast. Clips that may show the same event are counted once. Going through the clips of a tag by number: a clip joins the last readable clip of its tag if both have the same start and the same outcome and, for *deeper*, its first depth is not more than 20 m above the last depth read there (it may be the same descent), or for *not deeper*, their numbers are neighbours. `sw140a` 15 with `sw140b` 19, and `sw140a` 16 with `sw140b` 21, are one event on two tags and also count once if start and outcome agree. What is left are **trips**.

**7. Decision.** Trips with a fast start against trips with a slower start.

- **Held** if at least 80% of the fast trips are deeper, the one-sided Fisher p is at most .05, and the fast share is above the slower share on every date that has both.
- **Not testable** if so few trips can be read that even a perfect split would not reach p = .05.
- **Failed** otherwise.

If it holds but all fast trips that can be read come from one date, we say so in the first line and leave the progress bar to the maintainer.

**Also reported, whatever comes out:** the counts by clip and by call; each date alone; the test with the two uncertain clips; every fast call that could not be read and why; the forecast from the movement before the call (sinking by 0.5 m/s or more from the first call of the window, if that came at least 10 s earlier); and Fisher's test within each tag, since a difference between tags alone could make a pooled p.

**Second program.** Another agent writes the whole calculation from this text, without seeing ours. Differences are listed.

## Does the reading work?

On sw15_061b the pressure is known ([rehearse.py](rehearse.py)):

| By pressure | By echo | Fast | Slower |
| --- | --- | ---: | ---: |
| Deeper | Deeper | 26 | 0 |
| Not deeper | Not deeper | 0 | 20 |
| Not deeper | No echo | 0 | 1 |
| Above 15 m | No echo | 14 | 34 |

No reading was wrong. The echo depth differs from the pressure by −6.9 to +1.8 m, median −2.1 m. These are the calls on which the tracker was built, so expect a little worse. In the S04 clip `sw140b_Coda_8`, the only one that could be placed on the clock of its tag, the echo runs from 161 to 229 m and the pressure from 163 to 229 m.

## Chances

If the shares are as on the old tags (all fast ones deeper, 5 of 37 slower ones), the test holds with probability .81 when 4 fast trips and 6 slower ones can be read, .48 with 3 and 5, and at most .60 with 2 fast ones. So a failure on few trips would say little against the tie, and we will not call it a refutation.
