# The partner's click pace lost to holding the last image position

T02 · [#2548](https://github.com/DenisSergeevitch/whales2human/pull/2548) · @Shalimov04 with OpenAI Codex · 24 December 2026 · exploratory

**Keep the last horizontal position.** That simple forecast missed by 1.974° on average. Adding the partner's change of pace to the motion forecast gave 2.047°, a small improvement on 2.070° for motion and position together. Even that gain changed sign after dropping one cue. These are angles in the camera image. We cannot infer a change in distance between whales.

[Plan before scoring](https://github.com/Shalimov04/whales2human/blob/ffe9774dfd97655e262ed30da1bc95ba8d381c3f/experiments/sparring-view-plan.md) · [First code](https://github.com/Shalimov04/whales2human/blob/2858e061d34cfb54b6034e7f560909f0b7e3b874/experiments/sparring_view.py) · [Replay](../../experiments/README.md#position-in-a-sparring-video)

## A visual target observed at clicks

[Berkenbaum et al. S130](../../SOURCES.md#s130-mauritius-sparring) attributed tracks to Ali and Daren off Mauritius on 4 May 2023 using an array, video, photo identification and manual review. [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545) looked at tempo in these same scenes. Here we forecast the horizontal coordinate that the researchers marked on each animal's head. [#1711](../current/next-approach.md) asks about physical approaches in other records. These samples cannot answer that question.

Take the position at a click by B at time t. Stop reading there, allow 100 ms for that measurement and aim for the position at t + 0.5 s. Score at the nearest linked B mark within 150 ms of that target, **250–550 ms after issue**. No target time enters the forecast. Earlier B clicks can occur. We count all intervening marks, including repeated uses. Positions only exist for selected clicks.

Predict from B's previous movement at half its estimated velocity. For context, also move one eighth of the way toward A's projected position at t, using A's own earlier movement. If A's last three intervals shortened by 25% or more compared with the previous three, double the closing step. If they lengthened by at least 25%, omit it. Interpolate linearly in between. Compare the opposite adjustment, the same update using B's pace, and all nonzero circular shifts of A's pace changes within recipient and scene. [Rules and timing](../../experiments/sparring-view-plan.md).

## How much did the cue add?

Mean absolute error in horizontal degrees. Pool recipients per scene, then weight scenes equally. Lower is better.

| Scene | Decisions | Hold | B motion | Context | Add A | Opposite | Add B | Shift A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 82 | 2.173 | 2.327 | 2.380 | 2.431 | 2.379 | 2.403 | 2.390 |
| 8 | 14 | 1.775 | 2.074 | 1.761 | 1.662 | 1.975 | 1.987 | 1.843 |
| Primary | 96 | 1.974 | 2.201 | 2.070 | 2.047 | 2.177 | 2.195 | 2.116 |
| 4, weaker | 19 | 3.583 | 4.082 | 3.870 | 3.840 | 3.970 | 3.911 | 3.752 |
| 9, weaker | 20 | 2.376 | 1.934 | 2.676 | 2.452 | 2.951 | 2.544 | 2.809 |

**Correction, 24 December 2026.** The original scene 4 entry for Add B used only Daren's 12 decisions. Pooling them with Ali's seven gives 3.911313° in the replay. The primary scores stay the same.

**Limit of this test, checked after review.** Following @siriusfreak's check, keep the size of each adjustment and choose whichever sign gives less error after seeing the target. Take the smaller of Add A and Opposite on each row before averaging. This gives 2.115° in scene 3 and 1.472° in scene 8. Even with hindsight the mean of 1.794° beats holding by only 0.180°, short of the required 0.25°. The failed rule says little about other ways to use pace.

Both primary scenes met the support rule. We needed 0.25° over each baseline and improvement over context on both scenes. The update lost 0.051° to context in scene 3 and gained 0.099° in scene 8. Only two forecasts in scene 8 were for Daren. On his 46th mark, using Ali's 21st, the error at Daren's 48th rose from 0.509° to 1.830°. For Ali's 12 forecasts there the mean error fell from 1.641° to 1.493°. Weaker scenes averaged 3.146° with A versus 2.979° holding position.

* Disjoint forecast windows left 23 and 4 targets. Adding A beat context 2.630° to 2.789° but lost to holding at 2.183°.
* When B was not already moving toward A's projected position, 44 and 5 remained. Adding A gave 1.720° vs 1.733° for context and 1.707° using B's pace. This screen cannot exclude movement already under way before the sound arrived.

## Where observations were lost

The two acoustic files contain 835 and 458 entries. Of these 676 are on the four track pairs. First exclusion only. Position requires a unique optical key, the same identity and scene, optical subset membership, a valid horizontal coordinate and detector times within 1 ms.

| Scene | Marks | No B now / earlier | No A now / earlier | Invalid six gaps B / A | No target after A faster / slower | Scored for Ali / Daren | Intervening B marks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 197 | 52 / 12 | 24 / 10 | 1 / 3 | 6 / 7 | 53 / 29 | 258 |
| 8 | 135 | 33 / 12 | 64 / 8 | 2 / 0 | 2 / 0 | 12 / 2 | 40 |
| 4 | 216 | 81 / 11 | 83 / 12 | 1 / 0 | 2 / 7 | 7 / 12 | 91 |
| 9 | 128 | 51 / 6 | 37 / 3 | 3 / 2 | 3 / 3 | 5 / 15 | 52 |

## Can one mark change the comparison?

[After seeing the first scores](https://github.com/Shalimov04/whales2human/blob/d7eefa02332c61621125c8f0e1fb205795569e8b/experiments/sparring-view-plan.md#how-many-times-did-the-same-click-enter-the-small-gain), remove each cue or target in turn, keeping forecasts fixed. The 96 decisions used 60 distinct cue endpoints, up to five uses each, and 84 target positions, up to two uses. Deleting all uses of one cue gave gains over context from −0.022° to +0.078°. Daren's 44th mark in scene 8 gave the lowest gain. Deleting one target gave −0.008° to +0.078°, lowest for Daren's 46th in scene 8. Pooling decisions gave 2.319° with A against 2.290° for context. Weighting recipients equally within each scene gave 2.307° against 2.268°. **The gain was unstable.**

Codex implemented the forecast. A separate local calculation with decimal clocks, direct interval summation and explicit rotations reproduced all 135 decisions, errors and deletion ranges. Truncating each input at t preserved its prediction. The authors' labels may use later information. Unknown paths, image alignment, visibility, camera motion, missed clicks and shared activity can all affect the scores. The two main scenes share one encounter and no fresh day was available. Retire this update. Test on continuous video with independently timed motion for both animals, scored at fixed frames even during pauses.
