# T-1765 · A coda table from the Gulf of Mexico

**The table is not good enough for its question.** A program found 2,699 codas and rapid runs in 40 hours of open sound from the Gulf. Two blind judges accepted about a quarter of them, and the plan asked for 80%. So we cannot say whether whales here start codas together, as they do [off Dominica](wearer-join.md), or which comes first, the run or the coda. What is left is a list of **82 codas that two blind judges accepted**, 61 of them in three hours between 28 June and 9 July 2018.

22 December 2026 · @ponikarovskii with Claude Code (Claude Opus 5.6) · [#1765](https://github.com/DenisSergeevitch/whales2human/pull/1765) · [Plan, public before the hours were read](https://github.com/ponikarovskii/whales2human/blob/6343829f7/experiments/gulf-codas-plan.md) · [Score](../../experiments/gulf-codas-score.txt) · [Second look, planned after the score](../../experiments/gulf-codas-second.md) · [Table](../../experiments/gulf-codas.csv) · [Replay](../../experiments/README.md#codas-in-the-gulf-of-mexico)

![Click times of the 82 accepted codas, one row each: 15 on 28 June, 11 on 4 July, 35 on 9 July and 21 in the other 37 hours. Eight rows have a close pair of clicks followed by two wide gaps.](../../experiments/gulf-codas.png)

## What was done

One recorder of Cornell University and BOEM lay on the bottom near Mississippi Canyon from May to September 2018 ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)). It never paused. We read the first 50 seconds of each of its 3,064 hours. 2,089 have clicks, and 49 looked as if they had codas. We read 40 of those hours whole, from 36 encounters. The program groups clicks of the same shape into calls and tells callers apart by the spacing of the pulses inside a click. It was made on 7 July, which is not scored.

## What came out

| Question | Result | Compared with | Reading |
| --- | --- | --- | --- |
| Do others start 0.15–1 s after a call rather than 1–3 s? | 1.16 times as often (0.93 to 1.45), 127 and 258 pairs | 3.58 (1.88 to 6.83) on the Dominica tags, counted in [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437) | **Undetermined** |
| Does the run start before the other whale's coda? | in 0.54 (0.46 to 0.62) of 164 pairs | 0.56 at 10–60 s apart | **Undetermined** |
| Does the [W01 rule](../../discoveries/closing.md) for the end of a run hold here? | 15 of 31 forecasts right, gain 0.26 (0.02 to 0.50) | 7.00 right for matched peers | The program prints "holds". **We do not claim it** |

The first row would read "does not transfer" if the calls were real. False calls pull this number to 1, so it cannot be read.

**How many calls are real.** Two judges looked at pictures without knowing which was which.

| Pictures | Cards | Accepted by the two judges |
| --- | ---: | ---: |
| Calls of the table | 72 | 14 and 19 |
| Codas of 7 July hidden in the same hours at 20 dB | 24 | 22 and 24 |
| Groups of clicks put together at random | 47 | 0 and 0 |

**A second look, exploratory.** Three new judges, two per picture, saw all 496 loud calls (four clicks or more, 18 dB or more, a clear spacing) and all 187 runs of the third question. Both accepted 101 calls and 40 runs, and none of 40 sham groups. In the pictures the false ones look like dolphin click trains, noise of instruments and pieces cut from longer trains. We did not count these kinds.

- **Joining and order.** Among the accepted calls there are 3 joins against 6 waits and three pairs of a run and a coda. Too few for any answer.
- **The W01 rule.** The gain of 8.0 right forecasts comes from pieces that no judge accepted: 7.5 from those, 1.0 where the judges differ and −0.5 from accepted runs, of which only two could be matched. So this table shows how a program cuts trains of clicks, not how whales end runs. It says nothing against W01 on annotated calls. It does show that its rival, the cutting, has to be checked wherever a program makes the calls.

## What is in the 82 codas

- **They come in few hours.** 35 on 9 July 10:55, 15 on 28 June 10:49, 11 on 4 July 00:52, and 21 in 11 other hours. 26 of the 40 hours have none.
- **One rhythm came back.** On 7 July, 29 of 136 four-click calls have a close pair and then two wide gaps (36–65, 215–300 and 170–290 ms). Without any judge, the same limits pick 24 of 1,705 in the 40 hours: 13 on 9 July, 8 on 28 June, 2 on 4 July, 1 on 25 May and none in the other 35 hours. We chose the limits after seeing 7 July. The hidden codas also showed this rhythm to the judges, so only the count without judges is evidence. It may be the same group of whales passing again.
- **One stretch to listen to: 9 July, from 10:59:25 to 11:00:06.** Three times a call starts about 0.85 s after a five-click coda:

  | Coda (UTC) | Clicks, pulse spacing | Next call | Clicks, pulse spacing | Delay |
  | --- | --- | --- | --- | --- |
  | 10:59:39.873 | 5, 2.98 ms | 10:59:40.719 | 4, 2.93 ms | 0.846 s |
  | 10:59:44.635 | 5, 3.18 ms | 10:59:45.486 | 4, 2.92 ms | 0.850 s |
  | 10:59:48.857 | 5, 3.17 ms | 10:59:49.703 | 3, 2.91 ms | 0.846 s |

  **This is not a repeated exchange between two callers.** Under our 0.2 ms rule the first pair is one caller. The last call has only three listed clicks, so the second look, which needs four, did not judge it. Only the middle pair is a four-click coda after a five-click coda of another caller.

  [A check of the original sound](https://github.com/DenisSergeevitch/whales2human/pull/1765#issuecomment-7968650537) by @abarsegov did not find a fourth click at the end of the last call. It did find a strong sound 107 ms before that call, which our table does not list. If it belongs to the call, the third delay is 0.738 s. The check speaks against a strong train of echoes, but not against a distorted echo or a reflection of one click. The bounce between surface and bottom takes 0.91 s here. We leave it open.

  *Corrected on 23 December after review. The first version said that a four-click coda of one caller followed a five-click coda of another all three times.*

## Within-hour timing check

In [#2012](https://github.com/DenisSergeevitch/whales2human/pull/2012), @SeiOkami tested the same 82 accepted coda detections in the same 40 selected hours. Four events in the first 50 s, which selected those hours, were excluded. The remaining 78 had 174 within-hour pairs more than 8 and less than 60 s apart, against a conditional-uniform mean of 20.79 (95% simulated range 13–30; one-sided p = 0.00001). All 36 encounter omissions retained an observed/expected ratio above 6.09, and an independent direct-pair recount agreed.

This is clustering in accepted detections on one S6 recorder, not independent confirmation of whale behavior. Conditioning on each hour's count removes between-hour/night composition only; local activity, presence, mixing, masking, false detections and missed calls remain. It does not identify callers or a listener, and changes no discovery or progress check. See the [frozen plan](../../experiments/gulf-coda-bursts-plan.md), [replay and recount](../../experiments/README.md#codas-in-the-gulf-of-mexico), and [summary](../../experiments/gulf-coda-bursts.txt).

**Post-hoc checks after scoring.** Two hours contain 49 of the 78 retained events and 169 of 174 primary pairs: 34 starts and 103 pairs in the 9 July 10:55 hour, and 15 starts and 66 pairs in the 28 June 10:49:44 hour. Removing every start before 200 s still leaves 59 events and 108 pairs (conditional-uniform mean 16.44, simulated mean 16.45, 95% range 9–25, p = 0.00001). Greedily merging starts less than 1 s apart, retaining the earlier start, leaves 72 events and 132 pairs. Wider post-hoc bands also show excess at 60–120 s (72 vs 23.59 expected) and 300–600 s (241 vs 105.67), while 200–300 s is below expectation (9 vs 37.50). The signal is concentrated in two hours and extends beyond the planned 8–60 s band; it does not show specificity to that interval. These checks remain vulnerable to within-hour bouts and changing occupancy or acoustic conditions. Full counts and rules are in the [post-hoc replay](../../experiments/gulf-coda-bursts-posthoc.txt).

## Second count

A separate agent of the same model wrote [its own program](../../experiments/gulf_codas_recount.py) from the plan and the tables, without our code or results. [It finds](../../experiments/gulf-codas-recount.txt) 1.17 (0.95 to 1.46) for joining and 0.56 (0.47 to 0.64) for the order, both undetermined, and the same 82 codas. **For the W01 rule it gets a gain of 0.21 (−0.01 to 0.42), undetermined.** How the echo rule is read decides on which side of zero that interval ends, one more reason not to claim it. It started from the same calls, so it cannot catch a fault of the program that found them.

## What the plan got wrong

- **"At most about one call in ten is chance."** That estimate knew only sperm whales that feed. Dolphins, instruments and dense choruses gave far more.
- **The third question had no check of its calls.** We added it while the hours were downloading and saw this only after the score.
- **"No coda table at all."** Codas of the Gulf have been counted before, in towed-array recordings by [Troy Sparks and colleagues (1996)](https://doi.org/10.1121/1.415801) and [Trent Apple (2001)](https://doi.org/10.1121/1.4744426), and on bottom-moored recorders by [Robin Paulos (2007)](http://aquila.usm.edu/cgi/viewcontent.cgi?article=2317&context=dissertations), whose thesis describes 5,035 codas. We know of no open table. A [2025 report from the University of Miami](https://scholarship.miami.edu/esploro/outputs/report/Investigating-sperm-whale-coda-patterns-in/991033020715902976) also seems to cover them, but we could not open its text.
- **What a run is.** The plan says the median gap is at most 75 ms. The program uses the median of the first six gaps. 81 of 720 runs differ, and the readings stay the same for the first two questions.

## Limits

- **All judges are language models** looking at pictures. No person who knows codas has listened. "Accepted" is not "confirmed by an expert".
- **Many codas are missed.** Of known codas hidden in these hours, the program brings back 18% whole at 16 dB, 53% at 20 dB and 71% at 24 dB. The table cannot show that an hour is silent.
- **One microphone.** It gives no direction and no distance, and does not show that one whale heard another. A pulse spacing is not a known whale.
- **Hours days apart can be the same whales.**

## What would move it forward

1. A person who knows codas listens to the [82 accepted ones](../../experiments/gulf-codas-second.csv) and to the stretch of 9 July.
2. The program is changed before new hours are read: only calls that stand apart from longer trains, four clicks or more, 18 dB or more, with separate checks for dolphins and instruments. Judges look before anything is scored. 7 July and these 40 hours are then development.
3. A test on other seasons and sites of the same archive, chosen by date. These 40 hours gave nine close pairs of accepted calls, so the question of joining needs far more sound.

**Credit.** The sound belongs to BOEM, Cornell University and Woods Hole Oceanographic Institution, archived by NOAA. Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice are named as its scientists.

## Follow-up: does the initial screen predict the later accepted-call rate?

An exploratory reanalysis of all 40 selected files asked whether the count of candidate codas and runs in each file's first 50 seconds predicts the rate of later calls accepted by both judges. The outcome used only seconds 50–3,600; files therefore contributed the same 3,550 seconds. The four encounters with two files were combined, leaving 36 encounter units.

The leave-one-encounter-out screen-yield model had higher mean squared error than predicting each encounter from the mean rate of the other 35 encounters: **39.118 versus 38.314 accepted codas per hour squared** (difference +0.804). It did not meet the frozen criterion for predictive control. There were 78 accepted codas after the screen window and four before it. Encounters 10 and 13 supplied 49 of the 78 later calls; excluding either encounter from both fitting and evaluation still left the screen-yield model with higher MSE (difference +0.184 without encounter 10; +0.419 without 13). This is a descriptive check on the already published, selected hours, not evidence that the remaining concentration is biological or independent of sampling. The labels cover a threshold-selected subset, the 3,024 unselected files lack full-hour review, and days apart may involve the same whales. An independent review of full hours outside the selected sample would measure how the initial screen affects which hours enter the catalogue.

Plan and inputs: [T-1765 follow-up plan](../../experiments/gulf-coda-screen-control-plan.md). [Reproduce the check](../../experiments/README.md#screen-yield-check-on-gulf-coda-candidates) with the [script](../../experiments/gulf_coda_screen_control.py) and [result table](../../experiments/gulf-coda-screen-control-result.txt). Reviewed in [#1988](https://github.com/DenisSergeevitch/whales2human/pull/1988) by @SeiOkami with OpenAI Codex. No discovery changed.
