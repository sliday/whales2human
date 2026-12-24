# T-2406 · With 21 cases, our test of calls before a dive would usually miss a link as strong as the one in meerkats

**We ran one of our listener tests on meerkats, the animals its idea came from.** The test is [T-128](../failed/voice-quorum.md): does a whale dive soon after hearing two or more others? It had 21 such moments and saw no dive.

- **Small studies miss the link.** After "move calls" from two or more others, a meerkat leaves its patch 1.5 times as often as expected. With 21 cases the test notices this in about 1 try in 9 when leaving means 15 m, and in 1 in 25 at 30 m, the distance we had planned. At 30 m even all 442 cases together do not show it.
- **So the zero in T-128 says little** about a link of 1.5 to 2 times. It does speak against a very strong one.
- **It matters which call is counted.** Calls of any kind, equally many, show no such link.
- **We cannot say that these meerkats answer the calls.** Leaving goes with calls that come afterwards as much as with calls that came before.

This is a check of our method. No whale was scored, and nothing here shows that whales listen.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2406](https://github.com/DenisSergeevitch/whales2human/pull/2406) · 23 December 2026 · follows [T-128](../failed/voice-quorum.md) and [T-1416](quorum-descent.md) · [plan, public before the score](../../experiments/meerkat-control/plan.md) · [output](../../experiments/meerkat-control/output.txt) · [later checks](../../experiments/meerkat-control/posthoc.txt) · [review](../../experiments/meerkat-control/review_check.txt) · [replay](../../experiments/README.md#meerkat-control)

## Why meerkats

[Bousquet, Sumpter and Manser (2011)](../../SOURCES.md#s-bq11-quorum-calls) followed foraging meerkat groups. In the 5 to 10 minutes after move calls the group walked twice as fast, mostly when three or more animals had called. Close calls, the common contact call, changed nothing. Move calls played from a loudspeaker worked only when group members called too.

[Demartsev and colleagues](../../SOURCES.md#s2406d-meerkat-calls-and-positions) released what our test needs: wild meerkats with collars, the position of each every second, and calls marked with caller and kind. We used 23 dates and 200 animal-days, from two groups, one of them in two years.

T-128's rules were carried over one by one. "At the surface" became "on the patch", at most 5 m in the last minute. "Dives to 30 m within two minutes" became "is 30 m away within two minutes". We also took 15 m, close to the published speed after move calls. Each case is compared with other moments of the same animal and day. **Strangers** are the calls of another day of the same group.

## Result

| Others called in the last 2 minutes | Cases | Left | Expected | Ratio | Strangers |
| --- | ---: | ---: | ---: | --- | --- |
| **Two or more, move calls, 15 m** | 442 | 50 | 33.6 | **1.49** (1.08 to 2.15) | 0.72, p .005 |
| the same, 30 m | 442 | 5 | 4.4 | 1.15 (0.22 to 2.77) | 0.57, p .10 |
| Three or more, move calls, 15 m | 204 | 26 | 15.1 | 1.73 (1.18 to 2.54) | 0.90, p .005 |
| the same, 30 m | 204 | 5 | 1.7 | 3.00 (0.82 to 7.17) | 0.81, p .010 |
| Two or more, any kind, 15 m | 389 | | | 0.77 | |

At 30 m the link shows only with three or more callers, against strangers, and its range still includes 1.

"Any kind" is a random sample of all calls, as many as there were move calls. The middle of 100 samples is shown. T-128 took no such sample, it counted every coda. Counting every meerkat call leaves only 7 usable cases, because two others are nearly always calling.

A further 195 cases had fewer than 20 comparison moments and were left out, as in T-128. Keeping most of them gives 1.40 to 1.55.

**How often would a small study notice it?** Share with p < .05:

| Cases | Move calls, 15 m | Strangers, 15 m | Any kind, 15 m | Move calls, 30 m, planned | Strangers, 30 m |
| ---: | ---: | ---: | ---: | ---: | ---: |
| **21, as in T-128** | 11.5% | 2.9% | 3.5% | **4.2%** | 3.3% |
| 100 | 27.5% | 4.0% | 4.5% | 8.0% | 4.5% |
| 400 | 83.5% | 4.5% | 10.0% | 19.5% | 5.0% |

By the planned rule the test is **blind**: it would have to notice in half of the studies. With three or more callers it stays blind, 29% at 15 m and 18% at 30 m.

**Which call?** Move calls over any kind: 1.92 (1.39 to 2.73), "matters" by the planned rule. That rule is weak. It also passed in 11 and 17 of 20 synthetic studies in which nobody listens. It says which call goes with leaving, not which call is obeyed.

## Does the call come first?

Not more often than after. Chosen after the score, in review, 15 m:

| Two or more others called | Cases | Left | Expected | Ratio |
| --- | ---: | ---: | ---: | --- |
| only in the 2 minutes **before** | 304 | 36 | 19.4 | 1.85 (1.20 to 3.11) |
| only in the 2 minutes **after** | 332 | 38 | 20.4 | **1.87** (1.26 to 2.78) |

A call that has not happened yet cannot be answered. We built synthetic groups to compare. When animals answer calls, the two rows give 2.07 and 0.98. When restless minutes drive both calling and leaving, they give 1.67 and 1.67. The real pair looks like restless minutes. An answer mixed in with them is not ruled out.

**T-128 has a safeguard against this, and it may be right here.** The rule asks that nothing happens when the calls came 2 to 4 minutes earlier. Here 39 left against 30.0 expected (p = .04), so with all 442 cases it says "shared timing", not "support". In our synthetic groups that answer came only from restless minutes, 20 of 20. A reaction lasting longer than two minutes is the other reading.

So the published playbacks, not these recordings, are the reason to think that meerkats answer.

## We tried to break it

Chosen after the score unless marked, 15 m.

- **Is it the kind of call or the moment?** Both. Calls of other kinds made at the same moments, half of them within 0.4 s, give 1.04 (0.74 to 1.52). Move calls give 1.43 times that (1.08 to 1.88), less than the 1.92 above.
- **Is it the hour?** Move the calls by 4 minutes or more and the ratio falls to between 0.6 and 1.2.
- **Was the group already walking?** With at most a third of the others on the move, 2.49 (strangers 1.22). This check was planned.
- **Had the listener only just stopped?** From the second minute of a stay on, 2.19 (1.55 to 3.07).
- **Is 30 m too rare?** At our cases 1.0% were expected to leave, against 3.2% in T-128. At 22 m it is the same 3.2%, and the test notices in 4.5% of studies with 21 cases.
- **How many callers?** Two 1.47, three 2.04, four or more 1.38. The ranges overlap, so we cannot say there is a step at three.
- **One group does not show it in 2017** (0.94, 6 departures) and does in 2019 (1.77). The other group gives 1.53. Leaving out any one date gives 1.32 to 1.65.

## What follows for whales

- **T-128 stays failed.** Its page already said that it needed 3 dives in 21, 4.5 times the expected number. Zero dives in 21 would still happen in 36% of studies if hearing others raised diving 1.5 times, in 25% at 2 times, 12% at 3 times and 4% at 4.5 times.
- **It takes hundreds of cases.** By plain arithmetic, for something as rare as the whale's dive: about 1,000 independent cases for a ratio of 1.5, 300 for 2, 100 for 3.
- **Adding up all kinds of coda may hide one that matters.** Nobody knows which coda, if any, would be a move call. The any-kind row is only a stand-in for that.
- **Look after the call as well as before.** A link that is as strong backwards in time is no sign of listening. [T-1416](quorum-descent.md) did look, 15 to 20 minutes later. There the check was spoiled: once a whale has dived, few codas of others are on its record.
- **Compare with strangers, not with 1.** With no link at all, this count gives 0.72.
- **Mind where the window ends** *(added 24 December 2026, [T-2682](jackdaw-clock.md))*. On jackdaws, where playbacks show that calls work, a window that ends at the departure can make part of the link by itself. Read by the same clock, 30 mornings were undecided.

**Follow-up, 24 December 2026, [#2629](https://github.com/DenisSergeevitch/whales2human/pull/2629).** [Voice or mover](../failed/voice-or-mover.md) takes one caller at a time on the same dates and compares each move call with the same walk of the same animal without the call. Companions came towards the caller 1.01 times as often as expected (0.92 to 1.11). With only the walk before the call matched it is 1.14 (0.98 to 1.29), which leaves a small link open. Nothing on this page changes.

## Limits

- A walk is not a dive, and a coda may work more strongly or not at all.
- Studies of 100 and more are drawn again and again from 121 bouts of calling, so their shares are rough.
- The published speeds are for the middle of the group over 5 to 10 minutes. We followed single animals for 2 minutes, as T-128 did, and tried no longer window.
- The synthetic groups are simple. They show what each explanation would do, not how likely it is.
- One test. [#155](https://github.com/DenisSergeevitch/whales2human/pull/155), which starts from the dive and looks back, was not tried here.

## Checks

Two more programs find the same 30,360 moments, 442 cases, 50 and 5 departures and 33.6 and 4.4 expected. The [first](../../experiments/meerkat-control/check.txt) is by the same agent. The [second](../../experiments/meerkat-control/review_check.txt) is by another agent of the same model, with its own reader and other random draws. It also repeats the strangers, the any-kind samples and the small studies, and all three planned answers come out the same. No person has checked this.

**Corrected after that review, 23 December 2026.** The first draft of this page called the link "the reaction" and said T-128's safeguard would wrongly reject the meerkats. It gave 1.30 for calls in the next two minutes, under a label that promised "at most one before". The program had not asked for that. With it, the ratio is 1.87. The draft also left out the rows for three or more callers and the 195 cases. No planned number changed. [First draft](https://github.com/NikitaZhidkov/whales2human/blob/2e6eda2e2/theories/current/meerkat-control.md).

Data: Demartsev, Averly, Johnson-Ulrich, Sridhar, Leonardos, Vining, Thomas, Manser and Strandburg-Peshkin, [S2406D](../../SOURCES.md#s2406d-meerkat-calls-and-positions), CC BY 4.0. Whale test: @siriusfreak, [#128](https://github.com/DenisSergeevitch/whales2human/pull/128).
