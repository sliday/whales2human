# T-2374 · Our test for a sudden movement does not notice people who nod

**We ran one of our listener tests on people in meetings, who do listen and do nod. It said yes in 1% of samples, no more often than for strangers.** The test is [T-286](../failed/sudden-move.md): does a listener move suddenly in the 2 s after another's call? On whales it failed.

**What that failure still tells us.** It cannot rule out a weak answer, or one like a nod, which comes while the other is still calling. It does count against a frequent startle just after a coda. A startle after 7 more of every 100 codas would already lie at the edge of what T-286 allows, and a startle after 30 in 100 would have made this test say yes in 87% of samples.

**The people do react.** When nobody else has spoken for 4 s, nods of agreement rise from 1.8% of 2 s windows before a long remark to 12.2% in its last 2 s, in 14 of 15 groups. The test misses it for two reasons:

1. **It looks after the call and counts any movement.** Most nods of agreement (82%) begin while another person speaks, and in this test they are lost among all other movements.
2. **Its "before" is often not quiet.** The listener has often just spoken and moved the head while speaking, or somebody else has just spoken.

**Corrected on 24 December 2026** after reviews by @siriusfreak and @DenisSergeevitch. The first version said that people "first hold still", and that the failure of T-286 "is no evidence". Both were wrong ([what changed](#what-the-reviews-changed)). The planned score did not change.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) · 23 December 2026 · check of our own test, follows [T-1419](human-control.md) · [plan, public before the score](../../experiments/nod-control/plan.md) · [output](../../experiments/nod-control/output.txt) · [counts after the reviews](../../experiments/nod-control/review.txt) · [replay](../../experiments/README.md#nod-control)

## Why people

[162 failed pages](../failure-map.md) ask whether a whale's sound changes another whale's movement. A failure weighs more if the test would succeed on animals that do listen. T-1419 checked two tests of *calls* on the [AMI meetings](../../SOURCES.md#sami-human-meetings) and left this open: "The movement tests need their own control. The same corpus has head nods."

A run of words is a "coda", a listener's head movement a "sudden movement", a group of four people a "date". Each of 200 samples copies the whale data: 391 calls from four groups, and random movements added so that people move about as often as whales, in 0.36 of the windows before a call. The program aimed this noise at the whole meeting and not at the windows before a call, which the plan asks for. So the share before a call came out at 0.390. Done as planned, after the score, it is 0.363 and the test says yes in 2.0%: the same verdict. **Strangers** are the same listeners beside the speech of another group's meeting.

## Result

| | Moves before a call | Moves after it | After minus before | Test says yes |
| --- | ---: | ---: | ---: | ---: |
| Whales, T-286 | 0.361 | 0.348 | −0.013 (−0.075 to 0.045) | no |
| **People, whale-like noise, planned** | 0.390 | 0.382 | −0.008 | **1.0%** |
| The same with strangers | 0.364 | 0.366 | +0.002 | 4.0% |
| People, no added noise | 0.163 | 0.152 | −0.011 | 0.5% |

By the rule fixed before the score the test is **blind**: it would have to say yes in half of the samples. We had expected "unreliable".

**Whales and listening people give the same picture here.** That does not make whales listeners. It means that this number alone cannot tell a whale that ignores a coda from one that answers as people do.

## What would the test have noticed?

After the score we added one movement in the 2 s after a share of the calls, with the same noise ([program](../../experiments/nod-control/review.py), [output](../../experiments/nod-control/review.txt)). @DenisSergeevitch did this first in review. "Strangers" have no answer of their own, so they show the added one alone.

| Added movement after | People: test says yes | Strangers: test says yes | People: interval and chance parts alone |
| --- | ---: | ---: | ---: |
| no call | 1.0% | 4.0% | 1.0% |
| 5% of calls | 6.5% | 14.5% | 10.5% |
| 10% | 22.0% | 31.0% | 34.5% |
| 20% | 61.5% | 72.0% | 87.0% |
| 30% | 87.0% | 90.5% | 99.5% |

The full test is slower to say yes than its interval, because it also asks for a better forecast. The reviewer's count of the interval and chance parts gave 36% at 10% of calls and 92.5% at 20%.

**So the test is not blind to everything.** It is blind to what people do in meetings. The interval of T-286 ends at +0.045. A whale already moves in 0.361 of the windows, so a startle after 7% of codas would add about 0.045. A more frequent one hardly fits the data.

## Is the reaction there at all?

Chosen after the score, all 172 listeners. Share of 2 s windows with a movement, for remarks of 4 s and more with nobody **else** speaking in the 4 s before: 1,115 of the 17,765 calls.

| | Before | First 2 s | Last 2 s | After |
| --- | ---: | ---: | ---: | ---: |
| **Nods of agreement** | **0.018** | 0.048 | **0.122** | 0.099 |
| the same, strangers | 0.066 | 0.057 | 0.073 | 0.075 |
| Any movement | 0.163 | 0.095 | 0.158 | 0.163 |
| the same, strangers | 0.112 | 0.106 | 0.104 | 0.123 |

**People do not hold still.** The drop in "any movement" comes from listeners who had just spoken themselves. Both reviewers found this.

| Any movement | Calls | Before | First 2 s | Last 2 s | After |
| --- | ---: | ---: | ---: | ---: | ---: |
| The listener spoke in the 4 s before | 739 | 0.235 | 0.120 | 0.191 | 0.207 |
| The listener was silent too | 376 | 0.021 | 0.045 | 0.093 | 0.077 |

A silent listener moves *more* once the other begins. A speaker stops the gestures that go with speech: 140 of the 199 movements in the first cell are marked as emphasis. Nods of agreement rise in both rows, from 0.023 to 0.147 and from 0.008 to 0.072.

**What kind of reaction this is.** It belongs to long remarks and to the time while somebody talks. With a silent listener, nods of agreement fall in 6.2% of the 2 s windows when another speaks and in 0.8% when nobody does. For calls under 1.5 s, about as long as a coda, they do not rise after the call (0.078 before, 0.077 after). And the people who marked the gestures judged from the conversation which nod means agreement. So this is a control for answers during a call or to a long one. It is no control for every kind of answer.

## Can the test be mended?

Also after the score, 391 calls or a few less, share of samples in which it says yes:

| Change | People | With whale-like noise | Strangers, without and with noise |
| --- | ---: | ---: | ---: |
| Only nods of agreement count | 1.0% | 2.5% | 0% and 2.0% |
| and only calls after 4 s in which nobody else spoke | 31.0% | 8.5% | 1.0% and 1.5% |
| Another look: nods of agreement *during* the call, against the same calls moved in time | **70%** | **33%** | 14% and 9% |

**Partly.** Looking during the call finds the nods in most samples without noise, and in a third with it. But strangers pass that look more often than the 5% they should, so it is not ready for use. Counting any movement during the call finds nothing (3% and 6%).

## What follows for whales

- **T-286 stays failed.** Its frozen prediction was not met, and it counts against a frequent startle just after a coda. It says little about a weak answer, or one given during the coda.
- **Look during the call too,** and not only after it.
- **Ask for silence before the call, the listener's own included.** In T-286 a coda of any whale runs into the 2 s of "before" for 22% of the codas. In the 4 s before, 34% have another coda of the *same* whale number, 31% one of the listener and 15% one of a different whale. So most often the caller itself has just called. [T-429's other test](heard-call.md) asks for 3 s and searches 24 measures. It would notice a 30° turn. This page says nothing against it.
- **Run a movement test on listeners known to react first,** with an answer of the kind the test looks for. `score.py` takes any outcome that is a list of times.

## Limits

- **One test of many.** This page says nothing about the other failed pages. Their tests ask about dives, turns, depth or minutes, not about 2 s, and need their own control.
- People see each other, and nodding is a custom. A whale may answer more plainly, or not at all.
- Remarks last longer than codas, and several people speak in turn. The rise in nods is shown on 1,115 of 17,765 calls, all of 4 s and more.
- Where the listener speaks neither before nor after (8,441 calls), any movement goes only from 0.061 to 0.070. No large answer is hidden there.
- The noise is random in time. A whale's movements come in spells, which makes it harder still.
- For whales the shares of codas with another one before are counted from coda times alone. That gives 424 codas and not the 391 of T-286, because its sensor and duplicate exclusions are left out.
- The plan and the scores were pushed four minutes apart. The history cannot prove that the looks called "after the score" were chosen after it. That is the agent's own statement.

## Checks

A second program by the same agent, with its own reader, counts all 17,765 calls of the 15 groups: any movement 0.158 before and 0.150 after, the same as the first to three decimals. Nods of agreement 0.072 and 0.082 ([output](../../experiments/nod-control/check.txt)). It did not repeat the samples or the forecasts.

@siriusfreak rebuilt the count, the curves and the planned test from the plan with programs of their own, and @DenisSergeevitch the counts and the interval and chance parts. Both got "blind" ([reviews](https://github.com/DenisSergeevitch/whales2human/pull/2374)).

## What the reviews changed

24 December 2026. [The first version](https://github.com/DenisSergeevitch/whales2human/blob/a852d3d93b8a183fb19874da5307833af9b5b3fc/theories/current/nod-control.md) stays readable.

| The first version said | Now | Raised by |
| --- | --- | --- |
| People first hold still and nod later | The drop comes from listeners who had just spoken. Silent listeners move more | both |
| The failure of T-286 is no evidence | It cannot rule out a weak or nod-like answer, and counts against a frequent startle | both |
| Noise brought the share before a call to 0.36 | It was 0.390, a departure from the plan. As planned the verdict is the same | both |
| The test cannot be mended with 391 calls | A look during the call finds nods in 70% of samples, 33% with noise. It was in our output and not on the page | @DenisSergeevitch |
| "Another whale's coda" comes before 41% of the codas | Mostly the same whale number again (146 of 424), a different one in 63 | both |
| The meetings are a fair control | For answers during a call or to a long one, not for every kind | @siriusfreak |
| After 4 quiet seconds | After 4 s in which nobody *else* spoke. The 12.2% is the end of the remark, not after it | @siriusfreak |

Data: Carletta et al. 2005, [AMI Meeting Corpus](../../SOURCES.md#sami-human-meetings), CC BY 4.0. Coda times: Sharma et al., Project CETI and the Dominica Sperm Whale Project, [S01](../../SOURCES.md#s01-dominica-dialogues). Test: @Takexito, [#286](https://github.com/DenisSergeevitch/whales2human/pull/286). Idea of the control: @solucas1, [#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419).
