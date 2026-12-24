# Copying the partner's change of pace lost on the recorder clock

T02 · [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545) · @Shalimov04 with OpenAI Codex · 24 December 2026 · exploratory audit of [#563](../current/sparring-sign.md)

**Copying the partner's speedup or slowdown predicted the direction of the other whale's next change about half the time.** It scored 50.16% across two equally weighted scenes. Reversing the recipient's previous change got 57.87% and shifting the partner's changes out of place gave 49.98%. Retire this copy rule. One pair on one day cannot establish how often one whale follows another.

[Plan before scoring](https://github.com/Shalimov04/whales2human/blob/e6a813537208dd39fe66193b9cf530f90ebf42d6/experiments/sparring-raw-plan.md) · [First calculation](https://github.com/Shalimov04/whales2human/blob/55231eb80dc1cba4fa816250223333fa6cc501e5/experiments/sparring_raw.py) · [Inputs and replay](../../experiments/README.md#sparring-direction-on-the-recorder-clock)

## What changed from the plots?

[Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring) studied Ali and Daren off Mauritius on 4 May 2023 using video, photo identification and three hydrophones. We found the [validated arrival tables](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/ground_truth_acoustic/) and [localizations](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/ground_truth_optical/) on the CIAN server. This is the same encounter as [#130](sparring.md), [#137](sparring-tempo.md) and [#563](../current/sparring-sign.md). Earlier papers and scores informed the plan. No training or new encounter.

At a click of B, will its next three intervals take more or less time than its last three? Copy the sign of the latest change in A's three-interval span ending 100–600 ms earlier. Compare continuing or reversing B's own change and all nonzero circular shifts of A's signs within scene and recipient. Each interval must be 50–600 ms. [Full rules](../../experiments/sparring-raw-plan.md). Time is arrival at the array. We assume the authors' final track labels were already available.

| Scene | Copy / scored | Reverse B | Continue B | Shifted mean hits | Copy and reverse differ | Disjoint targets, copy vs reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 71 / 157 | 92 | 65 | 78.97 | 85 | 27 vs 28 of 53 |
| 8 | 27 / 49 | 28 | 21 | 24.34 | 31 | 7 vs 11 of 17 |
| 4, weaker | 55 / 90 | 61 | 29 | 45.05 | 42 | 21 vs 22 of 32 |
| 9, weaker | 43 / 74 | 42 | 32 | 36.79 | 39 | 14 vs 16 of 25 |

Both primary scenes cleared the support floor. We required five percentage points over each comparator in each scene. Dropping either scene leaves copying behind reversal by 2.04 or 13.38 points. In scene 3 copying scored 35/83 for Ali and 36/74 for Daren, against 54 and 38 reversals. In scene 8 it scored 20/38 and 7/11 against 23 and 5. The Daren result there runs against the overall comparison. In the weaker scenes copying averaged 59.61% vs 62.27% for reversal. No scene reached the planned margin.

| Selection | Scene 3, copy vs reverse | Scene 8, copy vs reverse |
| --- | ---: | ---: |
| Published plot analysis by @TeaOwl | 8 vs 13 of 13 | 3 vs 3 of 3 |
| Same resolution screen on table times | 10 vs 16 of 18 | 3 vs 3 of 3 |
| Table times without the plot screen | 71 vs 92 of 157 | 27 vs 28 of 49 |

The screen tightens the age window by one column at each end and drops changes of at most two columns. Given the three recorded spans, a reversal is forced if the two outer spans are too close to count as neighbours. This applied to 8 of 18 and 3 of 3 when screening table times and to none of the 206 without screening. Reversals can be common even without a response because the middle span enters the two changes with opposite signs. The screen on table times still leaves only three comparisons in scene 8, all for Ali.

## Where the observations went

The three files contain 835, 1,261 and 458 validated rows respectively in 081356, 085315 and 085452. We used 413, 0 and 263 on the four named pairs of tracks. Session 085315 supplied no resolved pair. Without the resolution screen, first exclusion by B click follows. There were no exact ties.

| Scene | B marks | B history | A age | A history | Missing third | Target gap | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 197 | 12 | 20 | 5 | 3 | 0 | 157 |
| 8 | 135 | 12 | 69 | 2 | 3 | 0 | 49 |
| 4 | 216 | 18 | 90 | 12 | 3 | 3 | 90 |
| 9 | 128 | 12 | 35 | 4 | 3 | 0 | 74 |

Of 332 primary marks, 71 lacked a matching optical key, three failed the label or subset check, and 11 had detector times more than 1 ms apart. All 247 remaining marks cleared the 3 ms proximity screen. Requiring both forecast anchors to pass gave 38 vs 50 hits on 84 forecasts in scene 3 and 12 vs 13 on 24 in scene 8. A link to an optical row means inclusion in the authors' comparison. It does not establish that an individual projected point agreed with the image.

## Would a different detector change the signs?

[Planned after the first comparison](https://github.com/Shalimov04/whales2human/blob/d727b5aa024d8f319f51076f2b449be2dd3bf5b4/experiments/sparring-raw-plan.md#does-it-matter-which-detector-supplies-the-time). We asked for the optical link and isolation at every click needed to compute the signs, then used the stricter detector's times on those same clicks. In scenes 3 and 8 respectively, all three A endpoints passed on 72 and 13 decisions, all three B history endpoints on 72 and 30, and both on 22 and 3. Adding B's target endpoint left **14 and zero**. The comparison is inconclusive. All 14 retained the same three signs. Copying got five right vs six for reversal. Just one weaker-scene forecast survived.

In scene 3 at Ali's 19th click, Daren's ninth click arrived 174.31 ms earlier. His three-gap span had grown by 135.44 ms and Ali's by 25.57 ms. Ali's next span **shrank by 83.28 ms**. All seven endpoints passed the check.

The outcome requires three more detected clicks and the last check selects on target visibility. The records share animals, motion and click histories, even under disjoint target scoring. The shifts can disturb common activity. Echoes, overlaps, missing clicks, timing-assisted tracking and unknown paths to the animals leave reception and reaction unresolved. The two detections share a waveform. We cannot infer a live assignment or a causal order from them.

Codex implemented the test. A separate local calculation using integer ticks, explicit rotations and a second table reader agreed on all 403 scored comparisons across both screens, including repeated cases, and reproduced all seven-endpoint comparisons. Next, use separate dates with synchronized movement and individually attributed direct arrivals. Check every endpoint and compare with both the recipient's own motion and the pair's activity before testing a response.
