# A recent outside click did not improve the 300–800 ms forecast

T02 · [#2541](https://github.com/DenisSergeevitch/whales2human/pull/2541) · @Shalimov04 with OpenAI Codex · 24 December 2026

**The wearer's own history did better.** On a clock started after each coda, we asked whether the next marked start would come 300 to 800 ms ahead. A recent click from another voice went with more starts **before** that window. It did not help predict a start **inside** it. The earlier association is exploratory. Neither test establishes a reaction.

[First plan](https://github.com/Shalimov04/whales2human/blob/3883e62a1730b82a14e9d34020aecda515d62db2/experiments/early-return-plan.md) · [First score code](https://github.com/Shalimov04/whales2human/blob/c2065896905fb0488108073240c9fb8586afc54f/experiments/early_return.py) · [Rules and later checks](../../experiments/early-return-plan.md) · [Replay](../../experiments/README.md#keeping-the-early-starts)

## What gets counted

[Joining](../current/wearer-join.md) compares pauses that are still open right before a return. [#1820](click-edge.md) found that movement measured 300 ms earlier already helped rank them. We asked a different question. At time t we do not yet know whether the wearer B will wait another 300 ms. If it starts too soon, a forecast for the later window misses. We start 1.5 s after a complete B coda ends and check every half second up to 10 s. A recent click means at least one mark from another voice A in the second strictly before t. It can be inside a coda.

| Recent click | Decisions | First B start in 0–300 ms | First B start in 300–800 ms | Neither |
| --- | ---: | ---: | ---: | ---: |
| Yes | 1,070 | 134 (12.52%) | 144 (13.46%) | 792 |
| No | 4,572 | 344 (7.52%) | 635 (13.89%) | 3,593 |

These are pooled counts, before accounting for activity or date. The boundaries are left inclusive. The 5,642 decisions came from 887 pauses on 17 tags. There were 786 distinct marked returns across the two columns. **471 returns** were a target at one decision and too early at the next. For these same returns the cue appeared 61 times, disappeared 12 times, stayed present 70 times and stayed absent 328 times.

The [#737 rules](../../experiments/wearer-join-plan.md) gave 1,002 pauses with 959 returns. Of 18,036 possible grid points, excluded tags removed 882, the wait had already stopped at 11,141, 18 lacked follow-up and 353 failed the wear margin. No further sensor exclusion. Follow-up is defined by the annotations, so a zero need not mean silence.

## What each model added

Mean log loss in nats per decision and Brier loss, lower is better. Train on other groups, hold all views of each date together. Thirteen dates contribute to twelve groups, pooling 31 March and 1 April and giving each group equal weight. The first two columns of scores decide. The final two are the [later check](https://github.com/Shalimov04/whales2human/blob/3c1d3c29787925384203d2f3a34cc92adb1b296c/experiments/early-return-plan.md#is-the-association-concentrated-in-the-first-300-ms), chosen after seeing the early counts.

| Inputs | 300–800 log | Brier | First 300 log | Brier |
| --- | ---: | ---: | ---: | ---: |
| B's cycle, recent activity, movement and elapsed time | .354960 | .107421 | .236186 | .068142 |
| Context adds older outside activity and beat | .355602 | .107632 | .238064 | .068793 |
| Context plus recent click | .355623 | .107604 | .235766 | .068119 |
| Instead use clicks eight seconds earlier | .355649 | .107622 | .238704 | .069033 |
| Instead use marked outside openings | .356320 | .107855 | .234179 | .067791 |
| Instead use outside clicks after the early outcome | — | — | .238641 | .069375 |

Pooling clicks without their role labels gave the same cue on all 5,642 decisions. During these pauses the previous B coda is already over. The opening comparison assumes the first click can be recognized immediately, an issue also raised by [#794](marked-grid.md) and [#2170](https://github.com/DenisSergeevitch/whales2human/pull/2170).

* **Original forecast failed.** We asked for a positive slope and at least .001 nats gained over each baseline. All 12 fitted slopes were negative. The cue lost .000664 to B and .000021 to context. Its contributions to the gain over context were +.000183 from early starts, −.000279 from intended targets and +.000074 from the other rows, each using full denominators. Contrary to expectation, dropping the 478 early starts made the comparison worse, .367688 vs .367462 for context on unchanged predictions.
* **First 300 ms also missed the rule.** Slopes were positive on all 12 fits. The gain was .002298 over context but just .000420 over B. Clicks in the second after the outcome lost even among 5,610 decisions where the recorded cluster reached through that second (.238641 vs .235766 on all rows, .234535 vs .231959 on the subset). That comparison can mix continuing calls, responses and annotation boundaries.
* At sw061b line 1009 (header 1), two seconds after the previous call ended, adding the click indicator raised loss from 1.844 to 2.128 despite an on-time return. For the early target the largest cost was also on sw061b, line 738 at 8.5 s, 2.847 to 3.052. Both lines identify the previous B coda.

## Which dates carry the difference?

Gain over context in nats per decision. Positive favors knowing about the recent click. The two March–April rows held together in fitting appear separately here.

| Date | Decisions | 300–800 ms | First 300 ms |
| --- | ---: | ---: | ---: |
| 16 Apr 2014 | 391 | −.000178 | +.001769 |
| 24 Apr | 122 | −.000004 | −.001974 |
| 29 Apr | 10 | +.000175 | +.000603 |
| 2 Mar 2015 | 2,318 | −.002931 | +.002747 |
| 19 Mar | 331 | −.000036 | −.000831 |
| 26 Mar | 1,133 | +.000160 | +.001309 |
| 31 Mar | 368 | +.000490 | +.000788 |
| 1 Apr | 51 | −.000605 | +.010172 |
| 7 Apr | 120 | −.000019 | +.000023 |
| 10 Apr | 367 | +.000484 | −.003275 |
| 12 Apr 2016 | 351 | +.000015 | +.004541 |
| 24 Apr | 36 | +.000541 | +.008583 |
| 13 May | 44 | +.001183 | +.012154 |

The original forecast gained on 7 of 12 groups. Dropping each scored group with predictions fixed gave gains from −.000131 to +.000243. Only removing 2 March changed the sign. Removing it from training too gave +.000941, still short, with negative slopes. Moving the sensor cutoff one second back gave −.000236. For the first 300 ms the corresponding figures were 9 of 12 groups, +.001402 to +.002805, +.001662 and +.002948.

## Could missing exchanges explain the early gain?

[Planned after the first two scores](https://github.com/Shalimov04/whales2human/blob/bdbe9553b1088adb1e46738c7296ecf47b6bd052/experiments/early-return-plan.md#are-missing-surface-exchanges-carrying-the-early-association). [#1487](../current/deaf-surface.md) found that entire exchanges can be missing near the surface. Hold predictions fixed and check every pressure sample from one second before issue to 1.3 seconds after. This uses future pressure and is only a coverage check.

| Depth | Decisions | 300–800 gain over context | Early gain over context | Early gain over B |
| --- | ---: | ---: | ---: | ---: |
| Always 2–200 m | 4,930 | +.000007 | +.002308 | +.000499 |
| Remaining | 712 | −.000043 | +.000471 | −.001070 |

The early gain over context remained, with +.001413 to +.002792 dropping one scored group at a time. The early forecast also beat future sound here (.232114 vs .234312). This passes the narrower depth check while still missing the original gain required over B. Coverage at depth is uncertain.

## Does a gap before a click identify the start in time?

**The gap identified most marked openings. The comparison of forecasts was inconclusive.** We chose this [follow-up](https://github.com/Shalimov04/whales2human/blob/b664309244cbd8389e59c3c9bdd6cc1c3b2bad3e/experiments/early-return-plan.md#can-a-break-in-pooled-marks-stand-in-for-the-opening) after seeing the first 300 ms results. Inspired by [#2178](https://github.com/DenisSergeevitch/whales2human/pull/2178), drop the labels from the recent clicks. Take the first mark of the last second. Did it follow half a second without a mark (R)? Compare the previous half second instead (D). Of 1,070 windows with a mark, 605 contained an outside opening. R caught 566, missed 39 and raised 10 false alarms. D caught 547, missed 58 and raised 126 false alarms. These are decisions and annotations. We still assume the availability of individual marks and earlier labelled history.

| Before the first recent mark | Early starts / decisions |
| --- | ---: |
| Both half seconds clear | 104 / 536 |
| Only the immediate half clear | 1 / 40 |
| Only the older half clear | 7 / 137 |
| Neither clear | 22 / 357 |

The flags disagreed 177 times across 11 groups but **only eight** had an early return, below 20 required. Of the disagreements 108 came from 2 March. Keep all 5,642 rows and fit the same models. P adds recent presence, count and ages of first and last mark to context. V requires two more distinct marks by issue after the break. O uses the actual opening label.

| Early forecast | Log loss | Brier |
| --- | ---: | ---: |
| P | .235459 | .068083 |
| P + immediate break R | .235225 | .068116 |
| P + older break D | .235536 | .068144 |
| P + corroborated break V | .235289 | .068006 |
| P + labelled opening O | .234624 | .068004 |

All 12 R coefficients were positive. The mean gain over B was .000961 (wanted .001). Only five groups improved over P. Dropping one group's scores at a time gave gains over P of −.000013 to +.000496. Refitting without 2 March gave −.000359. Moving sensor inputs back a second gave +.000535. At sw061b line 384 plus 4 s from the end, the loss on an early return rose from 2.353 for P to 2.931 with R.

We [then asked](https://github.com/Shalimov04/whales2human/blob/c5a60b2a0d2668de0d4a63220f2231b35a5d402f/experiments/early-return-plan.md#which-opening-labels-actually-buy-the-difference) where the .000602 advantage of P+O over P+R came from. Only 22 missed openings lacked three clicks from a single recent outside start by issue. Two were followed by early returns. Their contribution was **.000031**, about 5% instead of the predicted half. Across single group deletions it ranged from −.000001 to +.000035. The 17 remaining misses contributed .000008 and the 10 false alarms .000211. The largest individual cost on a disagreement came at sw061b line 975 plus 2.5 s, 3.622 with R versus 2.844 with O. Even on 5,593 agreements the models differed by .000351 overall because the fitted coefficients changed. All contributions retain the full group denominators. The separate calculation agreed on all counts and reproduced individual log losses within .000003.

## Limits and checks

These are reused [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) marks and [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) dates from Gero and the Dominica Sperm Whale Project with [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) motion and [@yesetsissenov's wear estimates](../../SOURCES.md#s1821w-wear-estimates). A pools outside voices. A tag records arrivals, with no guarantee of caller identity, distinct sources or hearing. The full coda may contribute to a role assignment. Tag processing, missed first clicks, selection of whole exchanges, preparation and shared circumstances can all affect the comparison.

Codex developed the forecast. A separate local implementation used decimal times, reconstructed each pause and feature from the tables and sensor samples, and fitted the logistic models by Newton steps. Decision keys and both outcomes matched exactly. Mean scores agreed within .000001, as did the depth comparison. This is a computational check on the same material. No independent encounter was added.

Retire this delayed forecast. To test a short warning, record both animals continuously on synchronized devices, identify the first arrivals without using the end of the call, then score from fixed times including starts too early for the warning.
