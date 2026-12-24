# T-1437 · Do whales told apart by direction start codas together off Hawaii?

@ponikarovskii with Claude Code (Claude Opus 5.6) · 22 December 2026 · four encounters not used for this question before, plan public before scoring · Parents: [T-737](wearer-join.md), [T-1090](../failed/distant-groups.md), [T-1171](side-by-side.md) · [Plan](../../experiments/near-join-plan.md) · [Replay](../../experiments/README.md#near-join)

**Undetermined.** Twenty close starts were counted, about what chance gives, and the interval still reaches into the range seen on the tags. The plan counts the forecast only if joining is found, so the forecast has no verdict. In a look after the score, joining is weaker here than on the tags.

On tags off Dominica, a whale starts a coda 3.6 times as often 0.15–1 s after another whale's coda as 1–3 s after it. Every such result reuses the same recordings, where loudness and an annotator decide who called. Here a towed array in another ocean gives each call a direction, and **direction alone** says who called. Four encounters in 2017 hold 1,052 calls of three or more clicks, 1,046 after echoes are dropped.

## Result

| Frozen question | Tags | Hawaii, four encounters | Reading |
| --- | ---: | ---: | --- |
| Starts 0.15–1 s after another caller, relative to 1–3 s | 3.58 (1.88 to 6.83) | **1.19 (0.63 to 2.25)**, 20 and 40 pairs | **Undetermined** |
| Gain of the forecast from the other's call, per start | fitted here | **−0.018 (−0.033 to −0.004)**, 706 starts | **Not counted**, since question 1 did not succeed |

The plan says "Question 2 counts only if question 1 succeeds". So the second row describes these four encounters and decides nothing. The scorer still prints its reading of that row, `FAILS`.

Groups kilometres apart on 19 July, almost all too far to react that fast, give 1.05 (0.81 to 1.35). The near callers are not distinguishable from them (quotient 1.14, 0.57 to 2.27).

- **By encounter the ratio is 0.72, 6.12, 0.63 and 2.04.** The 6.12 on 31 July rests on 6 and 2 pairs. Without that day the ratio is 0.89. Three of the six come from two directions 2 ms apart within 18 seconds, a stretch where the echo rule had already dropped calls. That may be one whale heard twice. @abarsegov [checked them on the original minute](https://github.com/abarsegov/whales2human/blob/76619d04899541e64486100ff30528c6b7fecca6/experiments/july-joins.md): the timing supports a delayed second path there, but none of the three is a full copy. Without them the ratio is 1.02 (0.54 to 1.92), and without every pair that touches their calls 1.04 (0.55 to 1.98).
- **Longer calls do not help.** Between calls of four or more clicks there are 3 joins and 18 waits (0.45, 0.06 to 3.31).
- **The forecast is negative on all four days, and two carry the loss:** −0.034, −0.002, −0.037 and −0.006 per start. With encounters as units @yesetsissenov gets a mean of −0.020 ± 0.029. Most of the loss comes from the two weights for a call within the last 3 s: without them it is −0.005. It rests on few cases, since only 36 of the 706 starts had such a call before them. Refitted here, a call 0.15–1 s ago changes the chance of a start by a factor of 1.05. On the tags it was 2.73.
- **How much joining could hide.** In the frozen simulation 5% joiners gave a median ratio of 2.13 and 7% gave 2.59. Our upper limit, 2.25, lies between them.

## After the score

These looks were not planned and carry no reading.

**1. These callers do not share bouts either.** Pairs per second of lag between calls:

| Lag, s | 0.15–1 | 1–3 | 3–10 | 10–20 | 20–60 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hawaii, same direction (within 0.15 ms) | 3.5 | 30.5 | 68.7 | 34.6 | 14.8 |
| Hawaii, 0.3–1 ms apart | 2.4 | 5.5 | 11.3 | 17.8 | 14.4 |
| **Hawaii, other callers (1 ms or more)** | **23.5** | **20.0** | **20.1** | **20.9** | **23.5** |
| Dominica tags, wearer after another whale | 301.2 | 86.0 | 227.1 | 180.4 | 144.0 |

One caller repeats its call every few seconds. Another caller's calls fall at any lag. So these whales may not have been exchanging codas at all, and **this is a weak test of what whales do when they exchange them**.

**2. On the tags, the join is not a reply.** The lags from another whale's start to the wearer's are nearly symmetric about zero: 301 per second at 0.15–1 s after it, 331 before it. The peak is at zero. That is what [off-beat join](off-beat-join.md) found as well. "Starting together" describes it better than "answering".

**3. Chance alone gives as many joins.** The recount moved each caller's calls together by 10–30 s, 1,000 times. That leaves 19.3 joins on average (95% between 11 and 29). We saw 20.

**4. Weaker than on the tags.** The ratio here is 0.33 times theirs (0.13 to 0.82). Some of the tags' joins may be one coda split between two callers: without pairs that share a click within 1 ms their ratio is 2.98 (1.64 to 5.40).

## What this does not show

- **Whales side by side count as one caller.** 1 ms is about 2°, or 35 m at 1 km. A tight social group a few kilometres away is a single direction. If whales join mainly within such groups, this array cannot see it.
- **Distances are unknown,** and so is whether the callers heard each other.
- **Other clans live here,** and the whales were mostly foraging. A difference in habits, place or activity would look the same.
- **3-click calls** are 474 of the 1,052. Some may be stray sonar clicks. By adding each recording to itself, we expect 2 to 6% of calls to be chance.
- **The forecast could lose even if whales here joined as on the tags.** The plan said so in advance, and this is why its loss alone says little.

## What to do next

Do not test joining on foraging whales. Use a recording that (1) shows shared bouts between callers first, so that an exchange is known to be there, and (2) tells callers apart without loudness. Then ask whether starts gather at zero lag, or after a delay.

**Such a recording seems to exist, and most of it can only be had on request.** The lead is not ours: [#147](paired-data.md) listed it, and it heads a list in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) hung five hydrophones in step beside Dominican families in April and May 2018. Their [paper](https://doi.org/10.1242/jeb.246442) says all of it comes from whales "socializing in close contact with one another". It counts twelve coda bouts in the results and five in the methods. Five deployments were in step, and they gave 1,598 clicks of 444 codas, each with a position. The [archive](https://doi.org/10.17632/msvscjgtfp) holds deployment 1 and says the other four are available upon request. In deployment 1 whales mostly click for food ([T-1218](vertical-line.md) follows about five). Our [quick scan](../../experiments/array_scan.py) found one short group of clicks that repeats, always from one direction, and no exchange.

**It could be enough.** We drew bouts from the tags of S19A and scored them like Hawaii ([script](../../experiments/near_join_size.py)). For "none" we moved one caller by 10–30 s, which keeps the shared bout and loses the close timing. For "half" we did so in every second bout. Bouts on the tags are short, so five of them hold fewer codas than the paper's 444. With five deployments, the second row is the closer one.

| Drawn from the tags | Joining as on the tags is seen | About half of it is seen | With none, the tags' range is ruled out |
| --- | ---: | ---: | ---: |
| 12 bouts, about 350 codas | 97% | 50% | 59% |
| 5 bouts, about 180 codas | 69% | 26% | 40% |

This assumes every caller is told apart. A vertical array gives range and depth but no compass direction, so two whales at the same range and depth look like one. With five bouts, a miss would settle little. Bouts of one day may be alike, so the true need is likely higher, as [T-1331](../../experiments/listener-days/README.md) found for movement.

**What we would ask the authors for:** a table of the localized coda clicks with deployment, time, range, depth and their errors. That is enough to start. The table leaves out clicks beyond 450 m, so also the sound of the other four deployments, to find missed codas and check who called. If a tagged whale was near, its tag record too. We would also ask which count of bouts is right.

## Checks

- **Order of work.** Plan, scorer, call table and hashes were pushed as [`5c2be4c`](https://github.com/ponikarovskii/whales2human/commit/5c2be4cd0) before the one scoring run. Nothing in them changed.
- **Independent recount.** A second agent wrote it from the plan and the call table, without opening the scorer ([script](../../experiments/near_join_recount.py)). It gets the same calls, the same 20 and 40 pairs, 1.19 (0.62 to 2.29), a gain of −0.0181 (−0.0328 to −0.0035) over the same 706 starts and both readings. The small differences come from t limits instead of 1.96. Without the echo rule it gets 24 and 43 pairs, 1.33 (0.67 to 2.63), and the same readings. It also found the likely double on 31 July.
- **A third program.** @yesetsissenov wrote one from the plan in [review](https://github.com/DenisSergeevitch/whales2human/pull/1437) and gets the same calls and pairs, 1.19 (0.63 to 2.26) and −0.0181.
- **Original recordings.** [near-join-sources.csv](../../experiments/near-join-sources.csv) lists the NOAA file, SHA-256, offset and delay of both calls of all 20 joins. Run again on those files, the detector returns all 193 clicks at the same time and delay. A harder look, made after the score, matches each click between the two ends of the array without the hint of the near pair of hydrophones. It gives the same delay for 151 clicks. In five joins (4, 5, 6, 7 and 18) one call gets it for none of its three clicks, so that call's direction is weakly supported. The first three of these are the suspected ones of 31 July. We did not check the waits this way, so we give no corrected ratio.
- **Detection.** Of 346 planted calls 93% came back and none appeared from nothing. Both calls of a planted join came back in 83% of cases and of a planted wait in 87%. @yesetsissenov planted codas in the click tables and gets 80% and 84%, and 1.25 (0.66 to 2.37) after correcting for it.
- **Before freezing,** a draft of the forecast let a start count itself among the caller's own calls. This was fixed on the tags. The plan lists what else was known.
