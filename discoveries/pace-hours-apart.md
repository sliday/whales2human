# T-2666 · Sperm whales heard hours apart at one place of the Gulf of Mexico click at a similar pace

A hunting sperm whale clicks about twice a second. **In the Gulf of Mexico a train of clicks has a pace a little like that of another train heard there half an hour to three hours earlier, although the size of the whale reads differently:** +0.15 (0.08 to 0.21), where 1 is the same pace and 0 is that of strangers. After a day or more this is gone. It held in a planned test on fourteen recordings that nobody here had used, from November 2018 to June 2020. **It is weak, about half of it is the size of the whales, the last seven months do not show it, and some pairs may be one whale heard again.**

**Why it matters here.** The two trains come from different hours, so this shows no whale answering another. It does not rule it out either: the earlier whale may still have been near and clicking, unheard by us. A claim that one whale's clicks change another's pace has to beat this likeness.

Owner @abarsegov, with a Claude Code agent. Continues [the pace of the hour](pace-of-the-hour.md), where whales heard at once were alike by +0.52, but not on independent encounters. @ponikarovskii [pointed the project to these recorders](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7961862509) and [measured the first of them](../theories/current/gulf-codas.md). @antonakulov worked out how far they lie from our arrays. @siriusfreak [recounted the scores](https://github.com/DenisSergeevitch/whales2human/pull/2666#pullrequestreview-6497945342) from the plan with two programs of their own and found what this page now says about size.

![Left: whales heard half an hour to an hour and a half apart are alike by 0.17, twelve to twenty-four hours apart by 0.06, three to ten days apart not at all, nor are whales of the same hour at another place. Right: with the size of the whales taken out 0.08 is left, with all conditions out 0.06. From November 2019 on it is 0.01.](../experiments/deep-gulf/hours-apart.png)

## The planned test

[Plan](../experiments/deep-gulf/plan.md) public in c507ffd666, counts and power in ea401d848f, then one score three minutes later. GitHub keeps [the time of each push](https://github.com/abarsegov/whales2human/activity?ref=claude/deep-gulf-pace). The question came from one recorder in summer 2018. **Size** is read from the time between the pulses inside a click, which grows with the head. The plan calls two whales different if it differs by 0.15 ms or more.

| | Summer 2018 | **Fourteen new deployments** | |
| --- | --- | --- | --- |
| A. Whales of different size 0.5 to 3.1 hours apart at one place have a similar pace | +0.16 (0.00 to 0.38) | **+0.15 (0.08 to 0.21)**, 3,250 pairs in 193 weeks | **held** |
| B. They are more alike than whales of different size 1 to 3 days apart, by | +0.12 (-0.05 to 0.33) | **+0.12 (0.05 to 0.19)** | **held** |
| C. A remains without size, number of clicks around, noise, loudness and purity | +0.13 (0.06 to 0.28) | **+0.06 (0.01 to 0.10)** | **held** |
| D. Whales of the same hour 31 to 120 km apart are not alike, upper end below 0.10 | not possible | **+0.01 (-0.02 to 0.05)**, 6,110 pairs | **held** |

The program reads about 30 seconds of every hour and two minutes if a whale clicks. It found 12,173 clean trains of clicks. In 4,180 of them the size can be read.

**Corrected on 2026-12-24.** In the archive, the files of S9 from 2 April 2020 on [are recordings of S7 from summer 2018](../SOURCES.md#srhgom-gulf-rockhopper-recordings), stored again under new names. They are now left out. They had 295 of 12,468 trains and one pair in A, and no verdict changed ([first score](../experiments/deep-gulf/first-score.txt)).

## Are they different whales?

Asked by @siriusfreak, measured after the score ([output](../experiments/deep-gulf/repeat.txt)). **Not shown for every pair.**

- **One whale does not always read the same.** We followed lone whales for twenty minutes. In 38% of 55 later slices the spacing was more than 0.15 ms from the first. Some of these may be another whale that came in, so this is an upper limit. The two halves of one train, each on its own, differ that much in 34%.
- **With a sure spacing** (both halves show it within 0.05 ms) A is +0.13 (0.02 to 0.24), 631 pairs, and with size taken out +0.10 (0.02 to 0.19). B is no longer sure, +0.08 (-0.03 to 0.19).
- **With a clear spacing** (peak of 8 or more and twice the next) A is +0.24 (0.12 to 0.35) and B +0.20 (0.06 to 0.33), 510 pairs. In lone whales such a spacing stays within 0.15 ms in 32 of 39 slices.
- **Clear and nearly equal spacings are the most alike:** +0.46 (0.25 to 0.66) within 0.02 ms, 121 pairs, against +0.29 and +0.18 above 0.15 ms. That fits one whale, or one group, heard again. An earlier version of this page said that likeness does not fall as sizes move apart. That holds only for spacings of any quality.

So the likeness does not rest on one whale read twice, but part of it may.

## What it means

Asked after the score ([output](../experiments/deep-gulf/after.txt)):

- **Partly it is who hunts there.** Larger whales click more slowly, every 0.64 s against 0.50 s, and whales of one size tend to come in the same hours. With size taken out +0.08 (0.03 to 0.13) is left. The arrays of our earlier test could not measure size.
- **Partly it is not.** Trains whose spacings differ by a whole millisecond or more, mostly about 3 against 4.6 ms, are alike too: +0.15 (0.01 to 0.31), 613 pairs.
- **With everything taken out, hours and days no longer differ for sure:** B is +0.03 (-0.03 to 0.08). So what is left may belong to a day or two and not to the hour.
- **It is no clock.** Time of day explains 0.2% of the spread, and A stays at +0.14 without it.
- **It is local.** Weather, season or the moon would reach the other places too. By D they explain little of it.
- **As a forecast it is nearly useless.** The mean pace of the trains before takes 2.8% (-0.5 to 6.2) off the squared error, with one slope for all 2.1% (-1.0 to 4.9). There the usual pace of a deployment comes from all its trains, also later ones. From the trains before only it is 3.1% (-0.9 to 6.7).

**Where it fails.** From November 2019 to June 2020 A is **+0.01 (-0.08 to 0.12)** and B -0.09 (-0.21 to 0.02), 681 pairs in 47 weeks, against +0.17 (0.10 to 0.25) for A before. The difference is 0.17 (0.04 to 0.29). In size, pace and number of clicks these whales are like the others. We do not know why. Our array recordings of the same months had too few whales for a verdict. The deployments fall into three periods. With those as the units B is not sure either, its lower end is -0.105 by @siriusfreak's count.

**Summer 2018 at S1, S3 and S7.** Read last. By the plan it has no vote, because its weeks are those of the development recorder ([output](../experiments/deep-gulf/summer.txt)). It agrees on A, +0.35 (0.12 to 0.53), and B, +0.24 (0.05 to 0.43), 437 pairs in 28 weeks. With size taken out A is +0.11 (-0.04 to 0.23), not sure. **C and D depend on a choice that the plan left open:**

- C is +0.09 (-0.01 to 0.18) with the number of all clicks in the recording, as we scored it, and +0.12 (0.02 to 0.21) with those of the train itself.
- Whales of the same hour at other places are a little alike, +0.14 (0.01 to 0.28). If a pair counts for the week of its earlier train it is (-0.01 to 0.30). It comes from S1 and S3, +0.16 in 14 weeks. With S6 of the same summer added it is 0.00 (-0.05 to 0.07) ([output](../experiments/deep-gulf/elsewhere.txt)).

In the test neither choice changes a verdict.

## Tried to break it

- **Blends of several whales.** One hydrophone cannot part whales in a crowd, and a blend has a wrong pace. This hides the likeness and does not make it: among trains with little else around it is +0.29 (0.18 to 0.41), with size taken out +0.21 (0.13 to 0.30).
- **Dolphins.** Chance rhythms in their clicks [spoiled some tracks](pace-of-the-hour.md#tried-to-break-it) of the arrays. Here a train must be even to 4.5% from the start. Within 3% A is +0.21 (0.11 to 0.31).
- **Machines.** Sounders and pingers tick as evenly as a clock and would be alike for hours. One of 12,173 trains is that even. Without the 29 most even ones A is +0.14 and B +0.11.
- **One week or place.** Any week left out changes nothing: A +0.13 to +0.16, B +0.11 to +0.14, lower ends above 0. Any station left out: A +0.11 to +0.19, B +0.10 to +0.17, lower ends above 0.
- **Odd paces.** Ranks in place of paces give +0.19 (0.12 to 0.26).
- **A second program** that shares no code gives A, B and D again. It is by the same agent. @siriusfreak and a second analyst rebuilt all four from the plan. All of these start from the table of trains.
- **The table against the sound.** [`rebuild.py`](../experiments/deep-gulf/rebuild.py) reads files drawn at random from the archive again and finds the same trains, 102 of 102 in 30 files ([output](../experiments/deep-gulf/rebuild.txt)). It uses our program, so it checks the table and not the method.

## Weak points

- "Different" rests on size alone, and [size is read with errors](#are-they-different-whales). Whales of one size are left out, though they may be different too.
- A group that stays for hours with a habit of its own would look the same. So would food or depth, which nobody measured.
- One hydrophone gives no direction. We do not know where the whales were.
- **It is four stations, not five.** S7 has 3 pairs, the others 349 to 1,150. S1, S3 and S9 were moved by 45 to 53 km after the first half year, so these four stand for [seven positions](../experiments/deep-gulf/positions.csv).
- The sizes of females overlap, and one channel mixes neighbours, as @rskvazh warned in #1062 for this very recorder. Both make the test blunter.

**What would refute it:** two more years at these places with a likeness as low as in the last seven months, or whales told apart by tag that are no more alike within three hours than after three days.

[Commands](../experiments/README.md#hours-apart) · Outputs: [counts](../experiments/deep-gulf/count.txt), [power](../experiments/deep-gulf/power.txt), [test](../experiments/deep-gulf/test.txt), [checks](../experiments/deep-gulf/after.txt), [summer 2018](../experiments/deep-gulf/summer.txt), [size](../experiments/deep-gulf/repeat.txt), [second program](../experiments/deep-gulf/recount.txt) · [Source](../SOURCES.md#srhgom-gulf-rockhopper-recordings)
