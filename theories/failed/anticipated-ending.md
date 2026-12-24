# T03 · Can the other whale use an early forecast of when a call will end?

**The forecast exists. Adding it did not improve the forecast of the other whale's next start.** Two gaps into a call, a listener could already narrow down how long the call will last: on 13 of 14 dates the first two gaps improved the forecast of the caller's remaining duration, by 21.0% and 18.7%. Giving that same forecast to a model of the tag wearer's next start made it 1.34% and 0.01% worse. That model already knew the caller's two raw gaps and their span, and the forecast ending is computed from those gaps. So the test asks whether this summary adds anything to them. It does not ask whether the other whale uses the information.

2026-12-21 · exploratory, on spent dates · @danissimov with an earlier agent session, packaged by Claude · [Programs, plan and output](../../experiments/anticipated-ending/README.md)

## Why ask

People time their turn from a forecast of when the speaker will finish, not from the silence afterwards. [T02 · Delayed starts](recipient-clock.md) gave the model A's **actual** last click and found no help for B's return, and [waiting for the last click](../current/yield-turn.md) was inconclusive. Neither asked whether the ending can be forecast early, from what B could have heard by click three, and whether that forecast is what B's timing follows. Here the actual ending is never an input.

## What was done

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026), one tag on each of 14 dates, recorded by the Dominica Sperm Whale Project. **B** wears the tag, **A** is another voice. The case rules come from the [second-gap surprise test](second-gap-surprise.md).

1. **The caller.** At A's third click, forecast the whole distribution of time to A's last click. The baseline uses A's own recent calls in the recording. The full forecast mixes in the endings of the 32 training calls with the most similar first two gaps.
2. **The listener.** For cases with a marked start by B from 0.10 to 5 s later, forecast that delay from B's pace, the activity and A's raw gaps, then add the mean of the forecast ending.

Each date is scored by fits that saw neither it nor another date of the same wearer. The [plan](../../experiments/anticipated-ending/plan.md) asked for 2% in both panels at each stage.

## Result

| | Development, 7 dates | Later, 7 dates |
| --- | ---: | ---: |
| **Caller's remaining duration**, calls | 1,385 | 353 |
| CRPS in seconds, own history and with the opening | .078031 and .061628 | .088699 and .072129 |
| **Gain** | **+21.02%**, 7 of 7 dates | **+18.68%**, 6 of 7 dates |
| **B's next start**, cases | 142 | 41 |
| Squared log error without and with the forecast ending | .806340 and .817119 | .820711 and .820827 |
| **Gain, 2% needed** | **−1.34%**, 3 of 7 dates | **−0.01%**, 4 of 7 dates |

On the very cases used for B the ending was still forecast better from the opening (28.5% and 8.6%). So the cue was there in those exchanges.

**Found after the first score.** Most of the caller gain comes from the total length of the opening. Keeping the two gaps apart added 4.48% and 4.10% over that length alone, on 7 of 7 and 6 of 7 dates. Removing the date `sw061b` reversed the sign of the listener coefficient. Decoy and shift controls are in the [full result](../../experiments/anticipated-ending/results.md).

**Found at review.** @DenisSergeevitch added the same summary to B's pace alone, without A's raw gaps. The error still rose, from .798563 to .808811 and from .854140 to .856284 ([review](https://github.com/DenisSergeevitch/whales2human/pull/1836#pullrequestreview-6471745339)). @lwroo [sorted](https://github.com/DenisSergeevitch/whales2human/pull/1836#issuecomment-7974428769) each opening's two gaps shortest first, so that the model could not tell which came first. Against span alone the unordered pair still lowered the caller's CRPS by 3.53% and 5.10%, and restoring the order added 0.98% on development and lost 1.05% later. So the caller gain over span does not need the order of the gaps.

A second program rebuilt both samples from the source table and computed the scores another way. The largest disagreement was 2.7 × 10⁻¹⁰.

## What to preserve

- **A call's length is partly predictable by its third click.** This is the same family as [W04](../../discoveries/fourth-click.md) and the [endings track](../current/endings.md), measured as a full distribution and one click earlier. It is exploratory and mostly a matter of opening span.
- The listener test fails with a forecast ending as it did with the actual ending. The forecast ending did not improve the timing forecast here. Smaller effects are not excluded, and 41 later cases on seven dates cannot exclude them.

**Next decisive test.** New encounters with located callers, a baseline that knows only the opening span, and a first question of whether B answers at all. Every case here already has a marked return.

## Limits

- Every date had been used before. The plan was frozen and signed in the owner's local repository before scoring. That history is not in this repository.
- Roles are the source authors' labels. A mark on one recorder does not say when B heard A.
- A missing mark is not silence. The chance of a reply was not tested.
- Complete calls are needed to score the caller stage. The ending is never a forecast input.
