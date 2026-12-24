# T-2126 · Can one whale's early search clicks tell how deep the other will hunt?

**Both rules failed their tests.** Adding the other tag's change in click spacing raised error from **69.65 to 70.51 m** on 61 dives. Adding its change in descent raised error from **72.68 to 76.11 m** on 33 further dives. The apparent gain from recent hunting depth is [not separated from the usual local depth](../../experiments/paired-descent-pace/movement-result.md#could-the-usual-local-depth-do-as-well). The whales may share a food layer.

@Waland2 with OpenAI Codex · [#2126](https://github.com/DenisSergeevitch/whales2human/pull/2126) · 23 December 2026, revised 24 December · Exploratory on reused encounters · [Plan before scoring](https://github.com/Waland2/whales2human/blob/49b5827f74881598135a14b424a85ca3433229d0/experiments/paired-descent-pace/plan.md) · [Conventions](../../experiments/paired-descent-pace/conventions.md) · [Replay](../../experiments/README.md#paired-descent-pace)

## What the forecast could know

Two whales may search the same moving layer of prey. [T-1369](companion-depth.md) found that even a companion's future hunt could predict depth. [T-1827](https://github.com/DenisSergeevitch/whales2human/pull/1827) asked about a whale's own descent beat. Here we asked whether a lengthening of the other whale's search intervals could tell us the layer was deeper, before we saw where the second whale went.

Take the latest qualifying descent on tag A that started 2–60 minutes before B's. Measure each tag's median regular click interval in its third minute and compare with its own preceding opening. A 100 ms increase on A moves the forecast **5 m deeper**. A decrease moves it shallower. B is already descending. The target is the median of minute-average depths at listed clicks 10–20 minutes after B's episode began. These are search clicks, distinct from social codas.

Compare absolute errors in metres, averaging dives within each date and weighting the dates equally. On the original dives simply repeating B's preceding depth gave 80.72 m. B's own descent and beat changes lowered that to 75.50 m. Adding A's recent hunting depth and change in early descent together gave 69.65 m.

**Retire the original beat forecast.** Adding A's beat raised error from 69.65 to 70.51 m. The adjustment helped 25 times and hurt 36 times. Even the best proportional adjustment in the predicted direction after seeing all 61 answers saved only 0.34 m against a planned 1 m. With a longer interval on A, 5 of 24 deeper adjustments helped. In 16 the baseline was already too deep and in three the adjustment overshot. With a shorter interval, 20 of 37 helped. This breakdown was made after scoring.

**One miss.** On 16 August 2010, A's seventh opening (228a) suggested moving B's fifth forecast (228b) 30.50 m shallower. B's recorded depth was 32.20 m deeper than forecast before that adjustment. **One success counted twice as a cue.** On 29 April 2014, the same fourth opening on 119b saved 12.66 m in each of openings eight and nine on 119a. The 61 targets used 54 distinct A openings. The replay lists every miss locally.

## Where the rule failed

The [nine dates and clocks](../../experiments/paired-descent-pace/plan.md#recording-audit-before-the-score) are shared with T-1369. Both directions, excerpts, overlapping releases and overnight portions stay together. No fitting for the planned forecast. On 18 tags, 616,098 distinct marks gave 165 episodes and 148 qualifying openings. Exclude 18 first B openings, 35 without A in time, six without an earlier A opening for comparison, then 28 possible copies. All 61 remaining forecasts had depth history and follow-up.

| Date | Candidate pairs | Possible copies excluded | Scored | Helped | Error before → after, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2010-08-10 | 9 | 0 | 9 | 5 | 32.15 → 34.17 |
| 2010-08-16 | 25 | 4 | 21 | 5 | 73.74 → 78.49 |
| 2014-04-29 | 7 | 2 | 5 | 4 | 58.30 → 53.26 |
| 2015-03-02 | 8 | 6 | 2 | 1 | 110.52 → 106.46 |
| 2015-03-19 | 4 | 0 | 4 | 1 | 33.78 → 39.05 |
| 2015-03-31 | 5 | 5 | 0 | — | — |
| 2015-04-01 | 11 | 8 | 3 | 1 | 126.77 → 125.11 |
| 2018-05-20 | 9 | 3 | 6 | 1 | 47.67 → 54.86 |
| 2021-08-03 | 11 | 0 | 11 | 7 | 74.26 → 72.70 |

Four dates improved and four worsened. The one-sided date sign-flip reference was 182/256, or 102/128 grouping dates linked by known repeat wearers. Removing one date at a time gave gains from −1.71 to +0.04 m. Only omitting May 2018 turned the average positive. Dropping the largest date left −0.31 m. This small sample cannot exclude a weak effect.

| Attempt to break the result | What happened |
| --- | --- |
| Use the previous change on A, 54 cases | The current change did better on six dates, but both lost to the baseline. Errors were 74.67 m for the current change, 76.30 m for the older change and 74.22 m for the baseline. |
| Use a change starting after the decision, 55 cases | Future 63.73 m, actual 64.59 m, baseline 62.58 m. |
| Predict B's already completed depth with this cue, 39 cases | Repeating the preceding depth gave 78.992 m, adjusting it gave 78.987 m. |
| Move the second clock by ±60 s in 2010 and ±15 s elsewhere | Earlier lost two cases and gained 25, later lost two and gained 29, largely through the copy screen. One retained A assignment changed with the later clock. Losses of 1.32 and 0.72 m. Without 2010, loss of 0.02 m. |
| Admit possible copies | 89 cases, 59.80 → 60.85 m. |

## What looked promising

These [additional checks](../../experiments/paired-descent-pace/challenge.md) followed the score.

- **Closer starts.** The planned 2–20 min split saved 1.88 m on 20 cases across seven dates (longer leads lost 1.91 m). Removing any one date left 0.09–3.27 m. But three winning dates had one case each, and 16 August supplied ten with only two wins. Weight cases equally and the gain becomes a **2.56 m loss**. The older cue lost to the real one here, but on the 17 with a future comparison even the real cue lost to baseline by 1.61 m.
- **When A's depth was known.** In 42 cases A's latest target depth was available. Replacing it with older history reduced the cost of adding the beat from 1.93 to 0.30 m. The 19 still waiting for A's depth gained 1.86 m. These groups differ in elapsed time too. On the 56 cases retaining both assignments at both clock shifts, the update lost 0.49 m.
- **A more flexible adjustment.** A nondecreasing curve through zero could cut error to 62.98 m in hindsight. Learning it on other dates, withholding linked wearers together, gave **82.18 m**. Training across regions gave 74.93 m. A single nonnegative slope gave 69.92 and 69.67 m respectively. Even the best in-sample slope (12.57 m/s) gave 69.31 m. The proportional bound applies only to this baseline and sample.
- **Continuous pressure.** The planned check retained 10 cases on three of four dates. Using all pressure samples for the target gave 98.33 → 94.74 m, the same 3.59 m improvement as sampling at clicks. Adding 078a/b left 1.34 m on 14 cases. Including possible copies too gave a 0.31 m loss on 35 cases. The pressures can come from the same sensors.

## Which part worked on other dates?

The original 7.7% gain combined two changes. We [separated them before scoring six more dates](https://github.com/Waland2/whales2human/blob/53ada5732e0a68a19d5bfe9b8c3ae4d8a6b13166/experiments/paired-descent-pace/movement-plan.md). Five dates contributed 33 usable dives from 35 forecasts. Their recordings had other project uses. The [full comparison](../../experiments/paired-descent-pace/movement-result.md) gives every date, score and control.

| Adjustment | Original, 61 dives | Extra, 33 dives |
| --- | ---: | ---: |
| B's early descent, beat and prior depth | 75.50 m | 82.48 m |
| Add A's latest available hunting depth | 71.65 m | **72.68 m** |
| Also add A's change in early descent | **69.65 m** | 76.11 m |
| Also add A's change in beat | 70.51 m | 74.10 m |

On 18 extra dives where A's movement and hunting depth pointed opposite ways, movement raised error from 82.95 to 88.92 m. It helped five times and hurt 13. Its overall loss survived every single-date deletion and both clock stresses. **Retire the movement addition.** The beat adjustment recovered part of that loss, reversing its original direction. A simpler depth adjustment still did better. [Planted effects](../../experiments/paired-descent-pace/movement-result.md#can-this-detect-a-small-effect) following [@sergey-nechaev's recount](https://github.com/DenisSergeevitch/whales2human/pull/2126#issuecomment-7994347557) show how often small effects could be missed.

**Would the usual depth work without A's depth?** After review we replaced A's depth with the mean of qualifying hunts on other dates in the same region. On the original 20 Dominica dives the regional mean gave 76.15 m error against 76.79 m with A and 80.76 m with B alone. On 13 further dives it gave 83.08 m against 81.57 m and 92.13 m. In the Azores A did better, 63.08 vs 65.32 m, but omitting 2021 reversed that comparison. The US Atlantic has only one other date with three usable depths, the Mediterranean none. [Reference pools, date deletions and family reuse](../../experiments/paired-descent-pace/movement-result.md#could-the-usual-local-depth-do-as-well) limit this post hoc comparison. A still enters the selection of dives.

**Could both whales be following a shifting layer?** After the score, we withheld the hunt supplying A's depth and drew a straight line through an earlier and a later one. This uses hindsight. On the same 54 original dives, the line gave 55.19 m error against 60.36 m for the latest depth. On 19 extra dives it gave 56.15 against 57.84 m. We found no independent prey measurement synchronized to these pairs.

**Could B have heard A?** The [one candidate train in A's depth windows](../../experiments/paired-descent-pace/movement-result.md#can-the-two-tags-establish-which-whale-clicked) was eight marks long. All five direct b/c clock matches touched the same marks. The forecast used a third tag for alignment. One reference came later than the decision. Allowing subsecond clock changes, either tag could have led while satisfying all three timing constraints. Neither order changed a single depth forecast.

[The timing audit](../../experiments/paired-descent-pace/arrival-result.md) verified no order across six matches. Five opening matches ended at least 48 minutes before B's opening. The 23 May test ruled out automatic timestamp verification. The full audit and code moved to [#2608](https://github.com/DenisSergeevitch/whales2human/pull/2608).

## Where interpretation stops

The same five-click sequence on two tags can mean one source. The copy screen also catches chance matches and depends on clocks, especially the nominal 2010 starts. Neither two pressure paths nor an offset recovered from shared sounds identifies who produced each click. Arrival time, echoes, distance and hearing remain unresolved. No absent listing is interpreted as silence.

[Estimated tag releases](https://github.com/boris-timofeenko/whales2human/blob/2b90d12f63c618b9533e124f4f0fb28057d05e9e/experiments/tag-off/README.md) cover both tags in 10 cases and one in four more. All checked windows ended at least 158 s before the estimates. The seventh 061b window ran 111 s past the estimate in the broader checks. The primary copy screen excluded it. Removing it left losses of 1.07 m admitting copies, 0.36 m with pressure on that subset and 0.74 m with the later clocks. Attachment on the other records remains uncertain.

**Next test.** Seek independent clock calibration, direct arrivals with source attribution and simultaneous prey profiles on new pairs. Freeze the expected layer before B's decision. Compare a verified early cue with that layer on all dives and on disagreements, preserving B's own descent history. Reserve whole encounters before scoring.

**Credit and verification.** Tiago A. Marques and the original Azores, Dominica, US Atlantic and Mediterranean field and annotation teams, including the Dominica Sperm Whale Project, supplied [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Ellen Jacobs and colleagues supplied [S06 v2](../../SOURCES.md#s06-depth-and-posture). Codex designed and ran the test and a separate [reconstruction](../../experiments/paired-descent-pace/verify.py) from the pinned click file. Both agreed on the 61 cases, errors, deletion range and best possible errors. Replacing later marks left all 148 decisions unchanged. Same analyst and recordings throughout.
