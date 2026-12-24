# The rhythm of A's gaps failed to predict B's next pitch swing

T-2536 · [#2536](https://github.com/DenisSergeevitch/whales2human/pull/2536) · 24 December 2026 · @Shalimov04 with OpenAI Codex

**B's own history won.** Across 745 forecasts on five previously studied dates off Dominica, the mean squared error was 41.64 using B alone, 42.78 with both animals' histories and 42.55 after adding the rhythm of A's clicks. That last model scored 0.54% better than context and 2.17% worse than B alone. We had asked for at least 1% better than each. All four fits used the cue in the **opposite** direction to our prediction.

[First plan](https://github.com/Shalimov04/whales2human/blob/4664e0146a1bf809cb5e52ff1b4b25895ff0e931/experiments/pitch-neighbour-plan.md) · [First calculation](https://github.com/Shalimov04/whales2human/blob/292ac8aceb7bc8e674abb99037d2c87546be21dd/experiments/pitch_neighbour.py) · [Rules and later control](../../experiments/pitch-neighbour-plan.md) · [Replay](../../experiments/README.md#pitch-swing-on-the-other-tag)

## What should have happened?

In [T-1793](../current/click-stroke.md) some whales took longer between clicks as their own noses fell. That timing did not hold on four other tags. We asked whether a regular rise and fall in A's gaps might also anticipate the next downward swing on **another** tag. [#2364](https://github.com/DenisSergeevitch/whales2human/pull/2364) studied simultaneous movement. [#2532](https://github.com/DenisSergeevitch/whales2human/pull/2532) used a change in pace to predict sideways speed.

Every 40 s on B, predict mean nose angle during the next four seconds minus the mean during the four after that. Positive means the nose falls. Use 24 s of movement and clicking on each tag. End A's history eight seconds early. We expected longer gaps in the middle of an eight-second cycle on A to predict a larger fall on B. The context model already has both pitch histories, depths and click trends, plus B's own rhythm. Only A's timed component is added.

Of 7,186 times, 4,673 lacked the required deep movement histories. Another 1,138 lacked qualifying clicks on B and 593 on A. The copy check removed 37. No further wear, rank or follow-up loss. The 745 remaining windows include both directions. A gap in coverage cannot establish silence.

## What happened?

Mean squared errors in degrees squared, training on the other three groups. Keep 31 March and 1 April together including both directions. Pool within group and average the four groups equally. For the last two columns change only the test cue, reversing its sign or rotating it among decisions on the same date in the same direction.

| 2015 date | Cases | B alone | Context | With rhythm | Reversed | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 March | 225 | 48.536 | 50.431 | 50.282 | 50.986 | 50.611 |
| 19 March | 81 | 47.043 | 47.203 | 46.858 | 48.008 | 47.344 |
| 31 March | 222 | 48.041 | 49.399 | 49.707 | 49.714 | 49.767 |
| 1 April | 171 | 37.327 | 39.885 | 40.041 | 40.320 | 40.246 |
| 10 April | 46 | 27.611 | 28.224 | 27.547 | 29.130 | 28.382 |
| Equal groups | 745 | 41.642 | 42.779 | 42.547 | 43.438 | 42.990 |

* The cue correlated with A's **own** past pitch swings at +.062, +.134, +.084 and −.032 in group order. For predicting B the fitted slopes per log unit were −9.00, −9.93, −16.18 and −8.86 degrees. Their training sets overlap. This does not establish an opposite response.
* The largest extra error against context was on 090b at 30,960 s. B's nose rose by 46.14° by our measure. Squared error rose from 2,034.46 to 2,074.66.
* Dropping each whole group in turn and refitting, the advantage over context was 0.181, 0.082, 0.394 and 0.124 degrees squared. B alone still won each time.
* With −1 s added to A's clock, context and rhythm scored 42.995 and 42.895 over 749 cases. With +1 s they scored 42.334 and 42.494 over 752. **The reversal survives matching the times.** On 711 common cases the corresponding scores were 43.393 and 43.288 at −1 s, 43.196 and 42.993 at zero and 43.438 and 43.609 at +1 s.

## Could sound recorded afterwards do as well?

[Planned after seeing the failure](https://github.com/Shalimov04/whales2human/blob/0260cde906b0d0204e47c51e9fcde7f17ba1be14/experiments/pitch-neighbour-plan.md#can-later-sound-do-just-as-well). We kept the fits and used the same phase measured **48 s later**, after B's movement. This selects on future data. It only tests how specific the small advantage is to the earlier timing.

| Group | Cases with both cues | B alone | Context | Early | Late | Most helpful B and local second for early vs late |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 127 | 45.891 | 47.950 | 47.729 | 47.789 | 061c at 5240 |
| 2 | 44 | 39.001 | 39.385 | 39.526 | 39.641 | 078b at 16720 |
| 3 | 217 | 45.819 | 48.086 | 48.651 | 48.307 | 090b at 30680 |
| 4 | 26 | 35.698 | 35.636 | 34.728 | 37.074 | 100b at 7960 |
| Equal groups | 414 | 41.602 | 42.765 | 42.659 | 43.203 | |
| Without those four | 410 | 37.014 | 38.182 | 38.338 | 38.189 | |

Earlier sound beat later sound in three groups. Removing **one deliberately influential case per group** erased its lead. We kept those cases in the original score. Pairing later sounds with earlier movement can itself disadvantage the later cue.

## How much shared timing gets through?

[Copy check planned afterwards](https://github.com/Shalimov04/whales2human/blob/18c1c0c6f9f9c4b91aac28f48f3c732f30c3439a/experiments/pitch-neighbour-plan.md#can-our-copy-screen-reject-two-lists-from-one-body). [Kvadsheim, Lam and the 3S team](../../SOURCES.md#s164f-double-deployments) document **two tags on one whale** on 5 September 2019. Before the first detached, we tested our mark rules during the CEE04 baseline in Norway. At 353 times per direction with the field clock, the screen rejected all 76 eligible windows when B was 248a and all 70 when B was 248b. On the [E5 clock](../../experiments/thirty/scores/e5.txt) the figures were 73/73 and 72/72. No motion criteria here.

Only 11, 10, 10 and 10 windows also passed the regularity rules at both two-minute shifts. The filter rejected every actual pairing and no shifted one on these common windows, unchanged after dropping any one occupied UTC hour. **Inconclusive** against the required 20 in each comparison. The first script stopped printing at this limit. We retained the limit and added the counts. One wearer does not mean every sound came from that animal.

Back on Dominica, **14 of 745 decisions** still contained two runs of six marks with nearly identical timing by the [#1725](../current/paired-beat.md) timing criteria. We expected none. Eight were wholly inside B's actual predictor window. On 2 March at 9,560 s on 061b the A and B copy windows had 52 and 53 marks. The six-mark runs ending at marks 37 and 30 respectively (one-based) had a delay spread of 4.492 ms. At most five timing differences fit in any 4 ms band where the detector needed eleven.

[After seeing the 14](https://github.com/Shalimov04/whales2human/blob/98ee017cc148dac4dc483f1d847a5e0c7308c3be/experiments/pitch-neighbour-plan.md#are-the-short-matches-just-regular-rhythms), we substituted A's window at the previous and next available decisions on each B tag. Two decisions failed the copy screen with at least one substitution and were excluded from this comparison only. At actual timing the count exceeded both neighbours on three dates, as predicted.

| Date | Hits in B's 24 s | Common decisions | Actual | Previous | Next |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 March | 4 | 225 | 6 | 1 | 0 |
| 19 March | 0 | 81 | 1 | 1 | 3 |
| 31 March | 2 | 221 | 4 | 3 | 1 |
| 1 April | 0 | 170 | 1 | 0 | 1 |
| 10 April | 2 | 46 | 2 | 0 | 1 |
| Total | 8 | 743 | 14 | 5 | 6 |

The first count uses all 745 windows. The other columns use the common 743 and B's full 40 s. Nearby windows can share a rhythm without sharing the same pulse. These counts cannot identify a caller. A separate reconstruction using the field times and individual gap comparisons matched the counts. No decisions changed.

## Scope and checks

Click times from [Marques and the field teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and motion from [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture) cover the same dates. We used [@yesetsissenov's S1821W wear estimates](../../SOURCES.md#s1821w-wear-estimates) with 30 s margins. These support two bodies. Click attribution, reception and travel time remain unverified. Echoes, common prey layers, dive phase or tag motion can affect both measurements. A fixed eight-second swing is an approximation to changing motion.

Codex chose and ran the test. A separate local calculation started from the files, used scalar tilt angles, direct timing comparisons and QR on augmented rows. All keys and losses agreed to 1e−6 or better at all three clocks. It recovered the same late-control means and four influential cases. This checks reproducibility. The data are exploratory and the groups may share whales.

Retire this prediction. A decisive follow-up would time direct arrivals on independent tag pairs and check the caller's identity against the movement of each body before forecasting B's turn.
