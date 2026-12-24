# Earlier movement did not halve the gain from other voices

T02 · [#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810) · @ormeilu with OpenAI Codex · 23 December 2026 · exploratory

A tag records a second voice starting a coda. Was the wearer already preparing its own? On **860 marked returns**, the extra information from outside starts was practically unchanged when we added the wearer's recent activity, depth, posture and acceleration. In 43 neighboring pairs of pauses where the two forecasts disagreed, **30 favored the forecast with outside starts and 13 favored state alone**. One day supplied 26 of these disagreements.

This retires the [prediction](../../experiments/before-joining/plan.md) that these particular measurements explain at least half the gain in [#1797](https://github.com/DenisSergeevitch/whales2human/pull/1797). It leaves shared activity, preparation in the last second and selective annotation open. It cannot say that one whale heard or answered another.

## What was predictable

At the same time since the wearer's last marked coda ended, which pause on that tag ended now? A better forecast puts more probability on that pause. Compare mean log probabilities on dates left out of fitting. Gain is the difference in nats per return. A positive value favors adding the outside count. All three rows use the same 98,058 candidate places, including repeated uses of the same pauses.

| Information already available | Without outside starts in the last second | With them | Gain |
| --- | ---: | ---: | ---: |
| H · [parent](../current/off-beat-join.md) rhythm projections and recent activity as in #1797 | −3.960563 | −3.914687 | +.045877 |
| H plus wearer's 12 s count, previous coda duration and distance from expected beat | −3.931465 | −3.886146 | +.045319 |
| Also depth, surface and dive indicators, vertical speed, pitch and acceleration ending before the cue window | −3.931098 | −3.885224 | +.045874 |

The fuller state gained .029465 over H without the outside count. Nearly all of that came from the wearer's own calling history (.029098). Movement added .000366. Even that combined state gain reversed to −.019428 weighting dates equally. The outside start gain averaged +.039418 by date and stayed between +.035220 and +.050634 when dropping one scored date at a time without refitting. Shifting that count eight seconds earlier gave **−.004465** pooled. This control keeps the tag and shifts the one-second window within the same history. It can miss a shared burst of activity.

Post hoc, adding the count raised the assigned probability on all 229 returns with a recent outside start (mean +.53308 nats). It lowered it on 538 of 631 without one (mean across all 631, −.13094). This is a relative ranking within retrospective comparisons, so it gives no alarm rate per hour.

## Where the predictions parted

Within each tag and recording segment, pair successive eligible pauses without reusing one. Compare at the shorter pause's elapsed time. Of 419 comparable pairs, the state model and its refit with outside starts picked different pauses in 43. The outside model won 20 of 26 on 2 March and 10 of 17 elsewhere. Comparing the outside count alone with the state model gave 37 vs 14 wins in 51 disagreements. The count alone has ties. Refitting can also change the weight of the state terms. None of these pairs are independent trials.

Two examples from the same segment on sw078a, [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV lines including header, show why a single example cuts both ways.

* After line 1418 the wearer returned at 1420 after 2.9333 s. Line 1419 began 320.1 ms before that return. The pause starting at the end of 1420 was still open at the same age with no such outside mark. The state model favored the longer pause. Adding the cue corrected it.
* After 1439 the wearer returned at 1441 after 3.4057 s without an outside start in the last second. In the longer pause after 1436, line 1437 began 668.7 ms before the comparison instant. Here the cue overturned a correct choice.

| Held date | Returns | With cue | Gain over H from cue | Gain after state | Pairs won by state / disagreements |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 46 | 9 | +.08205 | +.07642 | 0/1 |
| 2014-04-24 | 23 | 0 | −.03807 | −.02378 | — |
| 2014-04-29 | 1 | 0 | −.01123 | −.02024 | — |
| 2015-03-02 | 378 | 134 | +.06265 | +.05946 | 6/26 |
| 2015-03-19 | 46 | 9 | −.00530 | +.01136 | 1/2 |
| 2015-03-26 | 179 | 35 | +.02731 | +.02777 | 2/3 |
| 2015-03-31 | 57 | 8 | +.00884 | +.02010 | 2/2 |
| 2015-04-01 | 4 | 1 | −.07638 | −.03859 | — |
| 2015-04-07 | 13 | 7 | +.11359 | +.09935 | 0/1 |
| 2015-04-10 | 65 | 13 | +.03664 | +.03502 | — |
| 2016-04-12 | 40 | 10 | +.08097 | +.07651 | 2/7 |
| 2016-04-24 | 2 | 1 | −.00005 | +.05461 | — |
| 2016-05-13 | 6 | 2 | +.15738 | +.13446 | 0/1 |

The gain test had 764 returns with different counts among candidates. Both support floors in the plan were met. Only eight dates had disagreements and just two supplied more than three each. Even under independent fair date signs, ten or more positive gains out of thirteen would occur 378/8192 times. The dates share wearers and training sets. This is a sensitivity description, with little power to resolve small attenuation or individual differences.

## How close can we read the movement?

The outside starts run from one second before the decision up to but excluding it. The main movement trace ends strictly before 1.5 s back. Earlier motion could already reflect an earlier call. The final row below can even include movement after the counted start.

| How far back the trace stops | Gain from movement beyond own history and H | Further gain from outside starts |
| --- | ---: | ---: |
| 3 s | +.00549 | +.04221 |
| 1.75 s | +.00892 | +.04431 |
| 1.5 s, primary | +.00037 | +.04587 |
| 1.25 s | −.00615 | +.04586 |
| 1 s, post hoc | −.00764 | +.04312 |
| Just before return, post hoc | **+.09731** | +.03123 |

This sharp difference is consistent with the [#760 acceleration result](hydrotime.md). It could reflect late preparation, movement during the exchange or the return leaking into a processed trace. These files supply neither a bound on filtering delay nor evidence for subsecond clock precision. No reaction latency is assumed. The local start can be recognized or assigned only later.

Removing March 2 from training and scoring left 482 returns. The cue gained +.02958 before and +.03572 after state, against −.00170 displaced. The state itself lost .01110 against H. A post hoc recount after these refits gave 20 wins for the fuller forecast against 9 in 29 disagreements among 230 pairs. Restricting each comparison to the same origin REC gave +.06585 adjusted on 803 returns. Dropping every included tag flagged for possible slippage in [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632) gave +.04701 on 381. Neither screen verifies caller labels.

## Coverage and checks

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., and [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., reuse Gero and the Dominica Sperm Whale Project's encounters. Of 3,933 rows, 1,423 are credited to B, 2,353 to outside voices and 157 lack roles. The duplicate screen flags 457 rows of either role. The [parent rules](../../experiments/before-joining/plan.md#exact-parent-comparison) give 1,002 pauses, 43 censored, 959 events and +.050174 before movement eligibility. Comparing that number directly with +.045874 would mix a change of sample with a change of predictors.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. v2, supplies processed pressure, pitch and acceleration. Use tag seconds at 10 Hz except 134a at 12.5 Hz. We excluded 47 events on 078c (12), 091a (17) and 133a (18, all of May 12). [091a codas likely share the sensor skip](../current/coda-clock.md). We set that tag aside conservatively. Of 44 events on 106a, 23 are at or after the estimated end of wear and three more miss the buffer. A further 5 on 085a, 4 on 115b and 9 on 134a miss the buffer. No nonfinite losses. Eight more events have no remaining rival. The estimated wear bounds use posture and visual judgments, not continuous verification.
* Local role, tag and whale are distinct. Shared clicks, echoes, masking, simultaneous starts, misassignment and undetected marks remain possible. There is no independent source or arrival check for each event. No count of zero implies silence, particularly [near the surface](../current/deaf-surface.md). All 14 original dates were previously used. This is no independent replication.
* [Replay and per-event output](../../experiments/README.md#state-before-joining). Codex designed and ran both implementations. Deleting current and later starts left the acoustic features unchanged at all 959 event clocks, conditional on the original sets. A separate Decimal and BFGS reconstruction initially split slash and hyphen dates (249 flags). Normalizing them as calendar dates recovered 457 and all 860 event IDs, candidate counts and 419 pair comparisons. Six primary log probabilities per event agreed within 4e−8. The original calculation already normalized dates. No primary score changed.

**Next discriminating check.** With the same S06 and S19A files, compare acceleration around the wearer's first click with its later clicks and matched outside clicks, separating pauses with no marked outside start. A transient locked equally to later clicks would challenge a preparation interpretation. Raw causal filtering and independent source assignments would still be needed to bound the lead time and test a listener.
